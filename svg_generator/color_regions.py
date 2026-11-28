"""Build a compact, fill-only SVG layer from flat-color artwork."""

import io

import numpy as np
from PIL import Image
from scipy import ndimage
from skimage.measure import approximate_polygon, find_contours


def _path_for_mask(mask):
    pieces = []
    padded = np.pad(mask, 1, mode="constant")
    for contour in find_contours(padded.astype(np.uint8), 0.5, fully_connected="high"):
        if len(contour) < 4:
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
    return foreground, line_art, background_report


def color_png(prepared, background_mode="auto"):
    """Create a transparent color-only PNG at the source dimensions."""
    foreground, line_art, background_report = _color_selection(prepared, background_mode)
    rgba = prepared.rgba.copy()
    rgba[..., 3] = np.where(foreground & ~line_art, rgba[..., 3], 0)
    # RGB under fully transparent pixels is invisible and otherwise wastes space.
    rgba[rgba[..., 3] == 0, :3] = 0
    stream = io.BytesIO()
    Image.fromarray(rgba).save(stream, format="PNG", optimize=True)
    return stream.getvalue(), {
        "method": "original-pixels-rgba-v1",
        "background": background_report,
        "omitted_dark_pixels": int(np.count_nonzero(line_art & foreground & (prepared.alpha > 0))),
        "line_art": "dark neutral lines omitted; broad dark fills and nearby gray details retained when detected; near-black fills may be omitted",
    }


def color_layer(prepared, max_colors=32, background_mode="auto"):
    """Return fill-only SVG and summary for an illustration with flat colors.

    Dark neutral lines are treated as line art; substantial gray fills are retained.
    Palette quantization joins antialiased color edges and keeps SVG size bounded.
    """
    height, width = prepared.rgb.shape[:2]
    foreground, line_art, background_report = _color_selection(prepared, background_mode)
    palette_input = prepared.rgb.copy()
    palette_input[~foreground] = 255
    indexed = Image.fromarray(palette_input, mode="RGB").quantize(
        colors=max_colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    )
    labels = np.asarray(indexed, dtype=np.uint16)
    palette = np.asarray(indexed.getpalette(), dtype=np.uint8).reshape(-1, 3)
    labels_present, label_counts = np.unique(labels, return_counts=True)
    counts = sorted(zip(labels_present.tolist(), label_counts.tolist()), key=lambda item: item[1], reverse=True)
    colors = []
    paths = []
    omitted_dark_pixels = int(np.count_nonzero(line_art & (prepared.alpha > 0)))
    alpha_visible = (prepared.alpha > 0) & foreground

    for label, _ in counts:
        rgb = palette[label]
        mask = (labels == label) & alpha_visible & ~line_art
        if int(mask.sum()) < 4:
            continue
        data = _path_for_mask(mask)
        if not data:
            continue
        color = "#" + "".join(f"{int(channel):02x}" for channel in rgb)
        paths.append(f'  <path id="color-{len(paths) + 1:04d}" d="{data}" fill="{color}" fill-rule="evenodd" stroke="none"/>')
        colors.append(color)

    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="{width}px" height="{height}px" viewBox="0 0 {width} {height}">']
    lines.extend(paths)
    lines.append("</svg>")
    summary = {
        "method": "median-cut-regions-v1",
        "palette_limit": max_colors,
        "region_path_count": len(paths),
        "colors": colors,
        "omitted_dark_pixels": omitted_dark_pixels,
        "background": background_report,
        "line_art": "dark neutral lines omitted; broad dark fills and nearby gray details retained when detected; near-black fills may be omitted",
    }
    return "\n".join(lines) + "\n", summary
