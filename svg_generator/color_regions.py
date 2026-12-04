"""Build a compact, fill-only SVG layer from flat-color artwork."""

import io

import numpy as np
from PIL import Image
from scipy import ndimage
from skimage.measure import approximate_polygon, find_contours


def _path_for_mask(mask, min_component_pixels=1):
    if min_component_pixels > 1:
        components, _ = ndimage.label(mask, structure=np.ones((3, 3), dtype=bool))
        sizes = np.bincount(components.ravel())
        keep = sizes >= min_component_pixels
        keep[0] = False
        mask = keep[components]
    pieces = []
    padded = np.pad(mask, 1, mode="constant")
    for contour in find_contours(padded.astype(np.uint8), 0.5, fully_connected="high"):
        # With a padded binary mask, a closed five-point contour encloses a
        # single pixel. At tolerance 0.75 approximate_polygon always reduces
        # that diamond to three points, which the exporter would discard.
        # Skip it before the relatively expensive polygon approximation.
        if len(contour) <= 5:
            continue
        points = approximate_polygon(contour, tolerance=0.75) - 1
        if len(points) < 4:
            continue
        # Contours use (row, column); SVG uses (x, y). Closing every contour
        # with evenodd fill preserves holes and disconnected islands.
        commands = [f"M {points[0, 1]:.3f} {points[0, 0]:.3f}"]
        commands.extend(f"L {point[1]:.3f} {point[0]:.3f}" for point in points[1:])
        commands.append("Z")
        pieces.append(" ".join(commands))
    return " ".join(pieces)


def _merge_nearby_islands(labels, palette, visible, max_pixels, max_distance):
    """Reassign small islands only when an adjacent color is sufficiently close."""
    result = labels.copy()
    structure = np.ones((3, 3), dtype=bool)
    for label in np.unique(labels[visible]):
        components, _ = ndimage.label(visible & (labels == label), structure=structure)
        sizes = np.bincount(components.ravel())
        for index, bounds in enumerate(ndimage.find_objects(components), 1):
            if bounds is None or sizes[index] > max_pixels:
                continue
            y, x = bounds
            region = (slice(max(0, y.start - 1), min(labels.shape[0], y.stop + 1)),
                      slice(max(0, x.start - 1), min(labels.shape[1], x.stop + 1)))
            island = components[region] == index
            adjacent = ndimage.binary_dilation(island, structure=structure) & ~island & visible[region]
            candidates, counts = np.unique(labels[region][adjacent], return_counts=True)
            color = palette[label].astype(np.int32)
            choices = [(int(count), int(other)) for other, count in zip(candidates, counts)
                       if other != label and int(np.sum((color - palette[other].astype(np.int32)) ** 2)) <= max_distance ** 2]
            if choices:
                result[region][island] = max(choices)[1]
    return result


def _foreground_mask(rgb, alpha):
    """Identify the border background and retain substantial foreground objects."""
    height, width = alpha.shape
    visible = alpha > 0
    border = np.concatenate((rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1])).astype(np.int16)
    border_visible = np.concatenate((visible[0], visible[-1], visible[:, 0], visible[:, -1]))
    if np.mean(~border_visible) >= 0.5:
        background = ~visible
        reference = None
    else:
        samples = border[border_visible]
        if not len(samples):
            return visible, {"status": "undetected", "reason": "no visible border"}
        # Use a real border color as the seed, rather than the average of
        # unrelated colors. Binning tolerates small JPEG/background variations.
        bins = samples // 16
        keys, counts = np.unique(bins, axis=0, return_counts=True)
        winning = keys[np.argmax(counts)]
        seed_samples = samples[np.all(bins == winning, axis=1)]
        reference = np.median(seed_samples, axis=0)
        delta = rgb.astype(np.int16) - reference.astype(np.int16)
        similar = np.max(np.abs(delta), axis=2) <= 32
        edge = np.zeros((height, width), dtype=bool)
        edge[0, :] = edge[-1, :] = True
        edge[:, 0] = edge[:, -1] = True
        if np.count_nonzero(similar & edge) < 0.6 * np.count_nonzero(edge):
            return visible, {"status": "undetected", "reason": "border colors are not sufficiently uniform"}
        background = ndimage.binary_propagation(similar & edge, mask=similar)

    candidates = visible & ~background
    components, count = ndimage.label(candidates, structure=np.ones((3, 3), dtype=bool))
    sizes = np.bincount(components.ravel())
    if count == 0:
        return candidates, {"status": "detected", "background_rgb": reference.tolist() if reference is not None else None,
                            "components_kept": 0, "background_pixels": int(background.sum())}
    largest = int(sizes[1:].max())
    keep = sizes >= max(16, int(largest * 0.15))
    keep[0] = False
    foreground = ndimage.binary_fill_holes(keep[components]) & visible
    return foreground, {"status": "detected", "background_rgb": reference.tolist() if reference is not None else None,
                        "components_kept": int(keep.sum()), "background_pixels": int(background.sum()),
                        "foreground_pixels": int(foreground.sum())}


