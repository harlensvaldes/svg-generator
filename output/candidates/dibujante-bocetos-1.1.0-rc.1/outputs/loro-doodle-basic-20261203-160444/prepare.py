from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import os
import subprocess
import sys

os.environ['PYTHONUTF8']='1'
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
STAMP=datetime.now(timezone.utc).isoformat()
REQUEST='ahora dame la version basica de un loro excentrico bailarin.'

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def write(name,value):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:
        f.write(value if isinstance(value,str) else json.dumps(value,ensure_ascii=False,indent=2)+'\n')
def run(args):return subprocess.run([sys.executable,'-B','scripts/candidate_integration.py',*args],cwd=ROOT,capture_output=True,encoding='utf-8',check=True).stdout

write('dependencies.json',run(['dependencies']))
resolved=json.loads(run(['resolve','--illustration','doodle','--variant','basic','--eye-representation','regions']))
assert resolved['resolution']['technical_contract']=='boceto-regions' and not resolved['resolution']['marks_enabled'] and not resolved['resolution']['marks'] and resolved['resolution']['mark_authorization'] is None
write('resolution.json',resolved)
art={
 'personality':'A flamboyant, unpredictable swing soloist who seems to hear an entirely personal rhythm.',
 'intention':'Show off a buoyant syncopated dance step with delighted self-confidence.',
 'comic_premise':None,
 'acting':'Opposing wing heights, a high lifted bent leg and a long counterbalancing tail create a lively asymmetrical diagonal; head held proudly.',
 'pose':'Complete parrot with head in left-facing side profile, one visible eye. Body leans slightly toward viewer right, one wing raised in an open fan and the other swept low. Exactly two wings and two legs: one supporting leg bends springily on its toes; the other leg bends and lifts forward, with raised toes splayed. Long pointed tail feathers sweep backward as a counterbalance.',
 'expression':'Bright, proud delight; closed hooked beak with a small upward mouth corner, head perked and eye looking forward along its profile.',
 'style':'Doodle V2.1, contextual choice carried forward by the current instruction',
 'variant':'basic',
 'composition':'One centered full-body parrot on a square 1:1 canvas. Protect crest, beak tip, wings, raised toes, supporting foot and tail tips; generous white margins, 5% experimental outer objective.',
 'feature_representation':{
  'recognition':'Large strong hooked parrot beak, rounded head, three swept head feathers, compact curved torso, broad wing fans with only three or four large feather tips, long tapered tail feathers and simple bird feet.',
  'eye':'Exactly one large visible eye in profile. Three detached nested closed outlines: outer eye oval enclosing white sclera, medium circular iris, smaller concentric hollow circular pupil. Broad white gaps all around; pupil white. No second eye on the hidden side.',
  'nostril':'One small closed hollow oval on the visible upper beak, large enough to retain a readable white center.',
  'beak':'Closed hooked beak; upper and lower beak surfaces separated with white interiors. No open mouth cavity, tongue or teeth.',
  'feet':'Outlined feet, toes and any visible claws remain white inside; no solid toe tips.',
  'palette':'Only #FF00FF structural line ink on #FFFFFF background and interiors; no solid marks of any kind.'
 },
 'decision_origin':'Autonomous ordinary decisions under current parrot request; no MARK authorization from the hippo reused.'
}
brief={'id':OUT.name,'recorded_at_utc':STAMP,'native_identity':'dibujante-bocetos 1.1.0-rc.1 / DB-EVOLVED-RC1','user_requirements':[{'id':'user','text':REQUEST,'source_locator':'current Owner request relayed by /root','condition':True}],'contextual_instruction':'Original Doodle basic, monochrome magenta, ordinary boceto-regions, no MARK. Prior hippo authorization was commission-specific.','artistic_decisions':art,'authorization_scope':{'execution_authorized':True,'operation':'one original parrot sketch','MARK_authorized':False,'budget':'one initial image; at most two additional ordinary corrections only for observed blocking defects','preservation':'Keep all original bytes, prompts and payloads; no palette normalization, silent retouching or overwrite','scope':'No package, engine, organizer, stable configuration or parent checkout edits; no animation; no campaign'}}
write('brief.json',brief)

