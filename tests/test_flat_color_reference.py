import io
import unittest
import numpy as np
from PIL import Image, ImageDraw
from svg_generator.flat_color_regions import RegionOptions, build_regions
from svg_generator.flat_color_reference import ReferenceOptions, propose_colors


def data(image):
    out = io.BytesIO(); image.save(out, format='PNG'); return out.getvalue()


def sample():
    sketch = Image.new('RGB', (100, 60), 'white'); draw = ImageDraw.Draw(sketch)
    draw.rectangle((4, 4, 44, 54), outline='#ff00ff', width=2); draw.rectangle((54, 4, 94, 54), outline='#ff00ff', width=2)
    reference = Image.new('RGB', sketch.size, 'white'); draw = ImageDraw.Draw(reference)
    draw.rectangle((4, 4, 44, 54), fill='red', outline='black', width=2); draw.rectangle((54, 4, 94, 54), fill='blue', outline='black', width=2)
    return build_regions(data(sketch), RegionOptions()), data(reference)


class ReferenceTests(unittest.TestCase):
    def test_exact_colors_and_deterministic_proposals(self):
        regions, reference = sample(); first = propose_colors(regions, reference, ReferenceOptions()); second = propose_colors(regions, reference, ReferenceOptions())
        self.assertEqual([x.color for x in first.assignments], ['#ff0000', '#0000ff'])
        self.assertEqual([x.status for x in first.assignments], ['proposed', 'proposed'])
        self.assertEqual(first.proposal_hash, second.proposal_hash)

    def test_equal_color_support_requires_review(self):
        regions, _ = sample(); image = Image.new('RGB', (100, 60), 'white'); draw = ImageDraw.Draw(image)
        draw.rectangle((4, 4, 44, 54), fill='red', outline='black', width=2); draw.rectangle((24, 6, 42, 52), fill='blue')
        proposal = propose_colors(regions, data(image), ReferenceOptions(reference_to_sketch=((1, 0, 0), (0, 1, 0))))
        self.assertEqual(proposal.assignments[0].status, 'review')

    def test_manual_transform_rejects_rotation_and_invalid_scale(self):
        regions, reference = sample()
        for transform in (((1, .1, 0), (0, 1, 0)), ((5, 0, 0), (0, 5, 0)), ((1, 0, 201), (0, 1, 0))):
            with self.subTest(transform=transform), self.assertRaises(ValueError):
                propose_colors(regions, reference, ReferenceOptions(reference_to_sketch=transform))

    def test_changing_reference_preserves_region_ids(self):
        regions, reference = sample(); a = propose_colors(regions, reference, ReferenceOptions()); b = propose_colors(regions, data(Image.new('RGB', (100, 60), 'white')), ReferenceOptions())
        self.assertEqual([p.region_id for p in a.assignments], [p.region_id for p in b.assignments])
        self.assertTrue(all(p.status == 'review' for p in b.assignments))

    def test_white_and_large_black_fill_are_preserved(self):
        regions, _ = sample(); image = Image.new('RGB', (100, 60), 'white'); draw = ImageDraw.Draw(image)
        draw.rectangle((4, 4, 44, 54), fill='white', outline='black', width=2)
        draw.rectangle((54, 4, 94, 54), fill='black', outline='black', width=2)
        proposal = propose_colors(regions, data(image), ReferenceOptions(reference_to_sketch=((1, 0, 0), (0, 1, 0))))
        self.assertEqual([p.color for p in proposal.assignments], ['#ffffff', '#000000'])
        self.assertTrue(all(p.status == 'proposed' for p in proposal.assignments))

    def test_manual_translation_aligns_reference(self):
        regions, reference = sample(); original = Image.open(io.BytesIO(reference)); shifted = Image.new('RGB', original.size, 'white'); shifted.paste(original, (3, 0))
        proposal = propose_colors(regions, data(shifted), ReferenceOptions(reference_to_sketch=((1, 0, -3), (0, 1, 0))))
        self.assertGreater(proposal.edge_support, .9)
        self.assertEqual([p.color for p in proposal.assignments], ['#ff0000', '#0000ff'])

    def test_partial_coverage_requires_review(self):
        regions, reference = sample()
        proposal = propose_colors(regions, reference, ReferenceOptions(reference_to_sketch=((1, 0, 40), (0, 1, 0))))
        self.assertTrue(any('insufficient_coverage' in p.reasons for p in proposal.assignments))

    def test_invalid_palette_or_reference_are_rejected(self):
        regions, reference = sample()
        for size in (1, 33, True):
            with self.subTest(size=size), self.assertRaises(ValueError): propose_colors(regions, reference, ReferenceOptions(palette_size=size))
        with self.assertRaises(ValueError): propose_colors(regions, b'not an image', ReferenceOptions())

    def test_automatic_registration_handles_small_translation(self):
        regions, reference = sample(); original = Image.open(io.BytesIO(reference)); shifted = Image.new('RGB', original.size, 'white'); shifted.paste(original, (7, 3))
        proposal = propose_colors(regions, data(shifted), ReferenceOptions())
        self.assertGreater(proposal.edge_support, .9)
        self.assertEqual([p.color for p in proposal.assignments], ['#ff0000', '#0000ff'])

    def test_same_textured_reference_is_repeatable(self):
        regions, _ = sample(); image = Image.new('RGB', (100, 60), 'white'); draw = ImageDraw.Draw(image)
        draw.rectangle((4, 4, 44, 54), fill='red', outline='black', width=2); draw.rectangle((54, 4, 94, 54), fill='blue', outline='black', width=2)
        for y in range(8, 52, 4): draw.line((8, y, 40, y), fill='#ff8888')
        reference = data(image); a = propose_colors(regions, reference, ReferenceOptions()); b = propose_colors(regions, reference, ReferenceOptions())
        self.assertEqual(a.proposal_hash, b.proposal_hash)
        self.assertEqual(a.assignments, b.assignments)

    def test_equal_candidates_use_rgb_lexicographic_tie(self):
        sketch = Image.new('RGB', (40, 40), 'white')
        ImageDraw.Draw(sketch).rectangle((2, 2, 37, 37), outline='#ff00ff')
        reference = Image.new('RGB', (40, 40), '#00ff00')
        ImageDraw.Draw(reference).rectangle((20, 0, 39, 39), fill='red')
        p = propose_colors(build_regions(data(sketch), RegionOptions()), data(reference), ReferenceOptions(reference_to_sketch=((1,0,0),(0,1,0))))
        self.assertEqual(p.assignments[0].candidates[:2], (('#00ff00', .5), ('#ff0000', .5)))
        self.assertEqual(p.assignments[0].color, '#00ff00')
        self.assertEqual(p.assignments[0].status, 'review')

    def test_strict_manual_transform_numbers_and_exact_limits(self):
        regions, reference = sample()
        for value in (True, '1', None, float('inf'), float('nan')):
            with self.subTest(value=value), self.assertRaises(ValueError):
                propose_colors(regions, reference, ReferenceOptions(reference_to_sketch=((value,0,0),(0,value,0))))
        for scale in (.25, 4):
            p = propose_colors(regions, reference, ReferenceOptions(reference_to_sketch=((scale,0,200),(0,scale,-120))))
            self.assertEqual(p.transform, ((scale,0.,200.),(0.,scale,-120.)))

    def test_transparent_reference_is_composited_over_white(self):
        regions, _ = sample()
        image = Image.new('RGBA', (100,60), (0,0,0,0))
        p = propose_colors(regions, data(image), ReferenceOptions(reference_to_sketch=((1,0,0),(0,1,0))))
        self.assertEqual([a.color for a in p.assignments], ['#ffffff', '#ffffff'])

    def test_sparse_protected_noise_does_not_erode_sampling_topology(self):
        sketch = Image.new('RGB', (40,40), 'white'); ImageDraw.Draw(sketch).rectangle((2,2,37,37), outline='#ff00ff')
        for y in range(5,36,5):
            for x in range(5,36,5): sketch.putpixel((x,y),(255,254,255))
        p = propose_colors(build_regions(data(sketch), RegionOptions()), data(Image.new('RGB',(40,40),'red')), ReferenceOptions(reference_to_sketch=((1,0,0),(0,1,0))))
        self.assertGreater(p.assignments[0].samples_used, 500)
        self.assertEqual(p.assignments[0].color, '#ff0000')

    def test_noneditable_region_has_explicit_review_reason(self):
        sketch = Image.new('RGB',(20,20),'white'); draw = ImageDraw.Draw(sketch)
        draw.rectangle((2,2,17,17),fill='black',outline='#ff00ff')
        p = propose_colors(build_regions(data(sketch),RegionOptions()), data(sketch),ReferenceOptions())
        self.assertIn('no_editable_pixels',p.assignments[0].reasons)
        self.assertEqual(p.assignments[0].color,None)

    def test_thin_dark_reference_samples_are_excluded_but_reported(self):
        regions, _ = sample(); image = Image.new('RGB',(100,60),'red')
        ImageDraw.Draw(image).rectangle((18,0,20,59), fill='black')
        p = propose_colors(regions,data(image),ReferenceOptions(reference_to_sketch=((1,0,0),(0,1,0))))
        assignment = p.assignments[0]
        self.assertEqual(assignment.color,'#ff0000')
        self.assertGreater(assignment.excluded_dark_samples,0)
        self.assertEqual(assignment.valid_samples,assignment.samples_used+assignment.excluded_dark_samples)
