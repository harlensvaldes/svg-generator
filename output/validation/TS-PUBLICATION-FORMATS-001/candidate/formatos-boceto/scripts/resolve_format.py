"""Deterministic publication-format resolver for formatos-boceto.

The agent interprets the request semantically; this tool only resolves aliases against the
catalog, does the geometry arithmetic and verifies the result. It never generates or scales
images. Standard library only (Pillow is needed solely by canvas_adapter.py, used with --image).

    python resolve_format.py validate
    python resolve_format.py list
    python resolve_format.py resolve "Quiero una tortuga karateka para YouTube Shorts" --format mp4
"""
import argparse
import json
import math
import re
import sys
import unicodedata
from pathlib import Path

VERSION = '0.2.0-rc.1'
CONTRACT_VERSION = '1.0'
ASSETS = Path(__file__).resolve().parents[1] / 'assets'
FACT_CLASSES = ('official_required', 'official_supported', 'official_recommended',
                'trazo_preset', 'user_preference', 'unverified')
OFFICIAL = FACT_CLASSES[:3]
SOURCE_KINDS = ('official_doc', 'standard', 'implementation', 'internal')
STATUSES = ('verified', 'partially_verified', 'unverified', 'internal')
CONTEXTS = ('organic', 'ad', 'any')
DELEGATED_RATIO = {'compact': (1, 1), 'vertical': (3, 4), 'horizontal': (4, 3)}
KEYWORD_PRESETS = (('vertical', 'generic-vertical'), ('square', 'generic-square'), ('horizontal', 'generic-horizontal'))
RESOLUTION_WORDS = {'4k': (3840, 2160), 'uhd': (3840, 2160), '2160p': (3840, 2160), 'qhd': (2560, 1440),
                    '2k': (2560, 1440), '1440p': (2560, 1440), 'full hd': (1920, 1080), 'fullhd': (1920, 1080),
                    'fhd': (1920, 1080), '1080p': (1920, 1080), '720p': (1280, 720)}
FORMAT_WORDS = ('mp4', 'gif', 'png', 'svg')
DELEGATION = ('escoge el formato', 'elige el formato', 'el formato mas adecuado', 'el mas adecuado',
              'mejor formato', 'choose the best format', 'pick the best format')
DIM_RE = re.compile(r'\b(\d{2,5})\s*(?:x|por|by)\s*(\d{2,5})\b')
DATUM_KEYS = ('recommended_resolution', 'min_dimensions', 'max_dimensions', 'file_formats', 'duration_s', 'fps',
              'max_file_size_mb', 'physical_size')


def load_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def load_assets(catalog=None, sources=None, capabilities=None):
    return (load_json(catalog or ASSETS / 'publication-presets.json'),
            load_json(sources or ASSETS / 'platform-sources.json'),
            load_json(capabilities or ASSETS / 'exporter-capabilities.json'))


def normalize(text):
    text = unicodedata.normalize('NFKD', str(text).lower().replace('×', ' x '))
    text = ''.join(c for c in text if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9:.]+', ' ', text).strip()


def reduce_ratio(w, h):
    g = math.gcd(w, h)
    return w // g, h // g


def parse_ratio(text):
    m = re.fullmatch(r'(\d+)\s*:\s*(\d+)', str(text).strip())
    if not m or int(m[1]) <= 0 or int(m[2]) <= 0:
        raise ValueError(f'Invalid aspect ratio: {text!r}')
    return reduce_ratio(int(m[1]), int(m[2]))


def orientation_of(p, q):
    return 'square' if p == q else 'portrait' if q > p else 'landscape'


def exact_ratio(w, h, p, q):
    return w * q == h * p


def exporter_size(width, height, limit):
    """Model of studio/static/animation-export.js dimensions(): scale to the limit, floor to even."""
    scale = min(1, limit / max(width, height))
    return (max(2, math.floor(width * scale / 2) * 2), max(2, math.floor(height * scale / 2) * 2))


# ---------------------------------------------------------------- validation

def _datums(preset):
    for key in DATUM_KEYS:
        if isinstance(preset.get(key), dict):
            yield key, preset[key]
    for i, alt in enumerate(preset.get('alternative_resolutions', [])):
        yield f'alternative_resolutions[{i}]', alt


