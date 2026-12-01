"""Reproducible color-transfer checks with known region colors."""
import io
import unittest

import numpy as np
from PIL import Image, ImageDraw
from skimage.color import rgb2lab
from scipy import ndimage

from svg_generator.flat_color_regions import RegionOptions, build_regions
from svg_generator.flat_color_reference import ReferenceOptions, propose_colors, _local_coordinates
from svg_generator.flat_color import RegionDecision, render_flat_color


def png(image):
    out = io.BytesIO(); image.save(out, format='PNG'); return out.getvalue()


class ColorQualityTests(unittest.TestCase):
    def test_known_colors_with_noise_and_translation(self):
        colors = [(180, 60, 90), (50, 120, 200), (100, 175, 70), (225, 160, 45)]
        sketch = Image.new('RGB', (160, 160), 'white')
        reference = Image.new('RGB', (160, 160), 'white')
        s, r = ImageDraw.Draw(sketch), ImageDraw.Draw(reference)
        for i, color in enumerate(colors):
            x, y = 10 + (i % 2)*75, 10 + (i // 2)*75
            s.rectangle((x,y,x+60,y+60), outline='#ff00ff', width=2)
            r.rectangle((x,y,x+60,y+60), fill=color, outline='black', width=2)
        pixels = np.asarray(reference).copy()
        rng = np.random.default_rng(42)
        noise = rng.integers(-8, 9, pixels.shape, dtype=np.int16)
        pixels = np.clip(pixels.astype(np.int16)+noise, 0, 255).astype(np.uint8)
        shifted = Image.new('RGB', reference.size, 'white'); shifted.paste(Image.fromarray(pixels), (4, 3))
        regions = build_regions(png(sketch), RegionOptions())
        proposal = propose_colors(regions, png(shifted), ReferenceOptions())
        expected = rgb2lab(np.array(colors, dtype=np.uint8).reshape(1,-1,3)).reshape(-1,3)
        actual = np.array([[int(a.color[i:i+2],16) for i in (1,3,5)] for a in proposal.assignments], dtype=np.uint8)
        errors = np.linalg.norm(rgb2lab(actual.reshape(1,-1,3)).reshape(-1,3)-expected, axis=1)
        self.assertTrue(np.all(errors < 8), (errors, actual, proposal.transform, proposal.edge_support))
        decisions = [RegionDecision(a.region_id, a.color, 'confirmed') for a in proposal.assignments]
        output = render_flat_color(proposal, decisions, expected_proposal_hash=proposal.proposal_hash)
        self.assertEqual(output.report['protected_pixels_changed'], 0)
        self.assertEqual(output.report['outside_allowed_pixels_changed'], 0)
        again = propose_colors(regions, png(shifted), ReferenceOptions())
        self.assertEqual(proposal.proposal_hash, again.proposal_hash)

    def test_local_registration_improves_a_smooth_deformation(self):
        ink = np.zeros((128, 128), dtype=bool)
        ink[20:108, 25] = True; ink[20:108, 100] = True
        ink[20, 25:101] = True; ink[107, 25:101] = True
        y, x = np.indices(ink.shape)
        edges = ndimage.map_coordinates(ink.astype(np.uint8), (y, x + 5*np.sin(y/25)), order=0, mode='constant').astype(bool)
        coords = _local_coordinates(ink, edges)
        self.assertIsNotNone(coords)
        original = ndimage.distance_transform_edt(~edges)[ink].mean()
        warped = ndimage.map_coordinates(edges.astype(np.uint8), coords, order=0, mode='constant').astype(bool)
        self.assertLess(ndimage.distance_transform_edt(~warped)[ink].mean(), original)

    def test_nearby_colors_consolidate_without_merging_distant_colors(self):
        sketch = Image.new('RGB', (160,60), 'white'); s = ImageDraw.Draw(sketch)
        reference = Image.new('RGB', sketch.size, 'white'); r = ImageDraw.Draw(reference)
        for x, color in zip((5,55,105), ('#783ca0','#7a3da2','#24a050')):
            s.rectangle((x,5,x+40,54),outline='#ff00ff',width=2)
            r.rectangle((x,5,x+40,54),fill=color,outline='black',width=2)
        p = propose_colors(build_regions(png(sketch), RegionOptions()), png(reference),
                           ReferenceOptions(reference_to_sketch=((1,0,0),(0,1,0))))
        self.assertEqual(p.assignments[0].color, p.assignments[1].color)
        self.assertNotEqual(p.assignments[1].color, p.assignments[2].color)

    def test_scaled_and_deformed_reference_retains_known_region_colors(self):
        sketch = Image.new('RGB', (160,160), 'white'); s = ImageDraw.Draw(sketch)
        ref = Image.new('RGB', sketch.size, 'white'); r = ImageDraw.Draw(ref)
        colors = ((200,60,55), (40,120,190))
        for x, color in zip((15,85), colors):
            s.rectangle((x,25,x+55,135), outline='#ff00ff', width=3)
            r.rectangle((x,25,x+55,135), fill=color, outline='black', width=3)
        regions = build_regions(png(sketch), RegionOptions())
        scaled = Image.new('RGB', (160,160), 'white')
        scaled.paste(ref.resize((176,176), Image.Resampling.NEAREST), (-6,-4))
        y, x = np.indices((160,160))
        source = np.asarray(ref)
        deformed = np.stack([ndimage.map_coordinates(source[:,:,i], (y, x+4*np.sin(y/30)), order=0, mode='constant', cval=255) for i in range(3)], axis=2)
        for image in (scaled, Image.fromarray(deformed)):
            p = propose_colors(regions, png(image), ReferenceOptions())
            actual = np.array([[int(a.color[i:i+2],16) for i in (1,3,5)] for a in p.assignments], dtype=np.uint8)
            target_lab = rgb2lab(np.array(colors, dtype=np.uint8).reshape(1,-1,3)).reshape(-1,3)
            delta = np.linalg.norm(rgb2lab(actual.reshape(1,-1,3)).reshape(-1,3)-target_lab, axis=1)
            self.assertTrue(np.all(delta < 8), delta)

