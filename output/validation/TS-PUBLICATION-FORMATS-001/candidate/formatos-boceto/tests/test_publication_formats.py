"""Independent tests for the publication-format catalog and resolver. No images are generated.

Run from the skill folder:  python -m unittest discover -s tests -v
"""
import ast
import copy
import hashlib
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / 'scripts'))
import resolve_format as rf  # noqa: E402
import render_safe_zones as rz  # noqa: E402

CATALOG, SOURCES, CAPS = rf.load_assets()
BY_ID = {p['id']: p for p in CATALOG['presets']}
ADAPTER_SHA256 = '91c4e9a7b0100dcc2ba17d22eee8e02a1fcb9d841b83b162d95226e613507b7b'


def contract(text, **kw):
    return rf.resolve(text, CATALOG, SOURCES, CAPS, **kw)


def checks(c):
    return {k['id']: k['status'] for k in c['compliance']['checks']}


class CatalogIntegrity(unittest.TestCase):
    def test_catalog_validates(self):
        self.assertEqual(rf.validate_catalog(CATALOG, SOURCES, CAPS), [])

    def test_resolution_ratio_arithmetic_is_exact_or_declared(self):
        for preset in CATALOG['presets']:
            p, q = rf.parse_ratio(preset['aspect_ratio'])
            self.assertEqual(f'{p}:{q}', preset['aspect_ratio'])
            nodes = [preset.get('recommended_resolution')] + preset.get('alternative_resolutions', [])
            for node in filter(None, nodes):
                ratio = rf.parse_ratio(node['aspect_ratio']) if node.get('aspect_ratio') else (p, q)
                exact = rf.exact_ratio(node['width'], node['height'], *ratio)
                self.assertEqual(exact, not node.get('ratio_exception'), (preset['id'], node))

    def test_declared_ratio_exceptions_are_the_known_official_roundings(self):
        found = {(p['id'], n['width'], n['height']) for p in CATALOG['presets']
                 for n in [p.get('recommended_resolution')] + p.get('alternative_resolutions', []) if n and n.get('ratio_exception')}
        self.assertEqual(found, {('youtube-video-fullhd', 854, 480), ('youtube-video-fullhd', 426, 240),
                                 ('instagram-feed-landscape', 1080, 566), ('facebook-cover', 851, 315),
                                 ('linkedin-image-post', 1200, 627)})

    def test_validator_rejects_broken_data(self):
        broken = copy.deepcopy(CATALOG)
        broken['presets'][0]['recommended_resolution'] = dict(broken['presets'][0]['recommended_resolution'], width=1081)
        self.assertTrue(any('does not match' in e for e in rf.validate_catalog(broken, SOURCES, CAPS)))
        broken = copy.deepcopy(CATALOG)
        zone = broken['safe_zone_library']['meta-ads-vertical-9x16']
        zone['safe_rect'] = [0.0, 0.0, 1.2, 1.0]
        self.assertTrue(any('outside the normalised canvas' in e for e in rf.validate_catalog(broken, SOURCES, CAPS)))
        broken = copy.deepcopy(CATALOG)
        broken['presets'][0]['recommended_resolution']['class'] = 'official_recommended'
        broken['presets'][0]['recommended_resolution']['source'] = 'trazo-internal'
        self.assertTrue(any('needs an official' in e for e in rf.validate_catalog(broken, SOURCES, CAPS)))

    def test_official_data_cites_official_sources_with_archived_quotes(self):
        registry = {s['id']: s for s in SOURCES['sources']}
        for preset in CATALOG['presets']:
            for field, node in rf._datums(preset):
                if node['class'] in rf.OFFICIAL:
                    source = registry[node['source']]
                    self.assertIn(source['kind'], ('official_doc', 'standard'), (preset['id'], field))
                    self.assertTrue(any(c.get('quote') for c in source['claims']), (preset['id'], field, source['id']))

    def test_unverified_and_trazo_data_are_never_presented_as_official(self):
        for preset in CATALOG['presets']:
            for field, node in rf._datums(preset):
                if node['class'] in ('trazo_preset', 'unverified'):
                    self.assertNotEqual(preset['verification_status'], 'verified', (preset['id'], field))
        self.assertEqual(BY_ID['youtube-shorts']['recommended_resolution']['class'], 'trazo_preset')
        self.assertEqual(BY_ID['youtube-shorts']['duration_s']['class'], 'official_required')

    def test_archive_hashes_match_the_registry_when_the_archive_is_present(self):
        archive = SKILL.parent.parent / 'research-raw'
        if not archive.exists():
            self.skipTest('research archive is not part of the portable package')
        for name, digest in SOURCES['research_archive_sha256'].items():
            self.assertEqual(hashlib.sha256((archive / name).read_bytes()).hexdigest(), digest)