def _color_selection(prepared, background_mode):
    if background_mode == "auto":
        foreground, background_report = _foreground_mask(prepared.rgb, prepared.alpha)
    else:
        foreground = prepared.alpha > 0
        background_report = {"status": "kept"}
    if getattr(prepared, "ink_mode", "all") == "magenta":
        # In this mode black and dark gray belong to the illustration, not
        # automatically to the drawing ink. Use the original chromatic ink
        # mask, before any stroke-specific preprocessing, for every color
        # export and for the protection margin.
        line_art = prepared.mask & foreground
        return foreground, line_art, background_report, np.zeros_like(line_art), None
    pixel_luminance = prepared.rgb @ np.array([0.299, 0.587, 0.114])
    neutral = np.ptp(prepared.rgb, axis=2) < 35
    dark_neutral = (pixel_luminance < 100) & neutral & foreground
    # Broad dark gray regions often represent clothing or hair rather than ink.
    # An opening finds substantial interiors without following thin strokes.
    # Protect nearby fine gray details as well, while keeping near-black ink
    # and distant gray lines classified as strokes.
    radius = max(3, min(8, round(min(prepared.alpha.shape) * 0.005)))
    yy, xx = np.ogrid[-radius:radius + 1, -radius:radius + 1]
    disk = xx * xx + yy * yy <= radius * radius
    color_candidate = dark_neutral & (pixel_luminance >= 10)
    dark_fill = ndimage.binary_opening(color_candidate, structure=disk)
    if dark_fill.any():
        nearby = ndimage.binary_dilation(dark_fill, iterations=radius * 3)
        dark_fill |= color_candidate & nearby
    core = dark_neutral & ~dark_fill
    # Antialiasing blends dark ink with its surroundings. Removing only the
    # dark core leaves a visible gray fringe. Restrict cleanup to a narrow
    # neighborhood of ink so separate gray regions and bright whites remain.
    fringe = ndimage.binary_dilation(core, iterations=2) & neutral & (pixel_luminance < 245) & ~dark_fill
    line_art = core | fringe

    # Dense masses of dark marks (hair, facial hair) are unlike isolated ink
    # strokes. Reconstruct their interiors with a nearby dark fill instead of
    # retaining the original black hatching or making the whole mass transparent.
    window = max(15, min(35, round(min(prepared.alpha.shape) * 0.025) | 1))
    density = ndimage.uniform_filter(core.astype(np.float32), size=window, mode="constant")
    dense = density >= 0.45
    # Gray hair and beards have less ink coverage than dark hair. Restrict
    # reconstruction to locally mixed ink/gray regions, leaving isolated
    # outlines and their antialiased edges alone.
    gray_samples = foreground & neutral & (pixel_luminance >= 100) & (pixel_luminance < 235)
    gray_seeds = gray_samples & ~line_art
    gray_density = ndimage.uniform_filter(gray_samples.astype(np.float32), size=window, mode="constant")
    # Repeated ink/gray transitions distinguish hatching from one isolated
    # outline next to a gray fill, which must remain transparent.
    horizontal_edges = core ^ np.roll(core, 1, axis=1)
    vertical_edges = core ^ np.roll(core, 1, axis=0)
    horizontal_edges[:, 0] = False
    vertical_edges[0, :] = False
    transitions = np.maximum(
        ndimage.uniform_filter(horizontal_edges.astype(np.float32), size=window, mode="constant"),
        ndimage.uniform_filter(vertical_edges.astype(np.float32), size=window, mode="constant"),
    ) * window
    gray_region = (density >= 0.15) & (gray_density >= 0.30) & (transitions >= 2.5)
    recovered = np.zeros_like(core)
    recovered_rgb = None
    if dense.any() or gray_region.any():
        region = ndimage.binary_dilation(dense, iterations=radius * 2)
        dark_recovered = line_art & region & neutral & (pixel_luminance < 200) & foreground
        gray_recovered = line_art & gray_region & (pixel_luminance < 200) & foreground
        if background_mode == "auto" and background_report.get("status") == "detected":
            # Dense strokes at the outside of the subject are outlines, not
            # evidence of an interior fill. Reconstructing them with a dark
            # fallback paints visible blotches around the silhouette.
            distance_to_exterior = ndimage.distance_transform_edt(np.pad(foreground, 1))[1:-1, 1:-1]
            safe_interior = distance_to_exterior > radius
            dark_recovered &= safe_interior
            gray_recovered &= safe_interior
        # Only reconstruct gray strokes when a nearby, unmasked gray sample is
        # available. This avoids inventing a gray fill across the silhouette.
        gray_indices = None
        if gray_recovered.any() and gray_seeds.any():
            gray_distance, gray_indices = ndimage.distance_transform_edt(~gray_seeds, return_indices=True)
            gray_recovered &= gray_distance <= window * 0.4
        else:
            gray_recovered[:] = False
        # A broad black outline can also make the local ink density high.
        # Require nearby dark-gray color samples before rebuilding dense ink;
        # sparse gray antialiasing around a black outline is insufficient.
        dark_samples = foreground & neutral & (pixel_luminance >= 25) & (pixel_luminance < 100)
        near_black_samples = foreground & neutral & (pixel_luminance >= 10) & (pixel_luminance < 25)
        dark_support = ndimage.uniform_filter(dark_samples.astype(np.float32), size=window, mode="constant")
        near_black_support = ndimage.uniform_filter(near_black_samples.astype(np.float32), size=window, mode="constant")
        gray_dark_recovered = dark_recovered & (dark_support >= 0.05)
        near_black_recovered = dark_recovered & ~gray_dark_recovered & (near_black_support >= 0.30)
        dark_indices = near_black_indices = None
        if gray_dark_recovered.any() and dark_samples.any():
            dark_distance, dark_indices = ndimage.distance_transform_edt(~dark_samples, return_indices=True)
            gray_dark_recovered &= dark_distance <= window * 1.5
        else:
            gray_dark_recovered[:] = False
        if near_black_recovered.any() and near_black_samples.any():
            near_black_distance, near_black_indices = ndimage.distance_transform_edt(~near_black_samples, return_indices=True)
            near_black_recovered &= near_black_distance <= window * 1.5
        else:
            near_black_recovered[:] = False
        dark_recovered = gray_dark_recovered | near_black_recovered
        recovered = dark_recovered | gray_recovered
        if recovered.any():
            recovered_rgb = prepared.rgb.copy()
            if gray_dark_recovered.any():
                y, x = np.nonzero(gray_dark_recovered)
                recovered_rgb[y, x] = prepared.rgb[dark_indices[0, y, x], dark_indices[1, y, x]]
            if near_black_recovered.any():
                y, x = np.nonzero(near_black_recovered)
                recovered_rgb[y, x] = prepared.rgb[near_black_indices[0, y, x], near_black_indices[1, y, x]]
            if gray_recovered.any():
                y, x = np.nonzero(gray_recovered)
                recovered_rgb[y, x] = prepared.rgb[gray_indices[0, y, x], gray_indices[1, y, x]]
            line_art &= ~recovered
    return foreground, line_art, background_report, recovered, recovered_rgb