def validate_catalog(catalog, sources, capabilities):
    """Return error strings; an empty list means the catalog is coherent and traceable."""
    errors = []
    registry = {s['id']: s for s in sources.get('sources', [])}
    if len(registry) != len(sources.get('sources', [])):
        errors.append('duplicate source ids')
    for s in registry.values():
        if s.get('kind') not in SOURCE_KINDS:
            errors.append(f"source {s['id']}: invalid kind")
        if s.get('kind') != 'internal' and not str(s.get('url', '')).startswith('https://'):
            errors.append(f"source {s['id']}: non-internal sources need an https url")
        if not s.get('accessed'):
            errors.append(f"source {s['id']}: missing accessed date")
    library = catalog.get('safe_zone_library', {})
    for zid, zone in library.items():
        errors += _check_zone(zid, zone, registry)
    platforms = catalog.get('platforms', {})
    ids = [p['id'] for p in catalog['presets']]
    if len(ids) != len(set(ids)):
        errors.append('duplicate preset ids')
    owners = {}
    for preset in catalog['presets']:
        errors += _check_preset(preset, registry, library, platforms, capabilities, owners)
    for pid, platform in platforms.items():
        if platform.get('default_preset') and platform['default_preset'] not in ids:
            errors.append(f'platform {pid}: unknown default_preset')
        for alias in platform.get('aliases', []):
            if normalize(alias) in owners:
                errors.append(f'platform alias {alias!r} collides with a preset alias')
    shared = set()
    for item in catalog.get('ambiguous_aliases', []):
        key = normalize(item['alias'])
        if key in owners or key in shared:
            errors.append(f"ambiguous alias {item['alias']!r} is not unique")
        shared.add(key)
        if item['default'] not in item['candidates'] or any(c not in ids for c in item['candidates']):
            errors.append(f"ambiguous alias {item['alias']!r}: invalid candidates or default")
    return errors


def _check_preset(preset, registry, library, platforms, capabilities, owners):
    errors, pid = [], preset['id']
    if preset.get('platform') not in platforms:
        errors.append(f'{pid}: unknown platform')
    if preset.get('verification_status') not in STATUSES:
        errors.append(f'{pid}: invalid verification_status')
    if preset.get('context') not in CONTEXTS:
        errors.append(f'{pid}: invalid context')
    try:
        p, q = parse_ratio(preset['aspect_ratio'])
    except (KeyError, ValueError) as error:
        return errors + [f'{pid}: {error}']
    if f'{p}:{q}' != preset['aspect_ratio']:
        errors.append(f'{pid}: aspect_ratio is not reduced')
    if preset.get('orientation') != orientation_of(p, q):
        errors.append(f'{pid}: orientation does not match the ratio')
    for field, node in _datums(preset):
        klass, source = node.get('class'), node.get('source')
        if klass not in FACT_CLASSES:
            errors.append(f'{pid}.{field}: invalid class {klass}')
        if source not in registry:
            errors.append(f'{pid}.{field}: unknown source {source}')
        elif klass in OFFICIAL and registry[source]['kind'] not in ('official_doc', 'standard'):
            errors.append(f'{pid}.{field}: {klass} needs an official or standard source, got {registry[source]["kind"]}')
        elif klass in ('trazo_preset', 'unverified') and klass == 'trazo_preset' and source is None:
            errors.append(f'{pid}.{field}: missing source')
        if 'width' in node:
            ratio = parse_ratio(node['aspect_ratio']) if node.get('aspect_ratio') else (p, q)
            w, h = node['width'], node['height']
            if field in ('recommended_resolution',) or field.startswith('alternative'):
                if not exact_ratio(w, h, *ratio) and not node.get('ratio_exception'):
                    errors.append(f'{pid}.{field}: {w}x{h} does not match {ratio[0]}:{ratio[1]}')
                elif exact_ratio(w, h, *ratio) and node.get('ratio_exception'):
                    errors.append(f'{pid}.{field}: ratio_exception set on an exact ratio')
    rec = preset.get('recommended_resolution')
    if rec:
        for label, op in (('min_dimensions', lambda a, b: a < b), ('max_dimensions', lambda a, b: a > b)):
            bound = preset.get(label)
            for axis in ('width', 'height'):
                if bound and bound.get(axis) is not None and op(rec[axis], bound[axis]):
                    errors.append(f'{pid}: recommended {axis} violates {label}')
    for zid in preset.get('safe_zones', []):
        if zid not in library:
            errors.append(f'{pid}: unknown safe zone {zid}')
    formats = (preset.get('file_formats') or {}).get('value', [])
    known = set(capabilities['formats']) | set(capabilities.get('not_exportable_known', []))
    ytlike = {'mov', 'mpeg-1', 'mpeg-2', 'mpg', 'avi', 'wmv', 'mpegps', 'flv', '3gpp', 'dnxhr', 'prores', 'cineform', 'hevc',
              'webm', 'm4v', 'mkv', 'heic', 'bmp', 'tiff', 'jpeg', 'jpg', 'webp', 'mp4', 'gif', 'png', 'svg'}
    for fmt in formats:
        if fmt not in ytlike | known:
            errors.append(f'{pid}: unknown file format token {fmt}')
    if preset.get('verification_status') == 'verified':
        weak = [f for f, n in _datums(preset) if n.get('class') in ('trazo_preset', 'unverified')]
        if weak:
            errors.append(f'{pid}: marked verified but has trazo_preset/unverified data in {weak}')
    for alias in preset.get('aliases', []):
        key = normalize(alias)
        if owners.setdefault(key, pid) != pid:
            errors.append(f'alias {alias!r} shared by {owners[key]} and {pid}')
    return errors


