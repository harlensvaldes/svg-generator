from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import os
import subprocess
import sys

os.environ['PYTHONUTF8'] = '1'

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
STAMP = datetime.now(timezone.utc).isoformat()
REQUEST = 'Dibuja un hipopótamo Doodle humorístico y excéntrico en variante básica. Autorizo para este encargo el contrato experimental MARK V2.1, limitado a ojos puntuales o pupilas compactas y fosas nasales. Decide autónomamente su personalidad, intención cómica, pose y expresión.'
AUTH = 'Owner para este hipopótamo Doodle: Autorizo para este encargo el contrato experimental MARK V2.1, limitado a ojos puntuales o pupilas compactas y fosas nasales. El agente selecciona ojos puntuales y narinas; ninguna otra marca sólida.'
MARKS = ['two simplified dot eyes', 'two compact nostrils']

def write(name, value):
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2) + '\n'
    target = OUT/name
    if target.exists():
        if target.read_text(encoding='utf-8') != text:
            raise RuntimeError('Refusing to overwrite different evidence: ' + name)
        return
    with target.open('x', encoding='utf-8', newline='\n') as f:
        f.write(text)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

dep = subprocess.run([sys.executable,'-B','scripts/candidate_integration.py','dependencies'],cwd=ROOT,capture_output=True,encoding='utf-8',check=True)
write('dependencies.json', json.loads(dep.stdout))
args = [sys.executable,'-B','scripts/candidate_integration.py','resolve','--illustration','doodle','--variant','basic','--humor-requested','--eye-representation','dot-eyes','--mark',MARKS[0],'--mark',MARKS[1],'--mark-authorization',AUTH]
run = subprocess.run(args,cwd=ROOT,capture_output=True,encoding='utf-8',check=True)
resolved = json.loads(run.stdout)
r = resolved['resolution']
assert r['technical_contract']=='boceto-mark-v21' and r['marks_enabled'] and r['eye_representation']=='dot-eyes' and r['marks']==MARKS and r['mark_authorization']==AUTH
write('resolution.json',resolved)

art = {
 'personality':'An eccentric self-appointed master spy, absolutely convinced his enormous bulk can become invisible if he is sufficiently discreet.',
 'intention':'Sneak past unnoticed while solemnly asking the viewer to keep his secret.',
 'comic_premise':'A huge barrel-bodied hippo performs absurdly delicate exaggerated tiptoeing, making an enormous production of being inconspicuous.',
 'acting':'A low forward hunch, head thrust forward, bent knees and lifted rear foot oppose his heavy barrel belly; one stubby foretoe requests silence while the other forepaw extends backward for balance.',
 'pose':'Full-body three-quarter view facing viewer left, torso crouched and pitched forward. Exactly two forelimbs and two hind limbs: near forepaw raised beside lips with one short blunt digit held upright, far forepaw stretched backward with visible tip, near hind foot supporting on toe tips, far hind foot lifted behind with knee bent.',
 'expression':'Comically intense conspiratorial concentration; one arched eyebrow and the other flatter, two tiny dot eyes on the upper face, small tight closed lips.',
 'style':'Doodle V2.1 expressive simplicity and selective exaggeration',
 'variant':'basic',
 'composition':'One complete centered hippo on an empty square 1:1 canvas, generous white margins; protect ears, muzzle, raised digit, all feet and short tail. 5% outer margins are experimental targets.',
 'feature_representation':{
  'hippo':'Huge barrel body, thick short neck, broad elongated blunt rounded-rectangular muzzle continuous with cheeks, two small round ears high on the head, thick short limbs, broad feet and a short tapered tail.',
  'eyes':'Exactly two simplified solid magenta dot eyes; no anatomical outer-eye, sclera, iris or pupil rings represented. Dot positions and eyebrow acting support a watchful expression.',
  'nostrils':'Exactly two small solid magenta oval nostril marks on the upper muzzle, clearly separated from eye dots and all contours.',
  'mouth':'Closed intentional line, no open cavity, tongue or visible teeth.',
  'feet':'Outlined feet and blunt digits with white interiors; no solid toe or nail marks.',
  'palette':'Magenta #FF00FF structural strokes and the four enumerated compact marks; every other interior and background white #FFFFFF.'
 },
 'mark_scope':'Only two dot eyes and two nostrils. No freckles, belly dots, solid mouth, solid nails, tail tuft, patches or other marks authorized.',
 'decision_origin':'Autonomous pre-generation decisions under this current Owner request; no previous campaign permissions reused'
}
brief = {'id':OUT.name,'recorded_at_utc':STAMP,'native_identity':'dibujante-bocetos 1.1.0-rc.1 / DB-EVOLVED-RC1','user_requirements':[{'id':'user','text':REQUEST,'source_locator':'current Owner request relayed by /root','condition':True}], 'artistic_decisions':art,'authorization_scope':{'execution_authorized':True,'operation':'one original illustration','MARK_authorization_exact':REQUEST,'chosen_features':MARKS,'other_MARK_features_authorized':False,'budget':'one initial generation; only observed blocking defects may trigger at most two ordinary corrections','campaign':False,'preservation':'Keep all original bytes, prompts and payloads; no palette normalization or silent raster retouching; no package, engine, organizer or parent edits'},'framing':'full subject, no intentional crop'}
write('brief.json',brief)

