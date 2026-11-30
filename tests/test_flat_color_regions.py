import io
import unittest
import numpy as np
from PIL import Image, ImageDraw
from svg_generator.flat_color_regions import RegionOptions, build_regions


def encoded(image):
    out = io.BytesIO(); image.save(out, format='PNG'); return out.getvalue()


def rectangles():
    image = Image.new('RGB', (40, 24), 'white')
    draw = ImageDraw.Draw(image)
    draw.rectangle((2, 2, 15, 20), outline='#ff00ff')
    draw.rectangle((22, 2, 36, 20), outline='#ff00ff')
    return image


class FlatRegionTests(unittest.TestCase):
    def test_closed_regions_have_repeatable_ids(self):
        data = encoded(rectangles()); first = build_regions(data, RegionOptions()); second = build_regions(data, RegionOptions())
        self.assertEqual([x.id for x in first.regions], ['r000001', 'r000002'])
        np.testing.assert_array_equal(first.labels, second.labels)
        self.assertEqual(first.segmentation_hash, second.segmentation_hash)
        self.assertFalse(first.labels.flags.writeable)

    def test_faint_and_filled_magenta_are_protected(self):
        image = rectangles(); image.putpixel((6, 6), (255, 240, 255)); image.putpixel((7, 7), (255, 0, 255))
        result = build_regions(encoded(image), RegionOptions())
        self.assertTrue(result.protected[6, 6]); self.assertTrue(result.protected[7, 7]); self.assertFalse(result.editable[6, 6])

    def test_nonwhite_is_not_editable(self):
        image = rectangles(); image.putpixel((6, 6), (10, 10, 10)); result = build_regions(encoded(image), RegionOptions())
        self.assertFalse(result.editable[6, 6]); self.assertTrue(result.editable[8, 8])

    def test_open_outline_does_not_silently_close(self):
        image = rectangles(); image.putpixel((2, 8), (255, 255, 255))
        result = build_regions(encoded(image), RegionOptions()); self.assertEqual(len(result.regions), 1); self.assertEqual(result.labels[8, 5], 0)

    def test_tiny_regions_are_retained(self):
        image = rectangles(); ImageDraw.Draw(image).rectangle((17, 3, 19, 5), outline='#ff00ff')
        result = build_regions(encoded(image), RegionOptions()); self.assertTrue(any(region.area == 1 and region.tiny for region in result.regions))

    def test_barrier_divides_without_seams_and_does_not_change_source(self):
        image = rectangles(); data = encoded(image)
        before = build_regions(data, RegionOptions()); after = build_regions(data, RegionOptions(barriers=(((9, 2), (9, 20)),)))
        self.assertEqual(len(after.regions), 3); self.assertNotEqual(before.segmentation_hash, after.segmentation_hash)
        self.assertTrue(np.all(after.labels[3:20, 9] > 0)); np.testing.assert_array_equal(before.source_rgba, after.source_rgba)

    def test_transparency_and_absent_magenta_rejected(self):
        image = Image.new('RGBA', (8, 8), (255, 255, 255, 0))
        with self.assertRaises(ValueError): build_regions(encoded(image), RegionOptions())
        with self.assertRaises(ValueError): build_regions(encoded(Image.new('RGB', (8, 8), 'white')), RegionOptions())

    def test_ineffective_barrier_and_invalid_coordinates(self):
        data = encoded(rectangles()); result = build_regions(data, RegionOptions(barriers=(((4, 4), (5, 4)),)))
        self.assertTrue(result.ineffective_barriers)
        with self.assertRaises(ValueError): build_regions(data, RegionOptions(barriers=(((0, 0), (40, 4)),)))

    def test_diagonal_barrier_splits_and_fills_editable_pixels(self):
        image = Image.new('RGB', (24, 24), 'white'); ImageDraw.Draw(image).rectangle((2, 2, 20, 20), outline='#ff00ff')
        result = build_regions(encoded(image), RegionOptions(barriers=(((2, 2), (20, 20)),)))
        self.assertEqual(len(result.regions), 2)
        self.assertTrue(all(result.labels[i, i] > 0 for i in range(3, 20)))

    def test_region_limit_rejects_instead_of_dropping_components(self):
        from unittest.mock import patch
        with patch('svg_generator.flat_color_regions.MAX_REGIONS', 1):
            with self.assertRaises(ValueError): build_regions(encoded(rectangles()), RegionOptions())

    def test_region_without_editable_pixels_is_not_discarded(self):
        image = rectangles()
        for y in range(3, 20):
            for x in range(3, 15): image.putpixel((x, y), (0, 0, 0))
        result = build_regions(encoded(image), RegionOptions())
        self.assertEqual(len(result.regions), 2)
        self.assertEqual(result.regions[0].area, 12 * 17)
        self.assertFalse((result.labels == 1).any())
        self.assertFalse(result.editable[4, 4])
        self.assertEqual(result.regions[0].editable_area, 0)
        self.assertEqual(np.count_nonzero(result.topology_labels == 1), 12 * 17)

    def test_multiple_barrier_points_outside_bounds_are_rejected(self):
        data = encoded(rectangles())
        for line in (((-1, 0), (1, 1)), ((0, 0), (0, 24)), ((float('nan'), 0), (1, 1))):
            with self.subTest(line=line), self.assertRaises(ValueError):
                build_regions(data, RegionOptions(barriers=(line,)))

    def test_individual_ineffective_and_duplicate_barriers_are_reported(self):
        data = encoded(rectangles())
        dividing = ((9, 2), (9, 20)); stub = ((25, 5), (26, 5))
        result = build_regions(data, RegionOptions((dividing, stub)))
        self.assertEqual(result.ineffective_barrier_indices, (1,))
        self.assertTrue(result.ineffective_barriers)
        result = build_regions(data, RegionOptions((dividing, dividing)))
        self.assertEqual(result.ineffective_barrier_indices, (0, 1))

    def test_barrier_can_close_an_open_outline_without_painting_exterior(self):
        image = rectangles(); image.putpixel((2, 8), (255, 255, 255))
        result = build_regions(encoded(image), RegionOptions(( ((2, 0), (2, 23)), )))
        self.assertEqual(len(result.regions), 2)
        self.assertGreater(result.labels[8, 2], 0)
        self.assertEqual(result.labels[0, 2], 0)
        self.assertEqual(result.ineffective_barrier_indices, ())

    def test_barrier_pixels_tie_by_region_id(self):
        result = build_regions(encoded(rectangles()), RegionOptions(( ((9, 2), (9, 20)), )))
        self.assertTrue(np.all(result.labels[3:20, 9] == 1))

    def test_barrier_ties_use_final_ids_after_anchor_moves(self):
        image = Image.new('RGB',(24,24),'white'); ImageDraw.Draw(image).rectangle((2,2,20,20),outline='#ff00ff')
        result = build_regions(encoded(image),RegionOptions(( ((2,3),(10,3),(10,20)), )))
        self.assertEqual(result.regions[0].anchor,(3,3))
        self.assertEqual(result.labels[10,10],1)
        self.assertEqual(result.labels[10,9],1)
        self.assertEqual(result.labels[10,11],2)

    def test_fractional_edge_points_stay_on_canvas(self):
        result = build_regions(encoded(rectangles()), RegionOptions(( ((39.9, 0), (39.9, 23.9)), )))
        self.assertEqual(result.barriers, (((39, 0), (39, 23)),))

    def test_barrier_cannot_remove_an_entire_tiny_region(self):
        image = rectangles(); ImageDraw.Draw(image).rectangle((17, 3, 19, 5), outline='#ff00ff')
        with self.assertRaisesRegex(ValueError, 'entire'):
            build_regions(encoded(image), RegionOptions(( ((18, 3), (18, 5)), )))

    def test_exact_region_limit_and_first_excess(self):
        # 255 * 257 single-pixel regions reach the real contract limit.
        for width, allowed in ((511, True), (513, False)):
            pixels = np.full((515, width, 3), (255, 0, 255), dtype=np.uint8)
            pixels[1:-1:2, 1:-1:2] = 255
            raw = encoded(Image.fromarray(pixels))
            if allowed:
                result = build_regions(raw, RegionOptions())
                self.assertEqual(len(result.regions), 65_535)
                self.assertEqual(result.regions[-1].id, 'r065535')
            else:
                with self.assertRaisesRegex(ValueError, 'Too many'):
                    build_regions(raw, RegionOptions())

    def test_all_arrays_are_read_only_and_owned(self):
        result = build_regions(encoded(rectangles()), RegionOptions())
        for array in (result.source_rgba, result.labels, result.protected, result.editable, result.topology_labels):
            self.assertFalse(array.flags.writeable)
            with self.assertRaises(ValueError): array.flat[0] = 0