class SafeZones(unittest.TestCase):
    def test_every_zone_is_inside_the_canvas_and_consistent(self):
        for zid, zone in CATALOG['safe_zone_library'].items():
            x0, y0, x1, y1 = zone['safe_rect']
            self.assertTrue(0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1, zid)
            area = (x1 - x0) * (y1 - y0) + sum((r['rect'][2] - r['rect'][0]) * (r['rect'][3] - r['rect'][1]) for r in zone['unsafe'])
            self.assertAlmostEqual(area, 1.0, places=3, msg=zid)

    def test_ads_are_never_applied_to_organic_presets(self):
        c = contract('Para un Reel de Instagram')
        zones = c['composition']['safe_zones']
        self.assertEqual([z['context'] for z in zones['applied']], ['organic'])
        self.assertEqual(zones['applied'][0]['basis'], 'trazo_recommendation')
        self.assertEqual([z['id'] for z in zones['reference_only_ads']], ['meta-ads-vertical-9x16'])
        self.assertFalse(zones['official_organic_zone'])

    def test_official_organic_zone_is_reported_as_official(self):
        zones = contract('video vertical de linkedin')['composition']['safe_zones']
        self.assertTrue(zones['official_organic_zone'])
        self.assertEqual(zones['applied'][0]['id'], 'linkedin-vertical-video-9x16')

    def test_internal_recommendations_are_labelled_and_use_the_internal_source(self):
        for zone in CATALOG['safe_zone_library'].values():
            if zone['basis'] == 'trazo_recommendation':
                self.assertEqual(zone['source'], 'trazo-internal')
                self.assertIn('NOT an official', zone['note'])

    def test_svg_references_render_for_every_zone(self):
        for zid, zone in CATALOG['safe_zone_library'].items():
            svg = rz.render(zone, CATALOG)
            self.assertTrue(svg.startswith('<svg') and svg.rstrip().endswith('</svg>'), zid)
            self.assertIn(zid, svg)
            if zone['context'] == 'ad':
                self.assertIn('ADS ONLY', svg)