def _check_zone(zid, zone, registry):
    errors, where = [], f'safe zone {zid}'
    if zone.get('context') not in ('organic', 'ad'):
        errors.append(f'{where}: context must be organic or ad')
    if zone.get('basis') not in ('official', 'trazo_recommendation'):
        errors.append(f'{where}: invalid basis')
    src = registry.get(zone.get('source'))
    if src is None:
        errors.append(f'{where}: unknown source')
    elif zone.get('basis') == 'official' and src['kind'] not in ('official_doc', 'standard'):
        errors.append(f'{where}: official zone needs an official source')
    elif zone.get('basis') == 'trazo_recommendation' and src['kind'] != 'internal':
        errors.append(f'{where}: an internal recommendation must not cite an official source')
    rects = {'safe_rect': zone.get('safe_rect')}
    rects.update({f"unsafe:{u['name']}": u['rect'] for u in zone.get('unsafe', [])})
    for name, rect in rects.items():
        x0, y0, x1, y1 = rect
        if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):
            errors.append(f'{where}.{name}: rectangle outside the normalised canvas')
    x0, y0, x1, y1 = zone['safe_rect']
    for u in zone.get('unsafe', []):
        a0, b0, a1, b1 = u['rect']
        if min(x1, a1) - max(x0, a0) > 1e-6 and min(y1, b1) - max(y0, b0) > 1e-6:
            errors.append(f"{where}: safe_rect overlaps unsafe region {u['name']}")
    return errors


# ----------------------------------------------------------------- resolution

def _index(catalog):
    entries = []
    for preset in catalog['presets']:
        for alias in preset.get('aliases', []):
            entries.append((tuple(normalize(alias).split()), 'preset', [preset['id']], preset['platform'], None))
    for pid, platform in catalog.get('platforms', {}).items():
        for alias in platform.get('aliases', []):
            entries.append((tuple(normalize(alias).split()), 'platform', [], pid, None))
    for item in catalog.get('ambiguous_aliases', []):
        entries.append((tuple(normalize(item['alias']).split()), 'shared', item['candidates'], None, item['default']))
    return entries


def _contains(tokens, needle):
    n = len(needle)
    return n > 0 and any(tuple(tokens[i:i + n]) == needle for i in range(len(tokens) - n + 1))


def match_text(text, catalog):
    """Alias matching only. Returns (status, preset_id, candidates, notes)."""
    tokens = normalize(text).split()
    by_id = {p['id']: p for p in catalog['presets']}
    hits = [(len(a), len(' '.join(a)), kind, ids, plat, default)
            for a, kind, ids, plat, default in _index(catalog) if _contains(tokens, a)]
    platforms = sorted({h[4] for h in hits if h[2] == 'platform'})
    specific = [h for h in hits if h[2] in ('preset', 'shared')]
    if specific:
        best = max((h[0], h[1]) for h in specific)
        top = [h for h in specific if (h[0], h[1]) == best]
        candidates = sorted({i for h in top for i in h[3]})
        if len(candidates) > 1 and platforms:
            narrowed = [i for i in candidates if by_id[i]['platform'] in platforms]
            candidates = narrowed or candidates
        if len(candidates) == 1:
            return 'resolved', candidates[0], candidates, []
        defaults = [h[5] for h in top if h[2] == 'shared' and h[5] in candidates]
        if defaults:
            return 'resolved_with_assumption', defaults[0], candidates, [
                f'alias is shared by {candidates}; assumed {defaults[0]}']
        return 'ambiguous', None, candidates, ['several presets share the best alias match']
    if len(platforms) == 1:
        platform = catalog['platforms'][platforms[0]]
        candidates = [p['id'] for p in catalog['presets'] if p['platform'] == platforms[0]]
        if platform.get('default_preset'):
            return 'resolved_with_assumption', platform['default_preset'], candidates, [
                f"only the platform {platforms[0]} was named; assumed {platform['default_preset']}"]
        return 'ambiguous', None, candidates, ['platform named without a placement']
    if len(platforms) > 1:
        return 'ambiguous', None, [p['id'] for p in catalog['presets'] if p['platform'] in platforms], [
            'several platforms named']
    return 'unresolved', None, [], []


