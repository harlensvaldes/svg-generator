"""Independent tests for the publication-format catalog and resolver. No images are generated.

Run from the skill folder:  python -m unittest discover -s tests -v
"""
import ast
import copy
import hashlib
import json
import re
import shutil
import subprocess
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
    """Flatten every status dimension of the contract into {check id: status or severity}."""
    comp, out = c['compliance'], {}
    for section in ('obligations', 'environment', 'data_verification'):
        out.update({k['id']: k['status'] for k in comp[section]['checks']})
    out.update({w['id']: w['severity'] for w in comp['composition_warnings']})
    out.update({p['id']: p['status'] for p in comp['preferences']})
    return out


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
        archives = [SKILL.parent.parent / 'research-raw',
                    SKILL.parent.parent.parent / 'TS-PUBLICATION-FORMATS-001' / 'research-raw']
        archive = next((a for a in archives if a.exists()), None)
        if archive is None:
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
        layers = c['composition']['layers']
        self.assertEqual(layers['official_safe_zones']['organic'], [])
        self.assertEqual([z['id'] for z in layers['internal_recommendations']['zones']], ['trazo-vertical-9x16-conservative'])
        self.assertEqual(layers['internal_recommendations']['zones'][0]['basis'], 'trazo_recommendation')
        self.assertEqual([z['id'] for z in layers['official_safe_zones']['ads_reference_only']], ['meta-ads-vertical-9x16'])
        self.assertEqual(checks(c)['official_organic_safe_zone'], 'not_published')

    def test_official_organic_zone_is_reported_as_official(self):
        zones = contract('video vertical de linkedin')['composition']['layers']['official_safe_zones']
        self.assertEqual(zones['organic'][0]['id'], 'linkedin-vertical-video-9x16')
        self.assertEqual(zones['organic_rect'], zones['organic'][0]['safe_rect'])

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
        ('Quiero un MP4 Full HD', 'generic-video-fullhd', 'resolved'),
        ('En 4K', 'generic-video-4k', 'resolved'),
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
        self.assertEqual((c['resolution']['status'], c['compliance']['obligations']['status']), ('unresolved', 'not_evaluated'))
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
        self.assertEqual(c['compliance']['obligations']['status'], 'conflict')
        self.assertEqual(c['resolution']['conflicts'][0]['kind'], 'explicit_dimensions_vs_destination')
        self.assertEqual(c['composition']['aspect_ratio'], '16:9')
        self.assertEqual(c['composition']['destination_aspect_ratio'], '9:16')

    def test_resolution_word_beyond_the_platform_maximum_conflicts(self):
        c = contract('YouTube Shorts en 4K')
        kinds = [x['kind'] for x in c['resolution']['conflicts']]
        self.assertIn('target_exceeds_platform_maximum', kinds)
        self.assertEqual((c['export']['target']['width'], c['export']['target']['height']), (2160, 3840))

    def test_platform_duration_and_fps_limits(self):
        self.assertEqual(checks(contract('YouTube Shorts', duration_s=200))['duration_above_platform_maximum'], 'conflict')
        self.assertNotIn('duration_above_platform_maximum', checks(contract('YouTube Shorts', duration_s=20)))
        reels = contract('instagram reels', fps=120)
        self.assertEqual(checks(reels)['fps_outside_platform_range'], 'outside_recommendation')
        self.assertEqual(reels['compliance']['obligations']['status'], 'meets')
        self.assertEqual(checks(contract('instagram stories', duration_s=90))['duration_above_platform_maximum'], 'conflict')

    def test_file_format_not_accepted_by_the_destination(self):
        self.assertEqual(checks(contract('youtube shorts', file_format='gif'))['file_format_not_accepted'], 'conflict')
        banner = contract('youtube banner', file_format='gif')
        self.assertEqual(checks(banner)['file_format'], 'outside_recommendation')
        self.assertEqual(banner['compliance']['obligations']['status'], 'meets')

    def test_odd_dimensions_block_mp4(self):
        self.assertEqual(checks(contract('', width=1081, height=1921, file_format='mp4'))['even_dimensions'], 'blocked')