def _adjust_selection(prepared, selection, fill_under_ink, smooth):
    """Optionally reconstruct only nearby interior ink and soften small variations."""
    foreground, ink, background, recovered, recovered_rgb = selection
    if not fill_under_ink and not smooth:
        return selection, {"filled_under_ink_pixels": 0, "cleaned_ink_transition_pixels": 0, "smoothed_pixels": 0}
    rgb = recovered_rgb.copy() if recovered_rgb is not None else prepared.rgb.copy()
    ink = ink.copy()
    changed = recovered.copy()
    filled_count = smoothed_count = fringe_count = 0
    visible = foreground & ~ink & (prepared.alpha > 0)
    if fill_under_ink and visible.any() and ink.any():
        # Samples directly beside removed ink can still contain dark,
        # antialiased outline pixels. Use interior samples only, and admit dark
        # samples only where an opening confirms a substantial dark region.
        interior = ndimage.binary_erosion(visible, iterations=2, border_value=0)
        luminance = rgb @ np.array([0.299, 0.587, 0.114])
        substantial_dark = ndimage.binary_opening(visible & (luminance < 100), iterations=3)
        # This exclusion is for sampling color, not for extraction or a user
        # protection margin: blend pixels immediately next to ink are not
        # reliable color seeds, even when they are chromatic.
        ink_rim = ndimage.binary_dilation(ink, structure=np.ones((3, 3), bool), iterations=2)
        seeds = interior & ~ink_rim & ((luminance >= 100) | substantial_dark)
        if seeds.any():
            distance, indices = ndimage.distance_transform_edt(~seeds, return_indices=True)
        else:
            distance = np.full(ink.shape, np.inf)
            indices = None
        boundary = ndimage.distance_transform_edt(np.pad(foreground, 1))[1:-1, 1:-1]
        radius = max(2, min(24, round(min(foreground.shape) * 0.012)))
        # The seed is deliberately at least two pixels from the ink; allow
        # that offset in addition to the width of the gap to reconstruct.
        fill = ink & foreground & (boundary > 2) & (distance <= radius + 4)
        if indices is not None:
            # Only repair a local visible pixel when it is consistent with a
            # mixture of the neighboring clean fill and the structural ink.
            # This catches colored antialiasing that the binary ink mask does
            # not classify, without globally filtering any color or darkness.
            candidates = ink_rim & ~ink & foreground & (boundary > 2) & (distance <= radius + 4) & (prepared.alpha > 0)
            y, x = np.nonzero(candidates)
            if len(y):
                reference = rgb[indices[0, y, x], indices[1, y, x]].astype(np.float32)
                observed = rgb[y, x].astype(np.float32)
                ink_color = np.array([255, 0, 255] if getattr(prepared, 'ink_mode', 'all') == 'magenta' else [0, 0, 0], dtype=np.float32)
                direction = ink_color - reference
                norm = np.sum(direction * direction, axis=1)
                amount = np.divide(np.sum((observed - reference) * direction, axis=1), norm, out=np.zeros_like(norm), where=norm > 0)
                predicted = reference + amount[:, None] * direction
                error = np.max(np.abs(observed - predicted), axis=1)
                residual = (norm >= 30 ** 2) & (amount >= .10) & (amount <= .98) & (error <= 14) & (np.max(np.abs(observed-reference), axis=1) >= 8)
                yy, xx = y[residual], x[residual]
                rgb[yy, xx] = reference[residual].astype(np.uint8)
                changed[yy, xx] = True
                fringe_count = int(residual.sum())
        if fill.any():
            y, x = np.nonzero(fill)
            rgb[y, x] = rgb[indices[0, y, x], indices[1, y, x]]
        ink[fill] = False
        changed |= fill
        filled_count = int(fill.sum())
    if smooth:
        valid = foreground & ~ink & (prepared.alpha > 0)
        median = np.stack([ndimage.median_filter(rgb[..., c], size=3) for c in range(3)], axis=2)
        difference = np.max(np.abs(rgb.astype(np.int16) - median.astype(np.int16)), axis=2)
        # Keep the median from crossing a transparency boundary or a major color edge.
        interior = ndimage.binary_erosion(valid, structure=np.ones((3, 3), bool), border_value=0)
        soften = interior & (difference > 0) & (difference <= 35)
        rgb[soften] = median[soften]
        changed |= soften
        smoothed_count = int(soften.sum())
    return (foreground, ink, background, changed, rgb), {"filled_under_ink_pixels": filled_count, "cleaned_ink_transition_pixels": fringe_count, "smoothed_pixels": smoothed_count}