def parse_explicit(text):
    """Explicit dimensions, resolution words and file-format words found in free text."""
    norm = normalize(text)
    out = {}
    m = DIM_RE.search(norm)
    if m:
        out['width'], out['height'] = int(m[1]), int(m[2])
    for word in sorted(RESOLUTION_WORDS, key=len, reverse=True):
        if re.search(rf'\b{re.escape(word)}\b', norm):
            out['resolution_word'] = word
            break
    for word in FORMAT_WORDS:
        if re.search(rf'\b{word}\b', norm):
            out['format'] = word
    return out


def _delegated_in(text):
    norm = normalize(text)
    return any(phrase in norm for phrase in DELEGATION)


def resolve(text='', catalog=None, sources=None, capabilities=None, preset_id=None, width=None, height=None,
            ratio=None, file_format=None, duration_s=None, fps=None, delegated=False, geometry=None):
    if catalog is None or capabilities is None:
        default_catalog, _, default_caps = load_assets()
        catalog, capabilities = catalog or default_catalog, capabilities or default_caps
    explicit = parse_explicit(text)
    for key, value in (('width', width), ('height', height), ('format', file_format), ('duration_s', duration_s),
                       ('fps', fps), ('ratio', ratio)):
        if value is not None:
            explicit[key] = value
    delegated = delegated or _delegated_in(text)
    by_id = {p['id']: p for p in catalog['presets']}
    notes, candidates, method, status, chosen = [], [], 'none', 'unresolved', None
    if preset_id:
        if preset_id not in by_id:
            raise ValueError(f'Unknown preset id: {preset_id}')
        status, chosen, method = 'resolved', preset_id, 'explicit_preset_id'
    else:
        status, chosen, candidates, notes = match_text(text, catalog)
        method = 'alias_match' if chosen or candidates else 'none'
        if not chosen and not candidates:
            norm = normalize(text)
            keyword = next((preset for word, preset in KEYWORD_PRESETS if re.search(rf'\b{word}\b', norm)), None)
            if keyword is None and re.search(r'\b(cuadrad\w*)\b', norm):
                keyword = 'generic-square'
            if keyword is None and re.search(r'\b(movil|celular|mobile)\b', norm):
                keyword = 'generic-vertical'
            if keyword:
                status, chosen, method = 'resolved_with_assumption', keyword, 'orientation_keyword'
                notes.append(f'orientation word mapped to the generic preset {keyword}')
    preset = by_id.get(chosen)
    if preset is None:
        custom = _custom_geometry(explicit, delegated, geometry)
        if custom is None:
            return _unresolved(text, explicit, status, method, candidates, notes, catalog)
        status, method = 'resolved_custom', custom['method']
        notes.append(custom['note'])
        preset = _custom_preset(custom)
    return _contract(text, explicit, {'status': status, 'method': method, 'preset_id': preset['id'],
                                      'candidates': candidates, 'notes': notes}, preset, catalog, capabilities)


def _custom_geometry(explicit, delegated, geometry):
    if 'width' in explicit and 'height' in explicit:
        return {'method': 'explicit_dimensions', 'width': explicit['width'], 'height': explicit['height'],
                'ratio': reduce_ratio(explicit['width'], explicit['height']), 'note': 'custom format from explicit dimensions'}
    if 'ratio' in explicit:
        return {'method': 'explicit_ratio', 'ratio': parse_ratio(explicit['ratio']), 'note': 'custom aspect ratio'}
    if 'resolution_word' in explicit:
        w, h = RESOLUTION_WORDS[explicit['resolution_word']]
        return {'method': 'resolution_word', 'width': w, 'height': h, 'ratio': reduce_ratio(w, h),
                'note': f"resolution word {explicit['resolution_word']!r} read as the 16:9 landscape size"}
    if delegated:
        ratio = DELEGATED_RATIO[geometry or 'compact']
        return {'method': 'delegated_selection', 'ratio': ratio,
                'note': f"delegated choice by subject geometry {geometry or 'compact'} (formatos-y-composicion preference)"}
    return None