class NaturalLanguage(unittest.TestCase):
    CASES = [
        ('Para YouTube Shorts', 'youtube-shorts', 'resolved'),
        ('PARA YOUTUBE SHORTS!!', 'youtube-shorts', 'resolved'),
        ('Para un Reel de Instagram', 'instagram-reels', 'resolved'),
        ('un reel', 'instagram-reels', 'resolved_with_assumption'),
        ('reel de facebook', 'facebook-reels', 'resolved'),
        ('Para TikTok', 'tiktok-video', 'resolved_with_assumption'),
        ('Para una publicación de LinkedIn', 'linkedin-image-post', 'resolved'),
        ('banner de LinkedIn', 'linkedin-banner-profile', 'resolved'),
        ('Para una miniatura de YouTube', 'youtube-thumbnail', 'resolved'),
        ('miniatura de Vimeo', 'vimeo-thumbnail', 'resolved'),
        ('Para una presentación', 'presentation-16x9', 'resolved'),
        ('presentación 4:3', 'presentation-4x3', 'resolved'),
        ('En formato cuadrado', 'generic-square', 'resolved'),
        ('Vertical para móvil', 'generic-vertical', 'resolved'),
        ('Quiero un MP4 Full HD', 'youtube-video-fullhd', 'resolved'),
        ('En 4K', 'youtube-video-4k', 'resolved'),
        ('historia de snapchat', 'snapchat-story', 'resolved'),
        ('story de facebook', 'facebook-stories', 'resolved'),
        ('para Pinterest', 'pinterest-pin-image', 'resolved_with_assumption'),
        ('estado de WhatsApp', 'whatsapp-status', 'resolved'),
        ('un GIF', 'gif-animation', 'resolved'),
        ('reels en facebook', 'facebook-reels', 'resolved'),
        ('una story en snapchat', 'snapchat-story', 'resolved'),
    ]

    def test_shared_alias_with_two_platforms_left_is_ambiguous_not_defaulted(self):
        c = contract('banner en linkedin')
        self.assertEqual(c['resolution']['status'], 'ambiguous')
        self.assertEqual(sorted(c['resolution']['candidates']), ['linkedin-banner-company', 'linkedin-banner-profile'])
        self.assertIsNone(c['resolution']['preset_id'])

    def test_alias_resolution(self):
        for text, expected, status in self.CASES:
            with self.subTest(text=text):
                c = contract(text)
                self.assertEqual(c['resolution']['preset_id'], expected)
                self.assertEqual(c['resolution']['status'], status)

    def test_explicit_dimensions_without_destination_make_a_custom_format(self):
        c = contract('1080 por 1920')
        self.assertEqual((c['resolution']['status'], c['composition']['aspect_ratio']), ('resolved_custom', '9:16'))
        self.assertEqual(c['export']['target'], {'width': 1080, 'height': 1920, 'basis': 'user_preference'})
        self.assertEqual(contract('1200x628')['composition']['aspect_ratio'], '300:157')

    def test_matching_dimensions_do_not_conflict(self):
        c = contract('Para YouTube Shorts 1080x1920')
        self.assertEqual(c['resolution']['conflicts'], [])
        self.assertEqual(c['export']['target']['basis'], 'user_preference')

    def test_delegated_selection_follows_the_formatos_boceto_preference(self):
        self.assertEqual(contract('Escoge el formato más adecuado')['composition']['aspect_ratio'], '1:1')
        c = contract('Escoge el formato más adecuado', geometry='vertical')
        self.assertEqual((c['composition']['aspect_ratio'], c['resolution']['method']), ('3:4', 'delegated_selection'))
        self.assertEqual(contract('', delegated=True, geometry='horizontal')['composition']['aspect_ratio'], '4:3')

    def test_unknown_destination_is_unresolved_not_guessed(self):
        c = contract('Para Mastodon')
        self.assertEqual((c['resolution']['status'], c['compliance']['status']), ('unresolved', 'unresolved'))
        self.assertIsNone(c['resolution']['preset_id'])

    def test_ambiguous_platform_combinations_are_reported(self):
        c = contract('para instagram y tiktok')
        self.assertEqual(c['resolution']['status'], 'ambiguous')
        self.assertIn('instagram-reels', c['resolution']['candidates'])
        self.assertIn('tiktok-video', c['resolution']['candidates'])

    def test_explicit_preset_id_and_custom_ratio(self):
        self.assertEqual(contract('', preset_id='vimeo-video')['destination']['preset'], 'vimeo-video')
        with self.assertRaises(ValueError):
            contract('', preset_id='nope')
        self.assertEqual(contract('', ratio='21:9')['composition']['ratio_terms'], [7, 3])
        with self.assertRaises(ValueError):
            contract('', ratio='0:5')

    def test_every_ratio_of_the_existing_catalog_is_resolvable(self):
        for ratio in ('1:1', '16:9', '9:16', '4:3', '3:4', '4:5', '3:2', '2:3', '21:9'):
            p, q = rf.parse_ratio(ratio)
            self.assertEqual(contract('', ratio=ratio)['composition']['ratio_terms'], [p, q])


