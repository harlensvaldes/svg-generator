"""Recover nearby color only where the user has erased original drawing ink."""
import numpy as np
from scipy import ndimage

from .color_regions import _color_selection
from .mask_edits import apply_mask_edits


def edited_color_selection(prepared, edits, *, selection=None):
    original = selection if selection is not None else _color_selection(prepared, 'auto')
    if edits is None or edits == []:
        return original
    foreground, ink, background, recovered, recovered_rgb = original
    # Track the final eraser footprint separately from the detected ink.
    # Colored antialias pixels can fall outside the neutral-ink detector.
    # Add-after-remove protects that area again; additions alone repair nothing.
    erased = ~apply_mask_edits(np.ones_like(ink), edits)
    removed = ink & erased & foreground & (prepared.alpha > 0)
    if not removed.any():
        return original
    rgb = recovered_rgb if recovered_rgb is not None else prepared.rgb
    square = np.ones((3, 3), dtype=bool)
    rim = ndimage.binary_dilation(removed, structure=square, iterations=2)
    white = np.all(prepared.rgb >= 245, axis=2)
    remaining_rim = ndimage.binary_dilation(ink & ~erased, structure=square, iterations=2)
    if any(edit['mode'] == 'add' for edit in edits):
        remaining_rim |= apply_mask_edits(np.zeros_like(ink), edits)
    # The colored rim can lie just outside the binary brush. Heal that rim,
    # while protecting the contours of strokes the user has kept or restored.
    repair = (removed | (rim & ~white & ~remaining_rim)) & foreground & (prepared.alpha > 0)
    # Do not copy the same colored fringe back into the cleared line. Exclude
    # a full two-pixel neighborhood, including diagonal antialiasing, from seeds.
    protected_ink = ndimage.binary_dilation(ink, structure=square, iterations=2)
    visible = foreground & ~protected_ink & (prepared.alpha > 0)
    seeds = ndimage.binary_erosion(visible, structure=square, iterations=1, border_value=0)
    if not seeds.any():
        # Thin illustrations may have no two-pixel interior. Their existing
        # uncontaminated color is still preferable to inventing a replacement.
        seeds = visible
    if not seeds.any():
        return original
    distance, nearest = ndimage.distance_transform_edt(~seeds, return_indices=True)
    components, _ = ndimage.label(foreground)
    same_object = components == components[nearest[0], nearest[1]]
    # Bound sampling by the maximum supported brush diameter, independently
    # of unrelated operations elsewhere in the history.
    fill = repair & same_object & (distance <= 256)
    if not fill.any():
        return original
    repaired = rgb.copy()
    y, x = np.nonzero(fill)
    repaired[y, x] = rgb[nearest[0, y, x], nearest[1, y, x]]
    return foreground, ink & ~fill, background, recovered | fill, repaired