def _custom_preset(custom):
    p, q = custom['ratio']
    preset = {'id': 'custom', 'name': 'Custom format', 'platform': 'generic', 'placement': 'custom',
              'content_type': 'any', 'context': 'any', 'aspect_ratio': f'{p}:{q}', 'orientation': orientation_of(p, q),
              'verification_status': 'internal', 'safe_zones': [], 'constraints': [], 'custom': True}
    if 'width' in custom:
        preset['recommended_resolution'] = {'width': custom['width'], 'height': custom['height'],
                                            'class': 'user_preference', 'source': 'trazo-internal'}
    return preset


def _unresolved(text, explicit, status, method, candidates, notes, catalog):
    return {'contract_version': CONTRACT_VERSION, 'resolver_version': VERSION, 'catalog_version': catalog.get('catalog_version'),
            'request': {'text': text, 'explicit': explicit},
            'resolution': {'status': status, 'method': method, 'preset_id': None, 'candidates': candidates, 'notes': notes},
            'compliance': {'status': 'unresolved', 'checks': [{
                'id': 'destination', 'status': 'unresolved',
                'detail': 'No preset matched. Interpret the destination semantically and pass --preset, or give dimensions or a ratio. '
                          'Without any format the formatos-boceto default is 1:1.' if status == 'unresolved' else
                          'Several presets fit; choose one with --preset or state the placement.'}]}}


def _zone_view(preset, library):
    applied, reference = [], []
    for zid in preset.get('safe_zones', []):
        zone = library[zid]
        entry = {k: zone[k] for k in ('id', 'context', 'basis', 'source', 'safe_rect', 'note')}
        (applied if zone['context'] == 'organic' else reference).append(entry)
    effective = None
    if applied:
        rects = [z['safe_rect'] for z in applied]
        effective = [max(r[0] for r in rects), max(r[1] for r in rects), min(r[2] for r in rects), min(r[3] for r in rects)]
    return {'applied': applied, 'effective_safe_rect': effective, 'reference_only_ads': reference,
            'official_organic_zone': any(z['basis'] == 'official' for z in applied),
            'rule': 'Ad zones are reference only and are never applied to organic posts. A trazo_recommendation is not an official rule.'}