clauses = [
 {'id':'subject','text':'Create one original clean outline-only basic Doodle illustration of an eccentric hippopotamus. Use spontaneous expressive simplicity, selective exaggeration and a compact readable silhouette: enormous barrel belly, thick short neck, broad elongated blunt rounded-rectangular muzzle continuous with the cheeks, two small round ears high on the head, thick short limbs with broad feet, and a short tapered tail.'},
 {'id':'acting','text':'He considers himself a master spy: this enormous hippo is absurdly convinced he can sneak past unnoticed. In full-body three-quarter view facing left, crouch and pitch his body forward, thrust his head forward and bend his knees in exaggerated delicate tiptoeing. Keep exactly two forelimbs and two hind limbs. Raise the near forepaw beside his tight closed lips with one short blunt digit held upright in a shushing gesture; extend the other forepaw backward for balance with its tip visible. Support his weight on the toe tips of one hind foot while lifting the other hind foot behind with a bent knee. One eyebrow is arched and the other flatter; his concentration is comically conspiratorial. Convey the joke through this overcareful acting.'},
 {'id':'marks','text':'Use exactly FOUR small intentional solid magenta features, each detached from every contour: TWO simplified dot eyes on the upper face and TWO compact oval nostrils on the upper muzzle. The eyes are dot eyes without outer eye outlines, sclera regions or iris rings. Keep both eye dots distinct and both nostril dots distinct, with visible white space between all four marks and surrounding lines. These are the only solid features in the drawing.'},
 {'id':'technique','text':'Use only essential contours and internal detail with one uniform clearly readable structural stroke width. Draw smooth continuous opaque lines, coherent joints and readable overlaps. Close the boundaries of enclosed regions; the eyebrows, closed-mouth line, toe divisions and tail detail may remain intentional open strokes. Keep feet and digits outlined with white interiors. Avoid accidental gaps, duplicate contours, scribbles, tiny illegible regions and merged ink patches.'},
 {'id':'composition','text':'Square 1:1 canvas, one centered complete hippo with generous white margins on every side, aiming for at least roughly 5 percent outer space. Keep both ears, broad muzzle, raised digit, all four limb extremities and short tail wholly inside the canvas without cropping.'},
 {'id':'ink','text':'Use pure solid magenta #FF00FF (RGB 255,0,255) for all structural drawing lines and for the four specified compact facial marks. Use pure white #FFFFFF for the background and every other enclosed interior. Mouth, body, ears, limbs and feet must never become solid filled surfaces. No black, gray or other drawing ink, shadows, shading, hatching, gradients, texture, translucency or additional solid dots or patches.'},
 {'id':'background','text':'Leave the background empty white. No clothing, props, extra characters, scenery, ground line, decorative symbols, motion marks, text, labels or watermarks. Return only the illustration.'}
]
obs=[]
def add(id_,text,source,cids,disposition='represented',condition=True,reason='Visible obligation retained in the listed clauses'):
    obs.append({'id':id_,'text':text,'source_locator':source,'condition':condition,'clause_ids':cids,'disposition':disposition,'reason':reason})

