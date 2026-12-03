from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
STAMP = datetime.now(timezone.utc).isoformat()

def write(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as stream:
        if isinstance(value, str):
            stream.write(value)
        else:
            json.dump(value, stream, ensure_ascii=False, indent=2)
            stream.write('\n')

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

result = subprocess.run(
    [sys.executable, '-B', 'scripts/candidate_integration.py', 'resolve',
     '--illustration', 'doodle', '--variant', 'basic', '--humor-requested'],
    cwd=ROOT, capture_output=True, check=True, encoding='utf-8')
resolved = json.loads(result.stdout)
write('resolution.json', resolved)

brief = {
    'id': OUT.name,
    'recorded_at_utc': STAMP,
    'native_identity': {'version': '1.1.0-rc.1', 'reception_id': 'DB-EVOLVED-RC1'},
    'user_requirements': [
        {'id': 'user', 'text': 'Dibuja un cerdito Doodle humorístico en variante básica',
         'source_locator': 'Owner request relayed by /root', 'condition': True}],
    'authorization_scope': {
        'execution_authorized': True,
        'source': 'Parent instruction lifting the initial documentary pause, relaying Owner authorization',
        'operation': 'one original sketch',
        'ordinary_corrections': 'only if an observed blocking defect requires them; at most two additional attempts',
        'campaign': False,
        'restrictions': 'Preserve every original; no palette normalization, silent retouching, package edits or animation'},
    'artistic_decisions': {
        'personality': 'A pompous little piglet, immensely proud of his imagined balletic elegance.',
        'intention': 'Perform a ceremonious dancer bow while stubbornly retaining his dignity.',
        'comic_premise': 'His round belly prevents a graceful deep bow, so he offers an awkward shallow sideways bow with absurd seriousness.',
        'acting': 'Oppose a lofty chin and ceremonious chest gesture to a belly-led sideways lean and uneven bent knees.',
        'pose': 'Near-frontal three-quarter body, torso leaning shallowly to the viewer right; one foreleg bent over the upper chest, the other swept behind with its hoof still visible outside the silhouette; two short hind legs planted apart, one knee bending more deeply.',
        'expression': 'Comically self-important: raised chin, a single arched eyebrow and a small tight crooked closed-mouth pout.',
        'style': 'Doodle V2.1',
        'variant': 'basic',
        'composition': 'One centered full-body piglet, square 1:1, all ears, hooves and curled tail protected with generous white margins; 5% is an experimental margin objective, not an acceptance threshold.',
        'feature_representation': {
            'recognition': 'Rotund pear-shaped body, large oval pig snout with two hollow nostrils, two floppy triangular ears, four short limbs ending in simple cloven hooves, a small curled tail.',
            'eyes': 'Two open outlined eyes, each containing separate white sclera, iris ring and hollow pupil; generous white gaps; both pupils look slightly upward toward the viewer.',
            'mouth': 'Single intentional open contour indicating a closed mouth; no open cavity, tongue or visible teeth.',
            'surfaces': 'Every enclosed interior white; nostrils and eye regions independently bounded; no solid marks.',
            'palette': 'Only magenta #FF00FF structural strokes, white #FFFFFF interiors and background.',
        },
        'detail': 'Essential contours and the acting only; one uniform readable stroke width; no outfit, props or external comedy symbols.',
        'decision_origin': 'Autonomous artistic choices before generation under the current Doodle brief',
    },
    'protected_extremities': ['ears', 'all four hooves', 'curled tail', 'snout'],
    'framing': 'full body; no intentional crop',
    'generation_state': 'not called',
}
write('brief.json', brief)

clauses = [
    {'id': 'c-subject', 'text': 'Create one original clean outline-only basic Doodle illustration of a little piglet for later TrazoStudio stroke extraction. Give him spontaneous expressive simplicity, a compact readable silhouette and selectively exaggerated round belly and large oval snout. Retain two floppy triangular ears, exactly four short limbs with simple cloven hooves, and a small curled tail.',
     'source_ids': ['user', 'subject-count', 'pig-features', 'style', 'purpose']},
    {'id': 'c-acting', 'text': 'He is a pompous aspiring ballet dancer attempting an absurdly ceremonious bow: his round belly prevents a deep bow, so his torso leans shallowly sideways to the viewer right. In a near-frontal three-quarter view, bend one foreleg across his upper chest and sweep the other behind his body, keeping its hoof visible beyond the silhouette. Plant his two short hind legs apart, one knee bent more deeply. Lift his chin with stubborn dignity; add one arched eyebrow and a small tight crooked closed-mouth pout. Make the awkward solemnity readable through the piglet himself.',
     'source_ids': ['artistic-decisions', 'humor', 'pose', 'expression', 'limb-quantity', 'mouth']},
    {'id': 'c-eyes', 'text': 'Draw two open outlined eyes looking slightly upward toward the viewer. In each eye, draw a closed outer eye contour enclosing a white sclera, a separate closed iris ring, and inside it a hollow pupil contour with a clearly white center. Keep generous visible white gaps between these nested contours; enlarge these features enough to remain readable. Outline the two snout nostrils as separate closed ovals with white centers.',
     'source_ids': ['eyes', 'eye-quantity', 'sclera', 'iris', 'pupil', 'gaze', 'eye-separation', 'nostrils']},
    {'id': 'c-variant', 'text': 'Use only essential contours and internal details, with one uniform clearly readable stroke width throughout. Keep recognizable anatomy, coherent joints and legible overlaps. Use smooth continuous opaque lines; close the boundaries of enclosed regions, while the eyebrow, closed-mouth line, hoof clefts and tail curl may remain intentional open strokes. Avoid accidental gaps, duplicate contours, scribbles, tiny illegible regions and merged ink patches.',
     'source_ids': ['variant', 'uniform-width', 'essential-detail', 'anatomy', 'line-integrity', 'closures', 'open-lines', 'separation']},
    {'id': 'c-frame', 'text': 'Square 1:1 composition, centered full body, generous white margins on every side, with at least roughly 5 percent of the canvas as a compositional margin objective. Keep the whole piglet, both ears, all four hooves, snout and curled tail inside the image without cropping.',
     'source_ids': ['format', 'framing', 'extremities', 'margins']},
    {'id': 'c-ink', 'text': 'Every external and internal drawing stroke must be pure solid magenta #FF00FF (RGB 255,0,255). Use pure white #FFFFFF (RGB 255,255,255) for the background and every enclosed interior, including eye regions, snout, nostrils and hooves. Reserve magenta exclusively for lines: no filled surfaces or solid dots, disks or dark cavities. No black, gray or other drawing ink; no shading, cast shadows, hatching, gradients, texture or translucent marks.',
     'source_ids': ['ink', 'surfaces', 'magenta-only', 'white-interiors', 'no-fills', 'opacity', 'no-shading']},
    {'id': 'c-background', 'text': 'Leave the white background empty. No clothing, props, extra characters, scenery, ground line, decorative symbols, motion marks, text, labels or watermarks. Return only the illustration.',
     'source_ids': ['background', 'restrictions', 'no-props', 'no-symbols', 'no-text', 'output']},
]

obligations = []
def obligation(id_, text, source, clauses_, disposition='represented', condition=True, reason='Visible consequence preserved in the listed clauses'):
    obligations.append({'id': id_, 'text': text, 'source_locator': source,
        'condition': condition, 'clause_ids': clauses_, 'disposition': disposition, 'reason': reason})

for id_, text, source, cid in [
    ('user', brief['user_requirements'][0]['text'], 'brief.json#/user_requirements/0', ['c-subject','c-acting','c-variant']),
    ('subject-count', 'One original piglet', 'brief.json#/artistic_decisions/composition', ['c-subject']),
    ('pig-features', brief['artistic_decisions']['feature_representation']['recognition'], 'brief.json#/artistic_decisions/feature_representation/recognition', ['c-subject']),
    ('style', 'Doodle V2.1 expressive simplicity, personality before geometry and selective exaggeration', 'docs/doodle-v2.1.md#artistic-identity', ['c-subject','c-acting']),
    ('purpose', 'Uncolored technical line illustration for later stroke extraction, without certifying that operation', '.agents/skills/trazostudio-magenta/references/common-prompt.md#purpose', ['c-subject']),
    ('artistic-decisions', brief['artistic_decisions'], 'brief.json#/artistic_decisions', ['c-subject','c-acting','c-eyes','c-variant','c-frame','c-ink','c-background']),
    ('humor', brief['artistic_decisions']['comic_premise'], 'brief.json#/artistic_decisions/comic_premise', ['c-acting']),
    ('pose', brief['artistic_decisions']['pose'], 'brief.json#/artistic_decisions/pose', ['c-acting']),
    ('expression', brief['artistic_decisions']['expression'], 'brief.json#/artistic_decisions/expression', ['c-acting']),
    ('limb-quantity', 'Exactly two forelegs and two hind legs, all four hooves readable', 'brief.json#/artistic_decisions/pose', ['c-subject','c-acting','c-frame']),
    ('mouth', 'Closed mouth; no cavity, tongue or visible teeth required', 'brief.json#/artistic_decisions/feature_representation/mouth', ['c-acting']),
    ('eyes', 'Anatomically represented eyes with white separate sclera, iris and pupil regions', 'docs/modes.md#boceto-regions', ['c-eyes']),
    ('eye-quantity', 'Two eyes represented', 'brief.json#/artistic_decisions/feature_representation/eyes', ['c-eyes']),
    ('sclera', 'White sclera bounded by an external eye contour', 'docs/modes.md#boceto-regions', ['c-eyes']),
    ('iris', 'Distinct white iris region outlined separately from pupil', 'docs/modes.md#boceto-regions', ['c-eyes']),
    ('pupil', 'Pupil outlined with clearly visible white interior; never solid', 'docs/modes.md#boceto-regions', ['c-eyes','c-ink']),
    ('gaze', 'Both eyes directed slightly upward toward the viewer', 'brief.json#/artistic_decisions/feature_representation/eyes', ['c-eyes']),
    ('eye-separation', 'White separation between eye, iris and pupil contours; enlarge instead of filling essential features', '.agents/skills/trazostudio-magenta/references/common-prompt.md#hollow-shapes', ['c-eyes']),
    ('nostrils', 'Two closed hollow nostrils with white centers', '.agents/skills/trazostudio-magenta/references/common-prompt.md#hollow-shapes', ['c-eyes','c-ink']),
    ('variant', 'Basic variant only', 'Owner request; resolution.json#/resolution/styles/variant', ['c-subject','c-variant']),
    ('uniform-width', 'One uniform readable width for outer and inner structural strokes', '.agents/skills/trazostudio-magenta/references/basic-variant.md', ['c-variant']),
    ('essential-detail', 'Simple recognizable shapes, essential details; no tiny or dense complex anatomy', '.agents/skills/trazostudio-magenta/references/basic-variant.md', ['c-subject','c-variant']),
    ('anatomy', 'Recognizable anatomy, coherent joints and readable overlaps', 'docs/doodle-v2.1.md#character-acting; docs/modes.md', ['c-subject','c-variant']),
    ('line-integrity', 'Smooth continuous opaque lines without accidental gaps, duplicates, scribbles or merged masses', 'docs/modes.md; common-prompt.md#line-quality', ['c-variant']),
    ('closures', 'Close the boundaries of enclosed regions', '.agents/skills/trazostudio-magenta/references/common-prompt.md#hollow-shapes', ['c-eyes','c-variant']),
    ('open-lines', 'Intentional eyebrow, mouth, cleft and tail strokes may stay open', 'brief.json#/artistic_decisions; graphic-planning.md#stroke', ['c-variant']),
    ('separation', 'Legible white space and separated contours', 'docs/modes.md', ['c-eyes','c-variant']),
    ('format', '1:1 default; no mandatory pixel dimensions', 'resolution.json#/format_resolution/composition', ['c-frame']),
    ('framing', 'Centered complete subject, no intentional crop', 'brief.json#/framing; formats-y-composicion.md#encuadre', ['c-frame']),
    ('extremities', 'Protect ears, four hooves, snout and curled tail', 'brief.json#/protected_extremities', ['c-frame']),
    ('margins', 'Generous white margins, 5 percent outer objective experimental rather than approval threshold', '.agents/skills/formatos-boceto/references/formatos-y-composicion.md#margenes-experimentales', ['c-frame']),
    ('ink', 'Request pure magenta #FF00FF structural line ink', 'docs/modes.md#boceto-regions', ['c-ink']),
    ('magenta-only', 'All outer and internal contours use only magenta, not black or gray', '.agents/skills/trazostudio-magenta/references/common-prompt.md#ink-and-background', ['c-ink']),
    ('surfaces', 'All enclosed surfaces stay white', 'docs/modes.md#boceto-regions', ['c-ink']),
    ('white-interiors', 'Request pure white #FFFFFF interiors and background', 'docs/modes.md#boceto-regions', ['c-ink']),
    ('no-fills', 'No filled surfaces, solid dots, disks or dark cavities', 'docs/modes.md#boceto-regions', ['c-ink']),
    ('opacity', 'Structural lines opaque, no translucent marks', '.agents/skills/trazostudio-magenta/references/common-prompt.md#line-quality', ['c-variant','c-ink']),
    ('no-shading', 'No shading, cast shadows, hatching, gradients or textures', 'docs/modes.md#boceto-regions', ['c-ink']),
    ('background', 'Empty white background', 'docs/modes.md', ['c-ink','c-background']),
    ('restrictions', 'No unsolicited accessories, decoration, text or scenery', 'docs/modes.md', ['c-background']),
    ('no-props', 'No clothing, props, extra characters or ground line', 'brief.json#/artistic_decisions/detail; docs/modes.md', ['c-background']),
    ('no-symbols', 'Humor expressed by acting; no decorative or motion marks', 'docs/doodle-v2.1.md#humorous-direction', ['c-acting','c-background']),
    ('no-text', 'No text, labels or watermarks', '.agents/skills/trazostudio-magenta/references/common-prompt.md#composition', ['c-background']),
    ('output', 'Only illustration in the raster', '.agents/skills/trazostudio-magenta/references/common-prompt.md#final-visual-check', ['c-background']),
]:
    obligation(id_, text, source, cid)

for id_, text, source, reason in [
    ('color-branch', 'Color fill and dark pupil contracts', 'docs/modes.md#color-plano-and-cel-shading', 'Monochrome sin-color selected; color modes inactive'),
    ('mark-branch', 'Experimental compact magenta marks', 'docs/modes.md#boceto-mark-v21', 'No current MARK authorization; Doodle does not enable marks'),
    ('advanced-branch', 'Advanced line hierarchy and extra details', '.agents/skills/trazostudio-magenta/references/advanced-variant.md', 'Basic variant explicitly requested'),
    ('open-mouth-branch', 'Outline tongue and individual visible teeth', '.agents/skills/trazostudio-magenta/references/common-prompt.md#hollow-shapes', 'Closed mouth selected; no tongue or teeth anatomically visible'),
]:
    obligation(id_, text, source, [], 'inapplicable', False, reason)

for id_, text in [
    ('execution', 'Only use the native image tool with prompt and transparent_background=false; preserve exact payload'),
    ('preservation', 'Preserve generated original byte for byte; no palette normalization, retouching or overwrite'),
    ('validation', 'Inspect global and critical regions, measure dimensions, RGB and margins, distinguish graphic and functional verdicts'),
    ('functional-limit', 'Without real engine mask and rendered SVG keep extraction and full S unverified; do not certify color or animation'),
    ('package-boundary', 'No edits to package, engine, organizer, stable configuration or parent checkout'),
]:
    obligation(id_, text, 'native CORE and current task authorization', [], 'agent_only', True, 'Execution and audit duty retained outside the visual prompt')

prompt = '\n\n'.join(clause['text'] for clause in clauses)
payload = {'prompt': prompt, 'transparent_background': False}
record = {
    'id': OUT.name,
    'status': 'DOCUMENTARY_READY',
    'recorded_at_utc': STAMP,
    'execution_authorized': True,
    'authorization_scope': brief['authorization_scope'],
    'source': {'path': 'brief.json', 'sha256': sha(OUT / 'brief.json')},
    'user_requirements': brief['user_requirements'],
    'artistic_decisions': brief['artistic_decisions'],
    'source_artistic_decisions': brief['artistic_decisions'],
    'resolution': resolved['resolution'],
    'format_resolution': resolved['format_resolution'],
    'technical_invariants': [x for x in obligations if x['id'] in ['ink','surfaces','eyes','line-integrity','closures','uniform-width','background']],
    'conditions': {'boceto-regions': True, 'mark': False, 'color': False, 'advanced': False},
    'generator_capabilities': {'tool': 'image_gen.imagegen', 'observed_parameters': ['prompt','transparent_background','referenced_image_paths','num_last_images_to_include'], 'native_dimensions': 'unknown', 'model': 'not exposed'},
    'clauses': clauses,
    'obligations': obligations,
    'prompt': prompt,
    'payload': payload,
    'omitted_restrictions': [x for x in obligations if x['disposition'] in ['inapplicable','agent_only']],
    'unverified_capabilities': ['underlying model', 'native pixel dimensions', 'exact generated RGB', 'generative equivalence', 'TrazoStudio mask and SVG extraction', 'editable coloring', 'animation'],
    'conflicts': [],
    'semantic_review': {'status': 'reviewed', 'notes': 'One piglet, exactly four limbs, two eyes, two nostrils. Near-frontal three-quarter bow, viewer-right lean and upward gaze preserved. Hollow sclera/iris/pupil regions and nostrils explicitly retained, closed mouth has no cavity requirement. Basic uniform line width and no solid marks selected. Full body and all extremities protected. Only active monochrome branch appears. 5% margin remains an objective; exact native dimensions not claimed. Source decisions were fixed before generation.'},
}
write('composition-record.json', record)
write('prompt.txt', prompt)
write('payload.json', payload)

source_paths = [
    'CORE.md', 'dependencies.lock.json', 'docs/modes.md', 'docs/record.md', 'docs/doodle-v2.1.md',
    '.agents/skills/estilos-ilustracion/SKILL.md', '.agents/skills/estilos-ilustracion/catalogo.json',
    '.agents/skills/estilos-coloreado/SKILL.md', '.agents/skills/estilos-coloreado/catalogo.json',
    '.agents/skills/formatos-boceto/SKILL.md', '.agents/skills/formatos-boceto/references/formatos-y-composicion.md',
    '.agents/skills/trazostudio-magenta/SKILL.md', '.agents/skills/trazostudio-magenta/references/common-prompt.md',
    '.agents/skills/trazostudio-magenta/references/basic-variant.md', '.agents/skills/trazostudio-magenta/references/graphic-planning.md',
    '.agents/skills/trazostudio-magenta/references/validation.md',
    '.agents/skills/composicion-prompt-imagen/SKILL.md', '.agents/skills/composicion-prompt-imagen/references/contract.md',
    '.agents/skills/composicion-prompt-imagen/references/image-gen.md',
    '.agents/skills/validacion-boceto/SKILL.md', '.agents/skills/validacion-boceto/references/quality-contract.md',
    '.agents/skills/validacion-boceto/references/adaptive-visual-inspection.md',
    '.agents/skills/validacion-boceto/references/technical-validation.md',
    '.agents/skills/validacion-boceto/references/defect-classification.md',
]
write('source-manifest.json', {'recorded_at_utc': STAMP, 'sources': [{'path': p, 'sha256': sha(ROOT / p)} for p in source_paths], 'files_before_call': [{'path': p.name, 'sha256': sha(p)} for p in sorted(OUT.iterdir()) if p.is_file()]})
print(json.dumps({'output': str(OUT), 'prompt_characters': len(prompt), 'obligations': len(obligations), 'payload_sha256': sha(OUT / 'payload.json')}, ensure_ascii=False))