clauses=[
 {'id':'subject','text':'Create one original clean outline-only basic Doodle illustration of an eccentric dancing parrot. Use spontaneous expressive simplicity, selective exaggeration and a compact readable silhouette: rounded head, a large strong hooked beak, three swept head feathers, curved torso, broad wings with just a few large feather tips, long tapered tail feathers and simple bird feet.'},
 {'id':'acting','text':'This flamboyant swing soloist dances to a rhythm entirely his own, with buoyant self-confidence. Show a lively asymmetrical syncopated step: head proudly perked in LEFT-FACING SIDE PROFILE, body leaning slightly right, one wing raised in an open fan and the other swept low. Keep exactly two wings and two legs. The supporting leg bends springily on its toes; the other leg bends and lifts forward, its toes splayed. Sweep the long tail backward to counterbalance the step. Keep the hooked beak closed with a small upward mouth corner expressing delighted pride.'},
 {'id':'eye','text':'Show exactly ONE large visible eye on the profile head. Give it THREE fully closed nested outlines: a large outer eye oval surrounding a white sclera, a medium circular iris, and a much smaller hollow circular pupil. Keep the iris and pupil concentric, with broad visible WHITE SPACE between them all the way around, and keep a broad white gap between the iris and outer eye oval as well. The pupil center stays WHITE. No touching eye contours and no solid dots. The eye faces forward along the head profile; the hidden far-side eye is not visible. On the upper beak, draw one separate hollow oval nostril with a clearly white center. Keep the beak below and separate from the eye.'},
 {'id':'technique','text':'Use simple recognizable shapes and only the essential internal details. Use one uniform clearly readable structural stroke width throughout. Keep coherent anatomy, smooth continuous opaque lines, legible overlaps and generous white separation. Close the boundaries of enclosed regions; the small closed-mouth crease and feather or toe divisions may remain intentional open strokes. Outline feet, toes and any visible claws with white interiors. Avoid accidental gaps, duplicate contours, scribbles, tiny illegible regions and merged ink patches.'},
 {'id':'frame','text':'Square 1:1 composition, one centered complete parrot with generous white margins on every side, aiming for at least roughly 5 percent outer space. Keep the crest, beak tip, both wings, raised toes, supporting foot and all tail tips wholly inside the canvas without cropping.'},
 {'id':'ink','text':'Every external and internal drawing stroke must be pure solid magenta #FF00FF (RGB 255,0,255). Use pure white #FFFFFF for the background and every enclosed interior, including eye, iris, pupil, nostril, beak and all feather and foot surfaces. Magenta is reserved exclusively for lines. No filled surfaces, solid dots or disks, dark cavities, black or gray ink, shadows, shading, hatching, gradients, textures or translucent marks.'},
 {'id':'background','text':'Leave the background empty white. No clothing, props, extra characters, scenery, ground line, music notes, decorative symbols, motion marks, text, labels or watermarks. Return only the illustration.'}
]
obs=[]
def add(id_,text,source,cids,disposition='represented',condition=True,reason='Visible obligation retained in the listed clauses'):
 obs.append({'id':id_,'text':text,'source_locator':source,'condition':condition,'clause_ids':cids,'disposition':disposition,'reason':reason})