def _contract(text, explicit, resolution, preset, catalog, capabilities):
    p, q = parse_ratio(preset['aspect_ratio'])
    checks, conflicts = [], []
    rec = preset.get('recommended_resolution')
    target = (rec['width'], rec['height']) if rec else None
    basis = rec['class'] if rec else None
    word = explicit.get('resolution_word')
    if word and not (preset['id'].startswith('youtube-video-') or preset.get('custom')):
        w, h = RESOLUTION_WORDS[word]
        explicit = dict(explicit)
        explicit.setdefault('width', w if q <= p else h)
        explicit.setdefault('height', h if q <= p else w)
    if 'width' in explicit and 'height' in explicit:
        requested = (explicit['width'], explicit['height'])
        if not preset.get('custom') and not exact_ratio(*requested, p, q):
            conflicts.append({'kind': 'explicit_dimensions_vs_destination', 'explicit': f'{requested[0]}x{requested[1]}',
                              'destination_ratio': f'{p}:{q}',
                              'precedence': 'explicit request (formatos-y-composicion); the destination ratio is not met'})
        target, basis = requested, 'user_preference'
    ratio = (p, q) if (preset.get('custom') or not target or exact_ratio(*target, p, q)) else reduce_ratio(*target)
    if target:
        bound = preset.get('max_dimensions') or {}
        for axis, value in zip(('width', 'height'), target):
            if bound.get(axis) is not None and value > bound[axis]:
                conflicts.append({'kind': 'target_exceeds_platform_maximum', 'axis': axis, 'target': value,
                                  'maximum': bound[axis], 'class': bound['class']})
    contract = {'contract_version': CONTRACT_VERSION, 'resolver_version': VERSION, 'catalog_version': catalog.get('catalog_version'),
                'request': {'text': text, 'explicit': explicit}, 'resolution': resolution}
    contract['destination'] = {'preset': preset['id'], 'name': preset['name'], 'platform': preset['platform'],
                               'placement': preset['placement'], 'content_type': preset['content_type'],
                               'context': preset.get('context', 'any'), 'verification_status': preset['verification_status'],
                               'sources': sorted({n['source'] for _, n in _datums(preset) if n.get('source') not in (None, 'trazo-internal')})}
    contract['composition'] = {
        'aspect_ratio': f'{ratio[0]}:{ratio[1]}', 'ratio_terms': list(ratio), 'orientation': orientation_of(*ratio),
        'destination_aspect_ratio': f'{p}:{q}',
        'canvas_policy': {'preserve_original': True, 'allow_canvas_padding': True, 'allow_crop': False,
                          'allow_distortion': False, 'allow_master_scaling': False},
        'safe_zones': _zone_view(preset, catalog.get('safe_zone_library', {})),
        'margins': 'agent decides; 5% outer and 3% separation remain experimental targets of formatos-y-composicion'}
    contract['generator'] = {'requested_dimensions': None, 'native_capabilities': 'unknown',
                             'note': 'Fill after confirming the generator; a prompt does not prove native support.'}
    contract['generated'] = {'dimensions': None, 'measured': False}
    contract['adapted_canvas'] = {'status': 'not_executed', 'tool': 'scripts/canvas_adapter.py'}
    contract['export'] = _export_section(preset, explicit, target, basis, capabilities, checks, ratio, catalog)
    contract['constraints'] = list(preset.get('constraints', []))
    contract['environment'] = {'exporter_capabilities_source': capabilities.get('source'),
                               'exporter_capabilities_verified_on': capabilities.get('verified_on')}
    status = preset['verification_status']
    checks.append({'id': 'catalog_verification', 'status': 'meets' if status == 'verified' else 'unverified',
                   'detail': f'preset is {status}; see the class of each field'})
    if preset.get('context') == 'ad':
        checks.append({'id': 'advertising_spec', 'status': 'partial',
                       'detail': 'this preset documents an advertising placement, not an organic post'})
    if not contract['composition']['safe_zones']['applied'] and preset['content_type'] in ('video', 'image'):
        checks.append({'id': 'organic_safe_zone', 'status': 'unverified', 'detail': 'no organic safe zone is published or recommended'})
    for conflict in conflicts:
        checks.append({'id': conflict['kind'], 'status': 'conflict', 'detail': conflict})
    resolution['conflicts'] = conflicts
    contract['compliance'] = {'status': _overall(checks), 'checks': checks}
    return contract


def _overall(checks):
    order = ('blocked', 'conflict', 'partial', 'unverified', 'meets')
    states = {c['status'] for c in checks} or {'meets'}
    return next(s for s in order if s in states)


def _default_format(content):
    return {'video': 'mp4', 'animation': 'gif', 'image': 'png', 'vector': 'svg'}.get(content)


def _export_section(preset, explicit, target, basis, capabilities, checks, ratio, catalog):
    supported = (preset.get('file_formats') or {}).get('value', [])
    fmt = explicit.get('format') or _default_format(preset['content_type'])
    section = {'format': fmt, 'target': None, 'achievable_now': None, 'fps': {}, 'duration_s': {}}
    if target:
        section['target'] = {'width': target[0], 'height': target[1], 'basis': basis}
        if fmt == 'mp4' and (target[0] % 2 or target[1] % 2):
            checks.append({'id': 'even_dimensions', 'status': 'blocked', 'detail': 'H.264 4:2:0 MP4 needs even width and height'})
    if fmt and supported and fmt not in supported and not (preset['platform'] == 'generic'):
        checks.append({'id': 'file_format', 'status': 'conflict', 'detail': f'{fmt} is not among the destination formats {supported}'})
    cap = capabilities['formats'].get(fmt) if fmt else None
    if fmt and cap is None:
        checks.append({'id': 'exporter', 'status': 'blocked', 'detail': f'the current TrazoStudio has no {fmt} exporter'})
    elif cap:
        section['exporter_status'] = cap['status']
        limit = cap.get('max_side_px')
        if target and limit:
            got = exporter_size(*target, limit)
            section['achievable_now'] = {'width': got[0], 'height': got[1], 'limit': f'max side {limit} px'}
            if got != tuple(target):
                drift = '' if exact_ratio(*got, *ratio) else ' (even rounding changes the ratio slightly)'
                checks.append({'id': 'export_resolution', 'status': 'partial',
                               'detail': f'target {target[0]}x{target[1]} exceeds the current exporter; achievable {got[0]}x{got[1]}{drift}'})
        elif target and not limit:
            checks.append({'id': 'export_resolution', 'status': 'meets', 'detail': f'{fmt} export is not bound to a pixel size'})
        production = catalog.get('production_defaults', {}).get(preset['content_type']) or {}
        section['fps']['production_now'] = cap.get('fps')
        section['duration_s']['production_options'] = cap.get('duration_options_s')
        if production:
            section['duration_s']['production_default'] = production.get('duration_s')
            section['fps']['production_default'] = production.get('fps')
        _check_fps(section, explicit, cap, preset, checks)
    dur = preset.get('duration_s')
    if dur:
        section['duration_s']['platform'] = {k: dur.get(k) for k in ('min', 'max', 'class', 'source')}
    if 'duration_s' in explicit:
        _check_duration(section, explicit['duration_s'], dur, cap, checks)
    fps = preset.get('fps')
    if fps:
        section['fps']['platform'] = {k: fps.get(k) for k in ('recommended', 'supported', 'class', 'source')}
    return section