class ExporterReality(unittest.TestCase):
    def test_shorts_target_vs_what_the_exporter_delivers_today(self):
        c = contract('YouTube Shorts', file_format='mp4', duration_s=20, fps=30)
        self.assertEqual((c['export']['target']['width'], c['export']['target']['height']), (1080, 1920))
        self.assertEqual(c['export']['achievable_now'], {'width': 360, 'height': 640, 'limit': 'max side 640 px'})
        self.assertEqual(checks(c)['export_resolution'], 'partial')
        self.assertEqual(c['compliance']['environment']['status'], 'partial')
        self.assertEqual(c['compliance']['obligations']['status'], 'meets')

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
            self.assertEqual(checks(c)['duration_above_platform_maximum'], 'conflict')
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
        inside = rf.attach_composition(copy.deepcopy(c), [1000, 1778], ink_bbox=[300, 400, 700, 900])
        self.assertTrue(inside['composition']['layers']['ink_envelope']['internal_recommendation']['inside'])
        self.assertNotIn('ink_envelope_vs_internal_recommendation', checks(inside))
        low = rf.attach_composition(copy.deepcopy(c), [1000, 1778], ink_bbox=[300, 400, 700, 1500])
        envelope = low['composition']['layers']['ink_envelope']['internal_recommendation']
        self.assertFalse(envelope['inside'])
        self.assertGreater(envelope['overflow_px']['bottom'], 0)
        self.assertEqual(checks(low)['ink_envelope_vs_internal_recommendation'], 'info')
        with self.assertRaises(ValueError):
            rf.box_vs_rect([0.1, 0.1, 0.9, 0.9], [0, 0, 1100, 100], [1000, 1000])
        margin_only = rf.attach_composition(contract('youtube video'), [100, 100], ink_bbox=[10, 10, 90, 90])
        self.assertTrue(margin_only['composition']['layers']['ink_envelope']['compositional_margins']['inside'])

    def test_envelope_without_an_organic_zone_is_unverified_not_assumed(self):
        c = rf.attach_composition(contract('', preset_id='youtube-video-4k'), [100, 100], ink_bbox=[10, 10, 90, 90])
        envelope = c['composition']['layers']['ink_envelope']
        self.assertNotIn('official_organic_zone', envelope)
        self.assertNotIn('internal_recommendation', envelope)
        self.assertEqual(c['compliance']['composition_warnings'], [])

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
        self.assertRegex(text, r'version: "0\.3\.0-rc\.1"')
        self.assertEqual(rf.VERSION, '0.3.0-rc.1')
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