def color_png(prepared, background_mode="auto", *, _selection=None, fill_under_ink=True, smooth=False):
    """Create a transparent color-only PNG at the source dimensions."""
    selection = _selection if _selection is not None else _color_selection(prepared, background_mode)
    (foreground, line_art, background_report, recovered, recovered_rgb), adjustments = _adjust_selection(prepared, selection, fill_under_ink, smooth)
    rgba = prepared.rgba.copy()
    if recovered_rgb is not None:
        rgba[recovered, :3] = recovered_rgb[recovered]
    rgba[..., 3] = np.where(foreground & ~line_art, rgba[..., 3], 0)
    # RGB under fully transparent pixels is invisible and otherwise wastes space.
    rgba[rgba[..., 3] == 0, :3] = 0
    stream = io.BytesIO()
    Image.fromarray(rgba).save(stream, format="PNG", optimize=True)
    magenta = getattr(prepared, "ink_mode", "all") == "magenta"
    return stream.getvalue(), {
        "method": "reconstructed-neutral-regions-rgba-v5", **adjustments,
        "background": background_report,
        "omitted_dark_pixels": int(np.count_nonzero(line_art & foreground & (prepared.alpha > 0))),
        "reconstructed_dark_pixels": int(selection[3].sum()),
        "line_art": ("magenta ink omitted; dark fills retained" if magenta else
                     "dark neutral lines omitted; interior dark and gray regions approximated; some marks or gaps may remain"),
    }


