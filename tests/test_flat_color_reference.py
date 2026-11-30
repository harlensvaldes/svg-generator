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