def _check_duration(section, value, dur, cap, checks):
    section['duration_s']['requested'] = value
    if dur and dur.get('max') is not None and value > dur['max']:
        checks.append({'id': 'duration_platform', 'status': 'conflict', 'detail': f'requested {value} s exceeds the platform maximum {dur["max"]} s'})
    if dur and dur.get('min') is not None and value < dur['min']:
        checks.append({'id': 'duration_platform', 'status': 'conflict', 'detail': f'requested {value} s is below the platform minimum {dur["min"]} s'})
    options = (cap or {}).get('duration_options_s')
    if options and value not in options:
        checks.append({'id': 'duration_exporter', 'status': 'partial', 'detail': f'the current exporter offers only {options} s'})


def _check_fps(section, explicit, cap, preset, checks):
    if 'fps' not in explicit:
        return
    value = explicit['fps']
    section['fps']['requested'] = value
    node = (preset.get('fps') or {}).get('supported')
    if isinstance(node, dict) and not node.get('min', value) <= value <= node.get('max', value):
        checks.append({'id': 'fps_platform', 'status': 'conflict', 'detail': f'{value} fps is outside the platform range {node}'})
    elif isinstance(node, list) and value not in node and (preset.get('fps') or {}).get('class') in OFFICIAL[:1]:
        checks.append({'id': 'fps_platform', 'status': 'conflict', 'detail': f'{value} fps is not in {node}'})
    fixed = (cap.get('fps') or {}).get('fixed') or (cap.get('fps') or {}).get('capture_request')
    if fixed and value != fixed:
        checks.append({'id': 'fps_exporter', 'status': 'partial', 'detail': f'the current exporter works at {fixed} fps'})
    elif fixed and not (cap.get('fps') or {}).get('fixed'):
        checks.append({'id': 'fps_exporter', 'status': 'partial', 'detail': 'the exporter requests the rate but does not guarantee it'})


# ----------------------------------------------------------------- adaptation