items=[
 ('user',REQUEST,'brief.json#/user_requirements',['subject','acting','marks','technique']),
 ('artistic-decisions',art,'brief.json#/artistic_decisions',['subject','acting','marks','technique','composition','ink','background']),
 ('style','Doodle V2.1; personality, selective exaggeration, expressive simplicity','docs/doodle-v2.1.md',['subject','acting']),
 ('variant','Basic: recognizable simple shapes and essential internal detail','basic-variant.md',['subject','technique']),
 ('uniform-width','Uniform structural width, mark diameter does not redefine structural width','docs/modes.md; marks-v2.1-experimental.md',['technique']),
 ('subject-count','One hippo with exactly four limbs','brief.json#/artistic_decisions/pose',['subject','acting','composition']),
 ('humor','Specific stealth-spy comic premise and eccentric concentration','brief.json#/artistic_decisions/comic_premise',['acting']),
 ('pose','Crouched exaggerated tiptoe, one shush paw, one rearward forepaw, one supporting and one lifted hind foot','brief.json#/artistic_decisions/pose',['acting']),
 ('expression','Conspiratorial dot-eye face, asymmetric eyebrows, tight closed lips','brief.json#/artistic_decisions/expression',['acting','marks']),
 ('format','1:1 default, no promised native pixel dimensions','resolution.json#/format_resolution/composition',['composition']),
 ('framing','Complete centered subject, protected ears muzzle digit feet and tail','brief.json#/artistic_decisions/composition',['composition']),
 ('margins','Generous white margins, 5% experimental objective rather than acceptance threshold','formatos-y-composicion.md#margenes-experimentales',['composition']),
 ('ink','Request #FF00FF structural ink and enumerated marks only','docs/modes.md#boceto-mark-v21',['ink','marks']),
 ('surfaces','White #FFFFFF background and interiors except four declared compact marks','docs/modes.md#boceto-mark-v21',['ink','marks','technique']),
 ('eyes','Two simplified dot eyes; no anatomical eye regions represented or required in selected branch','docs/marks-v2.1-experimental.md#eye-anatomy',['marks']),
 ('nostrils','Exactly two compact solid nostrils','brief.json#/artistic_decisions/feature_representation/nostrils',['marks']),
 ('mark-authorization','Current commission-specific Owner permission, restricted to chosen dot eyes and nostrils','brief.json#/authorization_scope',['marks','ink']),
 ('mark-features',MARKS,'resolution.json#/resolution/marks',['marks','ink']),
 ('mark-separation','Intentional compact marks remain detached from neighboring outlines and each other','docs/marks-v2.1-experimental.md#operational-interpretation',['marks','technique']),
 ('no-other-marks','No additional solid details, patches or extended surfaces','brief.json#/artistic_decisions/mark_scope; docs/marks-v2.1-experimental.md',['marks','ink']),
 ('mouth','Closed mouth line; no cavity, tongue or teeth depicted; no solid mouth','brief.json#/artistic_decisions/feature_representation/mouth',['acting','technique','ink']),
 ('feet','Outlined feet and digits with white interiors, no solid toe marks','brief.json#/artistic_decisions/feature_representation/feet',['technique','ink']),
 ('line-integrity','Smooth continuous opaque lines, no accidental gaps, duplicates, scribbles or merged patches','docs/modes.md',['technique']),
 ('closures','Close enclosed shapes, keep intentional stroke features open','common-prompt.md; graphic-planning.md',['technique']),
 ('no-shading','No shadows, shading, textures, gradients, hatching or translucent marks','docs/modes.md',['ink']),
 ('background','Empty white background','docs/modes.md',['ink','background']),
 ('restrictions','No extra props, outfit, symbols, text, scenery or watermarks','docs/modes.md',['background']),
]
for x in items:add(*x)
for id_,text,reason in [
 ('anatomical-eye-branch','Hollow sclera/iris/pupil anatomy','Intentionally simplified dot-eye branch selected; no independently colorable eye regions requested.'),
 ('other-MARK-features','Freckles or similar compact features mentioned generically in experimental document','Current Owner authority enumerates only eyes/pupils and nostrils; no authority for other marks.'),
 ('color-branch','Color fills and nonmagenta pupils','Monochrome sin-color selected.'),
 ('advanced-branch','Advanced hierarchy and detail','Basic explicitly requested.'),
 ('open-mouth-branch','Visible tongue and teeth boundaries','Closed mouth chosen; no visible tongue or teeth required.')
]:add(id_,text,'docs/modes.md and current brief',[],'inapplicable',False,reason)
for id_,text in [
 ('execute','Use native image_gen only, exact saved prompt and transparent_background=false; no references.'),
 ('preserve','Preserve original bytes and all attempts, no palette normalization, retouching or overwrite.'),
 ('validate','Inspect global and relevant crops; measure ratio, RGB, margins and mark separation; separate conformity, static function and delivery.'),
 ('functional-limit','Real mask, rendered SVG and extraction remain unverified without native engine access; no color/animation certification.'),
 ('scope-boundary','No component, motor, organizer, stable configuration or parent checkout modifications.')
]:add(id_,text,'native candidate CORE and current task',[],'agent_only',True,'Execution/audit duty kept outside the visual prompt.')
for clause in clauses:clause['source_ids']=[o['id'] for o in obs if clause['id'] in o['clause_ids']]
prompt='\n\n'.join(c['text'] for c in clauses)
payload={'prompt':prompt,'transparent_background':False}
record={'id':OUT.name,'status':'DOCUMENTARY_READY','recorded_at_utc':STAMP,'source':{'path':'brief.json','sha256':sha(OUT/'brief.json')},'execution_authorized':True,'authorization_scope':brief['authorization_scope'],'user_requirements':brief['user_requirements'],'artistic_decisions':art,'resolution':resolved['resolution'],'format_resolution':resolved['format_resolution'],'clauses':clauses,'obligations':obs,'prompt':prompt,'payload':payload,'omitted_restrictions':[o for o in obs if o['disposition'] in ['inapplicable','agent_only']],'unverified_capabilities':['underlying model','native dimensions','exact RGB','generative equivalence','real mask and SVG extraction','coloring and animation'],'conflicts':[],'semantic_review':{'status':'reviewed','notes':'Four compact features only: two eyes and two nostrils. Dot-eye branch chosen instead of simultaneous compact-pupil/anatomical-eye branches. No generalized permission imported from freckles/similar examples. All other surfaces white; closed mouth and outlined toes retained. Exactly four limbs, shush/tiptoe acting, full subject and empty square canvas preserved. Resolution authorization flag remains untouched; current execution permission is recorded separately.'},'MARK_scope_verification':{'wrapper_accepts':True,'technical_contract':r['technical_contract'],'eye_representation':r['eye_representation'],'exact_feature_list_matches':r['marks']==MARKS,'authorization_matches':r['mark_authorization']==AUTH,'semantic_scope_review':'Chosen list is a strict subset of the current Owner permission; no other features authorized. The wrapper verifies presence of a nonempty authorization and feature list, while the agent verifies their semantic scope.'}}
write('composition-record.json',record)
write('prompt.txt',prompt)
write('payload.json',payload)
check=subprocess.run([sys.executable,'-B','scripts/candidate_integration.py','check',str(OUT/'composition-record.json')],cwd=ROOT,capture_output=True,encoding='utf-8')
write('check.json',check.stdout)
sources=['CORE.md','dependencies.lock.json','scripts/candidate_integration.py','docs/modes.md','docs/record.md','docs/doodle-v2.1.md','docs/marks-v2.1-experimental.md','.agents/skills/estilos-ilustracion/catalogo.json','.agents/skills/estilos-coloreado/catalogo.json','.agents/skills/trazostudio-magenta/SKILL.md','.agents/skills/trazostudio-magenta/references/common-prompt.md','.agents/skills/trazostudio-magenta/references/basic-variant.md','.agents/skills/composicion-prompt-imagen/SKILL.md','.agents/skills/composicion-prompt-imagen/references/contract.md','.agents/skills/composicion-prompt-imagen/references/image-gen.md','.agents/skills/validacion-boceto/SKILL.md','.agents/skills/validacion-boceto/references/quality-contract.md','.agents/skills/validacion-boceto/references/adaptive-visual-inspection.md','.agents/skills/validacion-boceto/references/technical-validation.md','.agents/skills/validacion-boceto/references/defect-classification.md','.agents/skills/formatos-boceto/references/formatos-y-composicion.md']
write('precall-manifest.json',{'recorded_at_utc':STAMP,'sources':[{'path':p,'sha256':sha(ROOT/p)} for p in sources],'files':[{'path':p.name,'sha256':sha(p)} for p in sorted(OUT.iterdir()) if p.is_file()]})
print(check.stdout)
print(json.dumps({'output':str(OUT),'prompt_characters':len(prompt),'obligations':len(obs),'payload_sha256':sha(OUT/'payload.json'),'MARK_scope_verified':record['MARK_scope_verification']},ensure_ascii=False))
sys.exit(check.returncode)