class Conflicts(unittest.TestCase):
    def test_explicit_dimensions_that_contradict_the_destination_are_declared(self):
        c = contract('Para YouTube Shorts 1920x1080')
        self.assertEqual(c['compliance']['status'], 'conflict')
        self.assertEqual(c['resolution']['conflicts'][0]['kind'], 'explicit_dimensions_vs_destination')
        self.assertEqual(c['composition']['aspect_ratio'], '16:9')
        self.assertEqual(c['composition']['destination_aspect_ratio'], '9:16')

    def test_resolution_word_beyond_the_platform_maximum_conflicts(self):
        c = contract('YouTube Shorts en 4K')
        kinds = [x['kind'] for x in c['resolution']['conflicts']]
        self.assertIn('target_exceeds_platform_maximum', kinds)
        self.assertEqual((c['export']['target']['width'], c['export']['target']['height']), (2160, 3840))

    def test_platform_duration_and_fps_limits(self):
        self.assertEqual(checks(contract('YouTube Shorts', duration_s=200))['duration_platform'], 'conflict')
        self.assertNotIn('duration_platform', checks(contract('YouTube Shorts', duration_s=20)))
        self.assertEqual(checks(contract('instagram reels', fps=120))['fps_platform'], 'conflict')
        self.assertEqual(checks(contract('instagram stories', duration_s=90))['duration_platform'], 'conflict')

    def test_file_format_not_accepted_by_the_destination(self):
        self.assertEqual(checks(contract('youtube banner', file_format='gif'))['file_format'], 'conflict')

    def test_odd_dimensions_block_mp4(self):
        self.assertEqual(checks(contract('', width=1081, height=1921, file_format='mp4'))['even_dimensions'], 'blocked')


class ExporterReality(unittest.TestCase):
    def test_shorts_target_vs_what_the_exporter_delivers_today(self):
        c = contract('YouTube Shorts', file_format='mp4', duration_s=20, fps=30)
        self.assertEqual((c['export']['target']['width'], c['export']['target']['height']), (1080, 1920))
        self.assertEqual(c['export']['achievable_now'], {'width': 360, 'height': 640, 'limit': 'max side 640 px'})
        self.assertEqual(checks(c)['export_resolution'], 'partial')
        self.assertEqual(c['compliance']['status'], 'partial')

    def test_exporter_model_matches_the_real_export_of_session_2026_12_01(self):
        self.assertEqual(rf.exporter_size(1026, 1824, 640), (360, 640))

    def test_exporter_sizes_are_even_and_never_upscaled(self):
        self.assertEqual(rf.exporter_size(1001, 1000, 640), (640, 638))
        self.assertEqual(rf.exporter_size(300, 200, 640), (300, 200))
        for w, h in ((1081, 1921), (999, 1777), (641, 641), (7, 3)):
            got = rf.exporter_size(w, h, 640)
            self.assertEqual((got[0] % 2, got[1] % 2), (0, 0), (w, h))

    def test_exporter_durations_and_fps_are_not_overstated(self):
        self.assertEqual(checks(contract('YouTube Shorts', duration_s=30, file_format='mp4'))['duration_exporter'], 'partial')
        self.assertEqual(checks(contract('gif', fps=24))['fps_exporter'], 'partial')

    def test_unimplemented_formats_are_blocked_not_pretended(self):
        self.assertEqual(checks(contract('YouTube Shorts', file_format='webp'))['exporter'], 'blocked')
        self.assertIn('MP4 at 1080 px', ' '.join(CAPS['future_targets']))
        self.assertNotIn('webm', CAPS['formats'])

    def test_vector_and_png_exports_are_not_bound_to_a_pixel_size(self):
        self.assertEqual(checks(contract('svg'))['export_resolution'], 'meets')

    def test_platform_and_production_values_are_kept_apart(self):
        c = contract('YouTube Shorts', file_format='mp4')
        self.assertEqual(c['export']['duration_s']['platform']['max'], 180)
        self.assertEqual(c['export']['duration_s']['production_default'], 12)
        self.assertEqual(c['export']['duration_s']['production_options'], [6, 12, 20])