class ConsolidationAdjustments(unittest.TestCase):
    """Only the checks needed for the architect's adjustments of PUBLICATION-FORMATS-CONSOLIDATION-001."""

    def test_generic_resolutions_do_not_attribute_a_platform(self):
        for text, expected, size in (('MP4 Full HD', 'generic-video-fullhd', (1920, 1080)),
                                     ('Vídeo 4K', 'generic-video-4k', (3840, 2160)),
                                     ('QHD', 'generic-video-qhd', (2560, 1440)),
                                     ('HD horizontal', 'generic-video-hd', (1280, 720))):
            with self.subTest(text=text):
                c = contract(text)
                self.assertEqual((c['resolution']['status'], c['resolution']['preset_id']), ('resolved', expected))
                self.assertEqual(c['destination']['platform'], 'generic')
                self.assertEqual((c['export']['target']['width'], c['export']['target']['height']), size)
        self.assertEqual(contract('Full HD vertical')['export']['target'], {'width': 1080, 'height': 1920, 'basis': 'trazo_preset'})

    def test_a_named_platform_applies_its_own_preset_and_restrictions(self):
        self.assertEqual(contract('MP4 Full HD para YouTube')['resolution']['preset_id'], 'youtube-video-fullhd')
        self.assertEqual(contract('un vídeo 4K para YouTube')['resolution']['preset_id'], 'youtube-video-4k')
        shorts_4k = contract('YouTube Shorts en 4K')
        self.assertEqual(shorts_4k['resolution']['preset_id'], 'youtube-shorts')
        self.assertIn('target_exceeds_platform_maximum', checks(shorts_4k))
        reel = contract('Reel de Instagram en Full HD')
        self.assertEqual(reel['resolution']['preset_id'], 'instagram-reels')
        self.assertEqual((reel['export']['target']['width'], reel['export']['target']['height']), (1080, 1920))

    def test_validator_rejects_bare_resolution_aliases_on_platform_presets(self):
        broken = copy.deepcopy(CATALOG)
        next(p for p in broken['presets'] if p['id'] == 'youtube-video-4k')['aliases'].append('8k uhd')
        next(p for p in broken['presets'] if p['id'] == 'youtube-video-qhd')['aliases'].append('1440p')
        errors = rf.validate_catalog(broken, SOURCES, CAPS)
        self.assertTrue(any('bare resolution alias' in e and '1440p' in e for e in errors))

    def test_existing_preset_dimensions_are_unchanged(self):
        expected = {'youtube-shorts': (1080, 1920), 'youtube-video-hd': (1280, 720), 'youtube-video-fullhd': (1920, 1080),
                    'youtube-video-qhd': (2560, 1440), 'youtube-video-4k': (3840, 2160), 'instagram-reels': (1080, 1920),
                    'linkedin-image-post': (1080, 1080), 'presentation-16x9': (1920, 1080), 'facebook-cover': (851, 315)}
        for pid, size in expected.items():
            rec = BY_ID[pid]['recommended_resolution']
            self.assertEqual((rec['width'], rec['height']), size, pid)

    def test_real_incompatibility_stays_an_obligation_conflict(self):
        c = contract('Un personaje para YouTube Shorts en formato horizontal 1920×1080')
        self.assertEqual(c['resolution']['preset_id'], 'youtube-shorts')
        kinds = {x['kind'] for x in c['resolution']['conflicts']}
        self.assertEqual(kinds, {'orientation_not_accepted', 'explicit_dimensions_vs_destination'})
        self.assertEqual(c['compliance']['obligations']['status'], 'conflict')

    def test_preset_preferences_never_degrade_obligations(self):
        c = contract('Para un Reel de Instagram 1080x1080')
        self.assertEqual(checks(c)['explicit_dimensions'], 'overrides_preset')
        self.assertEqual(c['compliance']['obligations']['status'], 'meets')
        self.assertEqual(c['resolution']['conflicts'], [])

    def test_composition_layers_are_separate_and_non_binding_except_the_canvas(self):
        layers = contract('YouTube Shorts')['composition']['layers']
        self.assertEqual(set(layers), {'canvas_bounds', 'compositional_margins', 'official_safe_zones',
                                       'internal_recommendations', 'essential_regions', 'ink_envelope'})
        self.assertTrue(layers['canvas_bounds']['binding'])
        for name in ('compositional_margins', 'official_safe_zones', 'internal_recommendations'):
            self.assertFalse(layers[name]['binding'], name)
        self.assertEqual(layers['internal_recommendations']['rect'], [0.11, 0.14, 0.89, 0.65])

    def test_face_inside_feet_outside_is_a_warning_and_never_suggests_cropping(self):
        base = contract('YouTube Shorts', file_format='mp4')
        before = {k: base['compliance'][k]['status'] for k in ('obligations', 'environment', 'data_verification')}
        c = rf.attach_composition(base, [1026, 1824], ink_bbox=[95, 360, 921, 1532],
                                  essential={'face': [375, 360, 735, 700], 'feet': [95, 1380, 921, 1532]})
        after = {k: c['compliance'][k]['status'] for k in ('obligations', 'environment', 'data_verification')}
        self.assertEqual(before, after)
        found = checks(c)
        self.assertNotIn('essential_face_vs_internal_recommendation', found)
        self.assertEqual(found['essential_feet_vs_internal_recommendation'], 'advisory')
        self.assertEqual(found['ink_envelope_vs_internal_recommendation'], 'info')
        regions = {r['name']: r for r in c['composition']['layers']['essential_regions']['regions']}
        self.assertTrue(regions['face']['internal_recommendation']['inside'])
        self.assertFalse(regions['feet']['internal_recommendation']['inside'])
        for warning in c['compliance']['composition_warnings']:
            self.assertIn('not allowed', warning['detail'])
            self.assertNotRegex(warning['detail'].lower(), r'\b(crop it|crop the|recorta)\b')

    def test_agent_eval_findings(self):
        # PNG is exported at the working-sketch size: never report the publication size as met.
        for text in ('Una miniatura de YouTube', 'Una ilustración para una presentación 16:9'):
            c = contract(text)
            self.assertEqual(checks(c)['export_resolution'], 'unverified', text)
            self.assertEqual(c['compliance']['environment']['status'], 'unverified', text)
        self.assertEqual(checks(contract('svg'))['export_resolution'], 'meets')
        # A ratio written in the request is read without --ratio, also next to a preset alias.
        custom = contract('Una ilustración con formato personalizado 7:5')
        self.assertEqual((custom['resolution']['status'], custom['composition']['aspect_ratio']), ('resolved_custom', '7:5'))
        self.assertEqual(contract('feed horizontal de instagram 1.91:1')['composition']['aspect_ratio'], '191:100')
        reel = contract('Reel de Instagram en 1:1')
        self.assertEqual((reel['composition']['aspect_ratio'], checks(reel)['explicit_ratio']), ('1:1', 'overrides_preset'))
        self.assertEqual(reel['compliance']['obligations']['status'], 'meets')
        self.assertIn('explicit_ratio_vs_destination', checks(contract('YouTube Shorts 16:9')))
        # The CLI prints UTF-8 whatever the console code page is.
        env = dict(__import__('os').environ, PYTHONIOENCODING='cp1252')
        out = subprocess.run([sys.executable, str(SKILL / 'scripts' / 'resolve_format.py'), 'resolve', 'animación ≥ 4K'],
                             capture_output=True, env=env)
        self.assertEqual(out.returncode, 0, out.stderr.decode('utf-8', 'replace')[-300:])
        self.assertEqual(json.loads(out.stdout.decode('utf-8'))['resolution']['preset_id'], 'generic-video-4k')

    def test_exporter_capabilities_are_bound_to_a_revision(self):
        revision = CAPS['exporter_revision']
        self.assertRegex(revision['git_commit'], r'^[0-9a-f]{40}$')
        self.assertEqual(contract('YouTube Shorts')['compliance']['environment']['exporter_revision'], revision['git_commit'])
        repo = SKILL.parents[4] if len(SKILL.parents) > 4 else None
        if repo is None or not (repo / '.git').exists() or shutil.which('git') is None:
            self.skipTest('TrazoStudio repository not available; revision cannot be compared')
        for path, blob in revision['git_blob_ids'].items():
            current = subprocess.run(['git', 'hash-object', path], cwd=repo, capture_output=True, text=True).stdout.strip()
            self.assertEqual(current, blob, f'{path} changed: re-inspect the exporter before trusting the capabilities')


if __name__ == '__main__':
    unittest.main()
