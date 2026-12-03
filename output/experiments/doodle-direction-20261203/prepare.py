from pathlib import Path
import json
import hashlib

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
SKILLS = ROOT / '.agents/skills'
sources = [SKILLS / 'estilos-ilustracion/catalogo.json'] + [SKILLS / 'trazostudio-magenta/references' / name for name in ('common-prompt.md', 'basic-variant.md', 'advanced-variant.md')]
snapshot = OUT / 'source-snapshot'
snapshot.mkdir(exist_ok=True)
hashes = {}
for source in sources:
    data = source.read_bytes()
    (snapshot / source.name).write_bytes(data)
    hashes[str(source.relative_to(ROOT))] = hashlib.sha256(data).hexdigest()
catalog = json.loads(sources[0].read_text(encoding='utf-8'))
style = next(s for s in catalog['styles'] if s['id'] == 'doodle')
common = sources[1].read_text(encoding='utf-8')
candidate = (OUT / 'candidate.md').read_text(encoding='utf-8')
cases = []
for subject_id, subject in [('boy', 'one boy with short hair, a plain T-shirt, trousers and sneakers'), ('hippo', 'one hippopotamus')]:
    for variant in ['basic', 'advanced']:
        base = common
        for field, value in {'SUBJECT': subject, 'FRAMING': 'full body, all extremities visible', 'POSE': 'choose a pose appropriate to the illustration style', 'EXPRESSION': 'choose an expression appropriate to the illustration style', 'ASPECT_RATIO': '1:1'}.items():
            base = base.replace('[' + field + ']', value)
        base += '\n' + (snapshot / (variant + '-variant.md')).read_text(encoding='utf-8')
        base += '\nILLUSTRATION STYLE: DOODLE\n' + style['guidance'] + '\n' + style[variant] + '\n'
        for profile in ['current', 'candidate']:
            case_id = f'{subject_id}-{variant}-{profile}'
            prompt = base + ('\n' + candidate if profile == 'candidate' else '')
            (OUT / (case_id + '.prompt.txt')).write_text(prompt, encoding='utf-8')
            cases.append({'id': case_id, 'subject': subject_id, 'variant': variant, 'profile': profile, 'prompt': prompt, 'prompt_sha256': hashlib.sha256(prompt.encode()).hexdigest()})
assert len(cases) == 8
for i in range(0, 8, 2):
    assert cases[i+1]['prompt'] == cases[i]['prompt'] + '\n' + candidate
(OUT / 'cases.json').write_text(json.dumps(cases, ensure_ascii=False, indent=2), encoding='utf-8')
(OUT / 'source-hashes.json').write_text(json.dumps(hashes, indent=2), encoding='utf-8')
print(json.dumps({'cases': len(cases), 'only_candidate_addition_verified': True, 'output': str(OUT)}))
