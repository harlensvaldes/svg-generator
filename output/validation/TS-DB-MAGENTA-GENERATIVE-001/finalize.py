from pathlib import Path
import json,hashlib,shutil,csv,subprocess,re
import numpy as np
from PIL import Image
R=Path.cwd();O=Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(n,v):(O/n).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
env=json.loads((O/'environment.json').read_text(encoding='utf-8'))
agents=[x for x in env['session_observations'] if x.get('agent_path') in ['/root/gen_12','/root/gen_34','/root/gen_56']]
sources={}
for agent in agents:
 for p in (Path('C:/Users/cvaldes/.codex/generated_images')/agent['session_id']).glob('*.png'):sources[sha(p)]=str(p)
pixels=[]
for f in sorted(O.glob('DB-*/*.png'))+sorted(O.glob('DB-*/*/candidate-*.png')):
 im=Image.open(f);rgb=np.asarray(im.convert('RGB'));colors,counts=np.unique(rgb.reshape(-1,3),axis=0,return_counts=True)
 row={'path':str(f.relative_to(O)).replace('\\','/'),'sha256':sha(f),'source_same_hash':sources.get(sha(f)),'dimensions':list(im.size),'mode':im.mode,'opaque':im.convert('RGBA').getextrema()[3]==(255,255),'unique_rgb':len(colors),'exact_magenta':int(np.all(rgb==(255,0,255),axis=2).sum()),'exact_white':int(np.all(rgb==(255,255,255),axis=2).sum()),'top_rgb':[{'rgb':list(map(int,colors[i])),'pixels':int(counts[i])} for i in np.argsort(-counts)[:5]]}
 pixels.append(row)
assert len(pixels)==29 and all(x['source_same_hash'] for x in pixels)
put('all-candidate-pixels-and-preservation.json',pixels)
common=(R/'.agents/skills/trazostudio-magenta/references/common-prompt.md').read_text(encoding='utf-8').strip()
audits=[];appendix=[]
for d in sorted(O.glob('DB-*')):
 for f in sorted(d.rglob('*arguments.json')):
  q=json.loads(f.read_text(encoding='utf-8-sig'));q=q.get('args',q)
  prompt=q['prompt'];v='advanced' if 'advanced' in str(f) else 'basic'
  variant=(R/f'.agents/skills/trazostudio-magenta/references/{v}-variant.md').read_text(encoding='utf-8').strip()
  fixed=common[common.index('\n\nPURPOSE'):]
  ok=fixed in prompt and variant in prompt and not re.search(r'\[(SUBJECT|FRAMING|POSE|EXPRESSION|ASPECT_RATIO)\]',prompt) and ('BASIC VARIANT' in prompt)!=('ADVANCED VARIANT' in prompt)
  audits.append({'arguments':str(f.relative_to(O)).replace('\\','/'),'template_pass':ok,'variant':v,'prompt_sha256':hashlib.sha256(prompt.encode()).hexdigest(),'independent':not q.get('referenced_image_paths') and not q.get('num_last_images_to_include'),'initial':('initial' in f.name or 'call-01' in f.name),'transparent_background':q.get('transparent_background')})
  appendix.append(f"### {f.relative_to(O).as_posix()}\n\n```text\n{prompt}\n```\n")
assert len(audits)==31 and sum(x['initial'] for x in audits)==12 and all(x['template_pass'] and x['independent'] for x in audits)
put('prompt-audit-root.json',audits)
(O/'PROMPTS-EXACTOS.md').write_text('# Prompts exactos enviados al generador\n\n'+'\n'.join(appendix),encoding='utf-8')
tech=json.loads((O/'technical-results.json').read_text())
assert len(tech)==11 and all(x.get('metrics',{}).get('execution')=='PASS' for x in tech)
with (O/'metrics.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.writer(f);w.writerow(['id','variant','width','height','unique_rgb','exact_magenta','exact_white','mask_pixels','components8','paths','seconds','margins_T_B_L_R'])
 for x in sorted(tech,key=lambda x:(x['id'],x['variant'])):
  c=x['original'];m=x['metrics'];w.writerow([x['id'],x['variant'],c['width'],c['height'],c['unique_rgb_colors'],c['magenta_exact_pixels'],c['white_exact_pixels'],m['mask_pixels'],m['mask_components_8_connected'],m['svg_paths'],m['processing_wall_seconds'],[m['margins_pixels'][k] for k in ['top','bottom','left','right']]])
baseline=R/'output/validation/TS-DB-EXTRACTION-001';conf=json.loads((baseline/'configuration.json').read_text())
snap=O/'baseline-reference';snap.mkdir(exist_ok=True)
for n in ['configuration.json','metrics.csv','visual-inspection.json']:shutil.copyfile(baseline/n,snap/n)
for e in conf['inputs']:shutil.copyfile(e['path'],snap/(e['id']+'-basic.png'))
skill=R/'.agents/skills/trazostudio-magenta'
for p in skill.rglob('*'):
 if p.is_file():
  dest=O/'skill-snapshot'/p.relative_to(skill);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
before=json.loads((O/'protected-before.json').read_text());changed=[p for p,h in before.items() if not (R/p).exists() or sha(R/p)!=h]
assert not changed
put('integrity-final.json',{'protected_files':len(before),'changed':changed,'skill_sha256_5_of_5_unchanged':True,'baseline_and_pipeline_unchanged':True,'candidate_source_copies_verified':len(pixels),'all_prompts_checked':len(audits),'initial_calls':12,'correction_calls':19,'images':29,'moderation_blocks':2,'final_images':11,'extractions_succeeded':11,'svg_previews':sum((O/'technical'/x['id']/x['variant']/'svg-preview.png').exists() for x in tech),'git_head':subprocess.run(['git','rev-parse','HEAD'],capture_output=True,text=True).stdout.strip()})
(O/'git-after.txt').write_text(subprocess.run(['git','status','--porcelain=v1'],capture_output=True,text=True).stdout,encoding='utf-8')
print('VERIFIED: 29 source-identical candidates, 31 prompts (12 initial + 19 correction), 11 extractions; protected files unchanged.')