class CatalogIndependence(unittest.TestCase):
    def test_catalog_can_be_updated_without_touching_the_skill_or_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            edited = copy.deepcopy(CATALOG)
            for p in edited['presets']:
                if p['id'] == 'youtube-shorts':
                    p['duration_s']['max'] = 60
                    p['aliases'].append('yt vertical')
            path = Path(tmp) / 'catalog.json'
            path.write_text(json.dumps(edited), encoding='utf-8')
            catalog, sources, caps = rf.load_assets(catalog=path)
            c = rf.resolve('yt vertical', catalog, sources, caps, duration_s=90)
            self.assertEqual(c['resolution']['preset_id'], 'youtube-shorts')
            self.assertEqual(checks(c)['duration_platform'], 'conflict')
            self.assertEqual(rf.validate_catalog(catalog, sources, caps), [])

    def test_contract_distinguishes_every_required_layer(self):
        c = contract('YouTube Shorts', file_format='mp4')
        for key in ('request', 'resolution', 'destination', 'composition', 'generator', 'generated', 'adapted_canvas',
                    'export', 'constraints', 'environment', 'compliance'):
            self.assertIn(key, c)
        self.assertEqual(c['generator']['native_capabilities'], 'unknown')
        self.assertFalse(c['generated']['measured'])
        self.assertEqual(c['adapted_canvas']['status'], 'not_executed')
        self.assertEqual(c['composition']['canvas_policy'], {'preserve_original': True, 'allow_canvas_padding': True,
                                                            'allow_crop': False, 'allow_distortion': False,
                                                            'allow_master_scaling': False})


