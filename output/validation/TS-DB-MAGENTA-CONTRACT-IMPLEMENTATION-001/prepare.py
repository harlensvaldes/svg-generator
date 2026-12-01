"""One-time assembly from accepted local design. No production mutation."""
from pathlib import Path
import json,hashlib,re,subprocess
O=Path(__file__).resolve().parent
R=O.parents[2]
C=O/'trazostudio-magenta-c1-experimental'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def inventory():
 files={}
 for name in ['svg_generator','studio','tests','.agents','.codex','output/baselines','output/imagegen','output/validation']:
  for p in (R/name).rglob('*'):
   if p.is_file() and O not in p.parents and '__pycache__' not in p.parts:files[p.relative_to(R).as_posix()]=sha(p)
 return files
if __name__=='__main__':
 assert not C.exists(),'Refusing to overwrite an existing candidate'
 dump(O/'protected-before.json',inventory())
 (O/'head-before.txt').write_text(subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True))
 for d in ['references','assets/positive','assets/diagnostic-human-only','assets/legacy-c0','scripts']: (C/d).mkdir(parents=True,exist_ok=True)
 design=R/'output/validation/TS-DB-MAGENTA-CONTRACT-REVISION-001/MAGENTA-CONTRACT-REVISION-DESIGN-001.md'
 blocks=re.findall('`'*3+'text\n(.*?)\n'+'`'*3,design.read_text(encoding='utf-8'),re.S)
 assert len(blocks)==3
 names=['common-prompt.md','basic-variant.md','advanced-variant.md']
 for name,b in zip(names,blocks):(C/'references'/name).write_text(b+'\n',encoding='utf-8')
 dump(O/'prompt-design-equality.json',{'design_sha256':sha(design),'modules':{name:{'sha256':sha(C/'references'/name),'exact_design_text':True} for name in names}})
 legacy=R/'output/validation/TS-DB-MAGENTA-REFERENCES-IMPLEMENTATION-001/positive'
 for ext in ['svg','png']:(C/'assets/legacy-c0'/('positive-advanced.'+ext)).write_bytes((legacy/('positive-advanced.'+ext)).read_bytes())
 dump(C/'references/provenance.json',{'design':'MAGENTA-CONTRACT-REVISION-DESIGN-001','design_sha256':sha(design),'legacy_advanced':{ext:sha(legacy/('positive-advanced.'+ext)) for ext in ['svg','png']},'legacy_reservation':'Previous teeth have base 40 and height 32; the general white-core objective was not met. Local visible white centers were verified in the prior library. No claim that this reservation is resolved.','production_c0':{p.name:sha(p) for p in [R/'.agents/skills/trazostudio-magenta/SKILL.md',*(R/'.agents/skills/trazostudio-magenta/references').glob('*.md')]}})
 # Copy only reusable deterministic vector and sampling helpers into the package.
 old=(R/'output/validation/TS-DB-MAGENTA-REFERENCES-IMPLEMENTATION-001/build.py').read_text(encoding='utf-8')
 helpers='"""Locally bundled deterministic vector helpers, derived from experimental-1. Standard library only."""\nimport copy,xml.etree.ElementTree as ET\nNS="http://www.w3.org/2000/svg"\nET.register_namespace("",NS)\nINK="#FF00FF"\n'
 helpers+=old[old.index('def node('):old.index('def hollow(')]
 helpers+=old[old.index('GLYPHS='):old.index('def diagnostic(')]
 helpers+=old[old.index('def compose('):old.index('def browser_path(')]
 (C/'scripts/vector.py').write_text(helpers,encoding='utf-8')
 old=(R/'output/validation/TS-DB-MAGENTA-REFERENCES-IMPLEMENTATION-001/verify.py').read_text(encoding='utf-8')
 helpers='"""Bundled geometry sampling helpers; optional NumPy/SciPy verification only."""\nimport re,math\nimport numpy as np\nNS="{http://www.w3.org/2000/svg}"\n'
 helpers+=old[old.index('def path_points('):old.index('def positive_geometry(')]
 (C/'scripts/sample_geometry.py').write_text(helpers,encoding='utf-8')
 print('Prepared candidate; design modules copied exactly; protected',len(inventory()))
