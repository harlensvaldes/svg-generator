from pathlib import Path
import json
C=Path(__file__).resolve().parent/'trazostudio-magenta-c1-experimental'
assert (C/'SKILL.md').is_file(), 'Candidate entrypoint missing'
assert (C/'assets/positive/positive-basic-experimental-v2.png').is_file(), 'Basic reference missing'
index=json.loads((C/'generator-index.json').read_text())
assert {e['variant'] for e in index['references']}=={'basic','advanced'}
assert all('diagnostic' not in e['path'] for e in index['references'])
print('PREFLIGHT PASS')