def color_layer(prepared, max_colors=32, background_mode="auto", *, _selection=None, fill_under_ink=True, smooth=False, merge_distance=0, min_component_pixels=1, merge_island_pixels=0, inset_pixels=0):
    """Return fill-only SVG and summary for an illustration with flat colors.

    Dark neutral lines are treated as line art; substantial gray fills are retained.
    Palette quantization joins antialiased color edges and keeps SVG size bounded.
    """
    height, width = prepared.rgb.shape[:2]
    selection = _selection if _selection is not None else _color_selection(prepared, background_mode)
    (foreground, line_art, background_report, recovered, recovered_rgb), adjustments = _adjust_selection(prepared, selection, fill_under_ink, smooth)
    palette_input = recovered_rgb.copy() if recovered_rgb is not None else prepared.rgb.copy()
    palette_input[~foreground] = 255
    if getattr(prepared, "ink_mode", "all") == "magenta":
        # Excluded ink must not consume palette slots or tint adjacent colors.
        palette_input[line_art] = 255
    indexed = Image.fromarray(palette_input, mode="RGB").quantize(
        colors=max_colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    )
    labels = np.asarray(indexed, dtype=np.uint16)
    palette = np.asarray(indexed.getpalette(), dtype=np.uint8).reshape(-1, 3)
    if merge_distance:
        # Map nearby palette entries to the most common visible representative.
        # This combines their masks before extracting contours, rather than
        # merely putting thousands of disconnected contours into one path.
        visible = (prepared.alpha > 0) & foreground & ~line_art
        present, visible_counts = np.unique(labels[visible], return_counts=True)
        representatives = []
        mapping = np.arange(len(palette), dtype=np.uint16)
        for label in present[np.argsort(-visible_counts.astype(np.int64))]:
            rgb = palette[label].astype(np.int32)
            matches = [(int(np.sum((rgb - palette[other].astype(np.int32)) ** 2)), other)
                       for other in representatives]
            closest = min(matches, default=None)
            if closest is not None and closest[0] <= merge_distance ** 2:
                mapping[label] = closest[1]
            else:
                representatives.append(label)
        labels = mapping[labels]
    alpha_visible = (prepared.alpha > 0) & foreground
    if merge_island_pixels:
        labels = _merge_nearby_islands(labels, palette, alpha_visible & ~line_art,
                                       max_pixels=merge_island_pixels, max_distance=32)
    color_mask = alpha_visible & ~line_art
    if inset_pixels:
        # Erode the union, not individual colors: touching colors should not
        # acquire artificial transparent seams at their shared boundary.
        color_mask = ndimage.binary_erosion(color_mask, iterations=inset_pixels, border_value=0)
    labels_present, label_counts = np.unique(labels, return_counts=True)
    counts = sorted(zip(labels_present.tolist(), label_counts.tolist()), key=lambda item: item[1], reverse=True)
    colors = []
    paths = []
    omitted_dark_pixels = int(np.count_nonzero(line_art & (prepared.alpha > 0)))

    for label, _ in counts:
        rgb = palette[label]
        mask = (labels == label) & color_mask
        if int(mask.sum()) < 4:
            continue
        data = _path_for_mask(mask, min_component_pixels=min_component_pixels)
        if not data:
            continue
        color = "#" + "".join(f"{int(channel):02x}" for channel in rgb)
        paths.append(f'  <path id="color-{len(paths) + 1:04d}" d="{data}" fill="{color}" fill-rule="evenodd" stroke="none"/>')
        colors.append(color)

    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="{width}px" height="{height}px" viewBox="0 0 {width} {height}">']
    lines.extend(paths)
    lines.append("</svg>")
    summary = {
        "method": "median-cut-reconstructed-neutral-regions-v5", **adjustments,
        "palette_limit": max_colors,
        "region_path_count": len(paths),
        "colors": colors,
        "omitted_dark_pixels": omitted_dark_pixels,
        "reconstructed_dark_pixels": int(selection[3].sum()),
        "background": background_report,
        "line_art": ("magenta ink omitted; dark fills retained" if getattr(prepared, "ink_mode", "all") == "magenta" else
                     "dark neutral lines omitted; interior dark and gray regions approximated; some marks or gaps may remain"),
    }
    return "\n".join(lines) + "\n", summary