def attach_adaptation(contract, image, destination, max_pixels):
    """Run the unchanged canvas adapter and record its evidence in the contract."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from canvas_adapter import adapt
    p, q = contract['composition']['ratio_terms']
    report = adapt(image, destination, p, q, max_pixels)
    contract['generated'] = {'dimensions': report['original_size'], 'measured': True}
    contract['adapted_canvas'] = {'status': 'executed', 'tool': 'scripts/canvas_adapter.py', **report}
    ok = all(report[k] for k in ('exact_ratio_verified', 'pixels_verified', 'padding_verified', 'source_hash_unchanged'))
    contract['compliance']['checks'].append({'id': 'canvas_adaptation', 'status': 'meets' if ok else 'blocked',
                                             'detail': 'exact ratio, pixel, padding and source-hash checks of the adapter'})
    contract['compliance']['status'] = _overall(contract['compliance']['checks'])
    return contract


# ----------------------------------------------------------------- envelope

def envelope_check(safe_rect, bbox, canvas):
    """Compare a measured ink envelope (pixels, x0 y0 x1 y1 on the canvas) with a normalised safe rectangle."""
    width, height = canvas
    x0, y0, x1, y1 = bbox
    if not (0 <= x0 < x1 <= width and 0 <= y0 < y1 <= height):
        raise ValueError('The envelope must lie inside the canvas')
    norm = [x0 / width, y0 / height, x1 / width, y1 / height]
    over = {'left': max(0.0, safe_rect[0] - norm[0]), 'top': max(0.0, safe_rect[1] - norm[1]),
            'right': max(0.0, norm[2] - safe_rect[2]), 'bottom': max(0.0, norm[3] - safe_rect[3])}
    return {'envelope_normalized': [round(v, 4) for v in norm], 'inside': all(v <= 1e-9 for v in over.values()),
            'overflow_fraction': {k: round(v, 4) for k, v in over.items()},
            'overflow_px': {'left': round(over['left'] * width), 'right': round(over['right'] * width),
                            'top': round(over['top'] * height), 'bottom': round(over['bottom'] * height)}}


def attach_envelope(contract, bbox, canvas):
    """Record whether the measured ink envelope fits the effective organic safe rectangle."""
    zones = contract['composition']['safe_zones']
    rect = zones['effective_safe_rect']
    if rect is None:
        result = {'status': 'unverified', 'detail': 'no organic safe zone applies'}
        contract['composition']['envelope_check'] = result
        contract['compliance']['checks'].append({'id': 'envelope_in_safe_zone', 'status': 'unverified', 'detail': result['detail']})
    else:
        result = envelope_check(rect, bbox, canvas)
        result['safe_rect_basis'] = [z['basis'] for z in zones['applied']]
        contract['composition']['envelope_check'] = result
        contract['compliance']['checks'].append({
            'id': 'envelope_in_safe_zone', 'status': 'meets' if result['inside'] else 'partial',
            'detail': 'ink envelope inside the safe rectangle' if result['inside'] else
            f"ink envelope exceeds the safe rectangle by {result['overflow_px']} px; reduce or move the subject, or declare an intentional cut"})
    contract['compliance']['status'] = _overall(contract['compliance']['checks'])
    return contract


# ------------------------------------------------------------------------ CLI

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    for name in ('resolve', 'validate', 'list'):
        s = sub.add_parser(name)
        s.add_argument('--catalog'); s.add_argument('--sources'); s.add_argument('--capabilities')
    r = sub.choices['resolve']
    r.add_argument('text', nargs='?', default='')
    r.add_argument('--preset'); r.add_argument('--width', type=int); r.add_argument('--height', type=int)
    r.add_argument('--ratio'); r.add_argument('--format'); r.add_argument('--duration', type=int)
    r.add_argument('--fps', type=int); r.add_argument('--delegated', action='store_true')
    r.add_argument('--geometry', choices=sorted(DELEGATED_RATIO))
    r.add_argument('--image'); r.add_argument('--adapted-out'); r.add_argument('--max-pixels', type=int)
    r.add_argument('--ink-bbox', help='x0,y0,x1,y1 of the measured ink on the final canvas, in pixels')
    r.add_argument('--canvas', help='W,H of the final canvas the bbox refers to')
    args = parser.parse_args(argv)
    catalog, sources, capabilities = load_assets(args.catalog, args.sources, args.capabilities)
    if args.command == 'validate':
        errors = validate_catalog(catalog, sources, capabilities)
        print(json.dumps({'ok': not errors, 'errors': errors, 'presets': len(catalog['presets']),
                          'sources': len(sources['sources']), 'safe_zones': len(catalog['safe_zone_library'])}, indent=2))
        return 1 if errors else 0
    if args.command == 'list':
        for p in catalog['presets']:
            print(f"{p['id']:34} {p['aspect_ratio']:7} {p['verification_status']:18} {p['name']}")
        return 0
    contract = resolve(args.text, catalog, sources, capabilities, args.preset, args.width, args.height, args.ratio,
                       args.format, args.duration, args.fps, args.delegated, args.geometry)
    if args.image:
        if not (args.adapted_out and args.max_pixels):
            parser.error('--image needs --adapted-out and --max-pixels')
        if contract['resolution'].get('preset_id') is None:
            parser.error('cannot adapt without a resolved format')
        attach_adaptation(contract, args.image, args.adapted_out, args.max_pixels)
    if args.ink_bbox:
        if not args.canvas:
            parser.error('--ink-bbox needs --canvas')
        if contract['resolution'].get('preset_id') is None:
            parser.error('cannot check an envelope without a resolved format')
        attach_envelope(contract, [int(v) for v in args.ink_bbox.split(',')], [int(v) for v in args.canvas.split(',')])
    print(json.dumps(contract, indent=2, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