for x in [
 ('user',REQUEST,'brief.json#/user_requirements',['subject','acting','technique']),
 ('artistic-decisions',art,'brief.json#/artistic_decisions',['subject','acting','eye','technique','frame','ink','background']),
 ('style','Doodle V2.1 personality, selective exaggeration and expressive simplicity','docs/doodle-v2.1.md',['subject','acting']),
 ('variant','Basic: compact silhouette, recognizable simple shapes and essential internal detail','basic-variant.md',['subject','technique']),
 ('anatomy','One parrot, exactly two wings and two legs, hooked beak, broad feather fans and tail','brief.json#/artistic_decisions/feature_representation/recognition',['subject','acting']),
 ('acting','Eccentric swing solo, asymmetrical wing heights, raised bent leg, supporting toe stance, tail counterbalance','brief.json#/artistic_decisions/acting',['acting']),
 ('expression','Bright proud delight, closed hooked beak, head perked and looking forward','brief.json#/artistic_decisions/expression',['acting','eye']),
 ('eyes','One visible anatomical eye in profile, hidden far eye not shown','docs/modes.md#boceto-regions; brief.json#/artistic_decisions/feature_representation/eye',['eye']),
 ('sclera','Outer eye contour bounds white sclera','docs/modes.md#boceto-regions',['eye','ink']),
 ('iris','Distinct closed white iris region, separate from pupil','docs/modes.md#boceto-regions',['eye','ink']),
 ('pupil','Hollow closed pupil with clearly white center, no solid pupil marks','docs/modes.md#boceto-regions',['eye','ink']),
 ('gaze','Eye looks forward along head profile','brief.json#/artistic_decisions/expression',['eye']),
 ('eye-separation','Broad white gaps among all three closed eye contours, none touching','docs/modes.md; common-prompt.md#hollow-shapes',['eye','technique']),
 ('nostril','One visible hollow closed nostril, white center','brief.json#/artistic_decisions/feature_representation/nostril; common-prompt.md',['eye','ink']),
 ('beak','Closed upper/lower hooked beak surfaces white, no mouth cavity','brief.json#/artistic_decisions/feature_representation/beak',['acting','ink']),
 ('uniform-width','Uniform readable structural width; no advanced hierarchy','basic-variant.md',['technique']),
 ('feet','Outlined feet, toes and claws, white interiors','brief.json#/artistic_decisions/feature_representation/feet',['technique','ink']),
 ('line-integrity','Smooth continuous opaque lines, coherent anatomy, no accidental gaps, duplicates or merged masses','docs/modes.md',['technique']),
 ('closures','Close enclosed shapes, keep intentional mouth/feather/toe stroke divisions open','common-prompt.md; graphic-planning.md',['technique']),
 ('format','Default 1:1, no native pixel dimension promise','resolution.json#/format_resolution/composition',['frame']),
 ('framing','Complete centered subject and protected crest/beak/wings/feet/tail','brief.json#/artistic_decisions/composition',['frame']),
 ('margins','Generous white space, 5% experimental nonbinding objective','formatos-y-composicion.md#margenes-experimentales',['frame']),
 ('ink','Request pure #FF00FF lines only','docs/modes.md#boceto-regions',['ink']),
 ('surfaces','All enclosed interiors/background #FFFFFF, no solid marks or fills','docs/modes.md#boceto-regions',['eye','technique','ink']),
 ('no-shading','No shadow, shading, hatching, gradients, texture, translucency or other drawing ink','docs/modes.md',['ink']),
 ('background','Empty white background','docs/modes.md',['ink','background']),
 ('restrictions','No outfit, props, external symbols, music notes, text, scenery or watermarks','docs/modes.md',['background'])
]:add(*x)
for id_,text,reason in [
 ('MARK-branch','Compact eyes/pupils, nostrils or any other solid marks','No MARK permission for current parrot; hippo permission expired with that commission.'),
 ('color-branch','Color fill or dark nonmagenta pupils','Monochrome sin-color selected.'),
 ('advanced-branch','Advanced hierarchy and additional detail','Basic explicitly requested.'),
 ('open-mouth-branch','Tongue, teeth and mouth cavity boundaries','Closed beak chosen, no internal mouth surfaces visible.')
]:add(id_,text,'current brief and docs/modes.md',[],'inapplicable',False,reason)
for id_,text in [
 ('execute','Use native image_gen only, exact saved prompt and transparent_background=false; no references.'),
 ('preserve','Preserve all original bytes and attempt records; no palette normalization, retouching or overwrite.'),
 ('validate','Inspect global plus relevant regions, measure dimensions, RGB and margins, distinguish graphic conformity and functional verdicts.'),
 ('functional-limit','Real mask, SVG/render and extraction remain unverified without native engine access; no color or animation certification.'),
 ('scope-boundary','Do not modify package, motor, organizer, stable configuration or parent checkout.')
]:add(id_,text,'native candidate CORE and current task',[],'agent_only',True,'Execution/audit duty kept outside the visual prompt.')
for c in clauses:c['source_ids']=[o['id'] for o in obs if c['id'] in o['clause_ids']]
prompt='\n\n'.join(c['text'] for c in clauses)
payload={'prompt':prompt,'transparent_background':False}
record={'id':OUT.name,'status':'DOCUMENTARY_READY','recorded_at_utc':STAMP,'source':{'path':'brief.json','sha256':sha(OUT/'brief.json')},'execution_authorized':True,'authorization_scope':brief['authorization_scope'],'user_requirements':brief['user_requirements'],'artistic_decisions':art,'resolution':resolved['resolution'],'format_resolution':resolved['format_resolution'],'clauses':clauses,'obligations':obs,'prompt':prompt,'payload':payload,'omitted_restrictions':[o for o in obs if o['disposition'] in ['inapplicable','agent_only']],'unverified_capabilities':['underlying model','native dimensions','exact RGB','generative equivalence','real mask and SVG extraction','coloring and animation'],'conflicts':[],'semantic_review':{'status':'reviewed','notes':'One parrot, two wings/two legs, exactly one visible eye in profile. Three nested separate hollow eye boundaries and one hollow nostril. All interiors white, no marks. No hippo permission inherited. Basic uniform line width, full subject, protected tail/feet and empty square canvas retained. Eccentric dance performance is specified; no separate comic premise forced because humor was not explicitly requested. Resolver authorization flag untouched; current execution permission recorded separately.'}}
write('composition-record.json',record)
write('prompt.txt',prompt)
write('payload.json',payload)
check=run(['check',str(OUT/'composition-record.json')])
write('check.json',check)
sources=['CORE.md','dependencies.lock.json','scripts/candidate_integration.py','docs/modes.md','docs/record.md','docs/doodle-v2.1.md','.agents/skills/estilos-ilustracion/catalogo.json','.agents/skills/estilos-coloreado/catalogo.json','.agents/skills/trazostudio-magenta/SKILL.md','.agents/skills/trazostudio-magenta/references/common-prompt.md','.agents/skills/trazostudio-magenta/references/basic-variant.md','.agents/skills/composicion-prompt-imagen/SKILL.md','.agents/skills/composicion-prompt-imagen/references/contract.md','.agents/skills/composicion-prompt-imagen/references/image-gen.md','.agents/skills/validacion-boceto/SKILL.md','.agents/skills/validacion-boceto/references/quality-contract.md','.agents/skills/validacion-boceto/references/adaptive-visual-inspection.md','.agents/skills/validacion-boceto/references/technical-validation.md','.agents/skills/validacion-boceto/references/defect-classification.md','.agents/skills/formatos-boceto/references/formatos-y-composicion.md']
write('precall-manifest.json',{'recorded_at_utc':STAMP,'sources':[{'path':p,'sha256':sha(ROOT/p)} for p in sources],'files':[{'path':p.name,'sha256':sha(p)} for p in sorted(OUT.iterdir()) if p.is_file()]})
print(check)
print(json.dumps({'output':str(OUT),'prompt_characters':len(prompt),'obligations':len(obs),'payload_sha256':sha(OUT/'payload.json'),'MARK_enabled':False},ensure_ascii=False))