class AdapterCompatibility(unittest.TestCase):
    def test_envelope_check_against_the_effective_safe_rectangle(self):
        c = contract('YouTube Shorts')
        inside = rf.attach_envelope(copy.deepcopy(c), [300, 400, 700, 900], [1000, 1778])
        self.assertTrue(inside['composition']['envelope_check']['inside'])
        self.assertEqual(checks(inside)['envelope_in_safe_zone'], 'meets')
        low = rf.attach_envelope(copy.deepcopy(c), [300, 400, 700, 1500], [1000, 1778])
        self.assertFalse(low['composition']['envelope_check']['inside'])
        self.assertGreater(low['composition']['envelope_check']['overflow_px']['bottom'], 0)
        self.assertEqual(checks(low)['envelope_in_safe_zone'], 'partial')
        with self.assertRaises(ValueError):
            rf.envelope_check([0.1, 0.1, 0.9, 0.9], [0, 0, 1100, 100], [1000, 1000])
        margin_only = rf.attach_envelope(contract('youtube video'), [10, 10, 90, 90], [100, 100])
        self.assertEqual(checks(margin_only)['envelope_in_safe_zone'], 'meets')

    def test_envelope_without_an_organic_zone_is_unverified_not_assumed(self):
        c = rf.attach_envelope(contract('', preset_id='youtube-video-4k'), [10, 10, 90, 90], [100, 100])
        self.assertEqual(checks(c)['envelope_in_safe_zone'], 'unverified')
    def test_adapter_is_the_unchanged_staged_candidate(self):
        digest = hashlib.sha256((SKILL / 'scripts' / 'canvas_adapter.py').read_bytes()).hexdigest()
        self.assertEqual(digest, ADAPTER_SHA256)

    def test_contract_ratio_drives_the_adapter_and_records_its_evidence(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / 'sketch.png', Path(tmp) / 'sketch-9x16.png'
            Image.new('RGB', (200, 300), (255, 0, 255)).save(src)
            before = hashlib.sha256(src.read_bytes()).hexdigest()
            c = contract('YouTube Shorts', file_format='mp4')
            rf.attach_adaptation(c, src, dst, 1_000_000)
            report = c['adapted_canvas']
            self.assertEqual(report['status'], 'executed')
            self.assertEqual(report['output_size'], [207, 368])
            self.assertTrue(rf.exact_ratio(*report['output_size'], 9, 16))
            self.assertEqual(report['offset_xy'], [3, 34])
            self.assertEqual(report['source_sha256'], before)
            self.assertEqual(hashlib.sha256(src.read_bytes()).hexdigest(), before)
            self.assertEqual(checks(c)['canvas_adaptation'], 'meets')
            with Image.open(dst) as out:
                self.assertEqual(out.size, (207, 368))
                self.assertEqual(out.getpixel((3 + 5, 34 + 5)), (255, 0, 255))
                self.assertEqual(out.getpixel((0, 0)), (255, 255, 255))
            with self.assertRaises(FileExistsError):
                rf.attach_adaptation(contract('YouTube Shorts'), src, dst, 1_000_000)

    def test_the_adapter_never_scales_so_the_export_resolution_is_a_separate_step(self):
        c = contract('YouTube Shorts', file_format='mp4')
        self.assertEqual(c['adapted_canvas']['status'], 'not_executed')
        self.assertIn('allow_master_scaling', c['composition']['canvas_policy'])
        self.assertFalse(c['composition']['canvas_policy']['allow_master_scaling'])


class Portability(unittest.TestCase):
    def test_skill_files_have_no_machine_specific_paths(self):
        pattern = re.compile(r'[A-Za-z]:\\|/Users/|/home/|\\Users\\')
        for path in SKILL.rglob('*'):
            if path.is_file() and path.suffix in ('.md', '.json', '.py', '.svg'):
                if path.name == 'test_publication_formats.py':
                    continue
                self.assertIsNone(pattern.search(path.read_text(encoding='utf-8')), path.name)

    def test_scripts_use_only_the_standard_library_and_the_adapter(self):
        stdlib = set(sys.stdlib_module_names)
        for name in ('resolve_format.py', 'render_safe_zones.py'):
            tree = ast.parse((SKILL / 'scripts' / name).read_text(encoding='utf-8'))
            for node in ast.walk(tree):
                modules = [a.name.split('.')[0] for a in node.names] if isinstance(node, ast.Import) else \
                    [node.module.split('.')[0]] if isinstance(node, ast.ImportFrom) and node.module else []
                for module in modules:
                    self.assertTrue(module in stdlib or module in ('resolve_format', 'canvas_adapter'), (name, module))

    def test_skill_md_is_compact_and_links_resolve(self):
        text = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        self.assertLess(len(text.splitlines()), 70)
        self.assertRegex(text, r'(?m)^name: formatos-boceto$')
        self.assertRegex(text, r'version: "0\.2\.0-rc\.1"')
        for target in re.findall(r'\]\(([^)#]+)\)', text):
            self.assertTrue((SKILL / target).exists(), target)

    def test_data_files_are_utf8_json_with_versions(self):
        for name in ('publication-presets.json', 'platform-sources.json', 'exporter-capabilities.json'):
            data = json.loads((SKILL / 'assets' / name).read_text(encoding='utf-8'))
            self.assertEqual(data['schema_version'], '1.0')

    def test_behaviour_instructions_do_not_embed_changeable_platform_numbers(self):
        for name in ('SKILL.md', 'references/publication-formats.md', 'references/output-contract.md', 'references/safe-zones.md'):
            text = (SKILL / name).read_text(encoding='utf-8')
            for number in ('1080', '1920', '180 s', '2160', '3840'):
                if name == 'references/output-contract.md':
                    continue
                self.assertNotIn(number, text, (name, number))


if __name__ == '__main__':
    unittest.main()
