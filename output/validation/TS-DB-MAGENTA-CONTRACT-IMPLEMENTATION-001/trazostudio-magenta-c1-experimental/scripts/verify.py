"""Portable verification. Standard-library documentary/XML checks; --pixels optional."""
from pathlib import Path
import json,re,hashlib,sys,xml.etree.ElementTree as ET
C=Path(__file__).resolve().parents[1]
NS='{http://www.w3.org/2000/svg}'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def normalize(e):return (e.tag,tuple(sorted(e.attrib.items())),tuple(normalize(x) for x in e))
def documents():
 links=[]
 for p in C.rglob('*.md'):
  for rel in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
   target=(p.parent/rel).resolve();assert C==target or C in target.parents,(p,rel,'escapes package');assert target.exists(),(p,rel,'missing');links.append([p.relative_to(C).as_posix(),rel])
 skill=(C/'SKILL.md').read_text(encoding='utf-8');assert skill.startswith('---\nname: trazostudio-magenta-c1-experimental\n')
 modules=[(C/'references'/n).read_text(encoding='utf-8') for n in ['common-prompt.md','basic-variant.md','advanced-variant.md']]
 assert set(re.findall(r'\[[A-Z_]+\]',modules[0]))=={'[SUBJECT]','[FRAMING]','[POSE]','[EXPRESSION]','[ASPECT_RATIO]'}
 assert not re.findall(r'\[[A-Z_]+\]',modules[1]+modules[2])
 # Make both complete prompts without either leaking the other variant.
 prompts=[]
 for v in [1,2]:
  text=modules[0].strip()+'\n\n'+modules[v].strip()
  for key in ['SUBJECT','FRAMING','POSE','EXPRESSION','ASPECT_RATIO']:text=text.replace('['+key+']',{'SUBJECT':'an owl','FRAMING':'full body','POSE':'standing','EXPRESSION':'neutral','ASPECT_RATIO':'1:1'}[key])
  assert not re.findall(r'\[[A-Z_]+\]',text);prompts.append(text)
 assert 'does not permit solid MARKs' in prompts[1] and 'LIMITED OPTIONAL MARKS' not in prompts[1]
 assert 'Do not use elongated solid ellipses' in prompts[0]
 catalog=json.loads((C/'asset-catalog.json').read_text());index=json.loads((C/'generator-index.json').read_text())
 assert catalog['new_assets']==10 and len(catalog['assets'])==12
 assert {e['variant'] for e in index['references']}=={'basic','advanced'}
 assert index['automatic_loading'] is False and index['diagnostics_permitted'] is False
 for e in catalog['assets']:
  p=(C/e['path']).resolve();assert C in p.parents and p.is_file();assert sha(p)==e['sha256'],e['path']
 for e in index['references']:
  assert 'diagnostic' not in e['path'] and e['path'].endswith('.png') and sha(C/e['path'])==e['sha256']
  assert e['provenance'] and e['derived_from'] and e['function']
 for ext,h in json.loads((C/'references/provenance.json').read_text())['legacy_advanced'].items():assert sha(C/f'assets/legacy-c0/positive-advanced.{ext}')==h
 manifest=C/'manifest.sha256';manifest_count=0
 if manifest.exists():
  for line in manifest.read_text().splitlines():
   h,rel=line.split('  ',1);p=(C/rel).resolve();assert C in p.parents and sha(p)==h,(rel,'manifest');manifest_count+=1
 return {'links_resolved':len(links),'resolved_prompts':2,'catalog_assets':12,'new_assets':10,'legacy_assets':2,'index_references':2,'diagnostics_in_index':0,'manifest_files_checked':manifest_count,'scope':'Structural/assembly checks; semantic coherence requires human review'}
def svg_checks():
 reports={}
 for entry in json.loads((C/'asset-catalog.json').read_text())['assets']:
  if not entry['path'].endswith('.svg'):continue
  p=C/entry['path'];root=ET.parse(p).getroot();w,h=entry['dimensions'];assert root.get('viewBox')==f'0 0 {w} {h}'
  assert [int(root.get('width')),int(root.get('height'))]==[w,h]
  ids=[e.get('id') for e in root.iter() if e.get('id')];assert len(ids)==len(set(ids)),p
  positive=entry['role']!='human-diagnostic'
  for e in root.iter():
   assert e.tag in {NS+k for k in ['svg','g','rect','circle','ellipse','path','polyline']},e.tag
   for k,v in e.attrib.items():
    assert not any(token in k.lower() for token in ['href','onload','onclick','style']) and 'url(' not in v and 'http' not in v
    if k=='fill':assert v in ['none','#FF00FF','#FFFFFF']
    if k=='stroke':assert v in ['none','#FF00FF']
    if k in ['opacity','fill-opacity','stroke-opacity']:assert float(v)==1
   if positive and 'legacy' not in entry['path']:
    assert e.tag!=NS+'polyline' and 'scale(' not in e.get('transform','')
    if e.get('fill')=='#FF00FF':assert e.get('data-role')=='MARK' and e.tag==NS+'circle' and e.get('stroke')=='none'
    if e.get('data-role') in ['STROKE','REGION']:assert e.get('fill','none')=='none'
  reports[entry['path']]={'dimensions':[w,h],'syntax':'PASS','self_contained':True,'ids_unique':True}
 a=ET.parse(C/'assets/positive/basic-strokes-marks-v2.svg').getroot();b=ET.parse(C/'assets/positive/basic-regions-v2.svg').getroot();comp=ET.parse(C/'assets/positive/positive-basic-experimental-v2.svg').getroot()
 assert [normalize(e) for e in list(comp)[1]]==[normalize(e) for e in list(a)[1:]]
 assert [normalize(e) for e in list(comp)[2]]==[normalize(e) for e in list(b)[1:]]
 assert list(comp)[1].get('transform')=='translate(0 0)' and list(comp)[2].get('transform')=='translate(0 512)'
 return reports
def pixels():
 import numpy as np
 from PIL import Image
 from scipy import ndimage as ndi
 from scipy.spatial import cKDTree
 from sample_geometry import shape_points,matrix
 raster={};geometry={}
 entries=json.loads((C/'asset-catalog.json').read_text())['assets']
 for entry in entries:
  p=C/entry['path']
  if p.suffix=='.png':
   im=Image.open(p);rgb=np.asarray(im);assert im.mode=='RGB' and list(im.size)==entry['dimensions'];assert np.asarray(im.convert('RGBA'))[:,:,3].min()==255
   assert (rgb[:,:,0]==255).all() and (rgb[:,:,2]==255).all()
   white=np.all(rgb==255,axis=2);ink=np.all(rgb==[255,0,255],axis=2);assert white.any() and ink.any()
   assert white[:4].all() and white[-4:].all() and white[:,:4].all() and white[:,-4:].all()
   colors,counts=np.unique(rgb.reshape(-1,3),axis=0,return_counts=True)
   raster[entry['path']]={'mode':im.mode,'dimensions':list(im.size),'opaque':True,'colors':len(colors),'exact_magenta':int(ink.sum()),'exact_white':int(white.sum()),'antialias_pixels':int((~white&~ink).sum()),'rgb_distribution':[[*map(int,c),int(n)] for c,n in zip(colors,counts)]}
  if p.suffix=='.svg' and entry['path'].startswith('assets/positive/'):
   shapes=[]
   def walk(e,style,transform):
    st={**style,**e.attrib};m=transform@matrix(e.get('transform',''))
    if e.get('data-role'):
     pts=shape_points(e);pts=(m@np.column_stack([pts,np.ones(len(pts))]).T).T[:,:2]
     width=float(st.get('stroke-width',0));role=e.get('data-role');assert width==(0 if role=='MARK' else 8),(p,e.get('id'),width)
     if e.get('data-topology')=='closed':assert np.linalg.norm(pts[0]-pts[-1])<1e-6
     lo=pts.min(axis=0)-width/2;hi=pts.max(axis=0)+width/2;assert (lo>0).all() and hi[0]<entry['dimensions'][0] and hi[1]<entry['dimensions'][1]
     shapes.append({'id':e.get('id'),'points':pts,'width':width,'role':role,'topology':e.get('data-topology'),'shared':e.get('data-shared-with')})
    for child in e:walk(child,st,m)
   walk(ET.parse(p).getroot(),{},np.eye(3));gaps=[]
   for i,a in enumerate(shapes):
    for b in shapes[i+1:]:
     if a['shared']==b['id'] or b['shared']==a['id']:continue
     distance=float(cKDTree(a['points']).query(b['points'])[0].min())-(a['width']+b['width'])/2
     required=24 # Asset design goal only; includes marks with nominal reference width 8.
     assert distance>=required-.1,(entry['path'],a['id'],b['id'],distance,required)
     gaps.append({'a':a['id'],'b':b['id'],'sampled_edge_gap':round(distance,4),'required_asset_goal':required})
   shared=[s for s in shapes if s['shared']]
   for s in shared:
    y=s['points'][[0,-1],1];expect=(32+16 if 'tooth' in s['id'] else 32+192)
    if 'positive-basic-' in p.name:expect+=512
    assert np.allclose(y,expect),(s['id'],y,expect)
   geometry[entry['path']]={'shape_count':len(shapes),'marks':sum(s['role']=='MARK' for s in shapes),'min_sampled_gap':min(g['sampled_edge_gap'] for g in gaps),'clearances':gaps,'method':'Dense vector samples and half-width subtraction, 0.1 unit tolerance; not interval proof','shared_edges_checked':len(shared)}
 im=np.asarray(Image.open(C/'assets/positive/positive-basic-experimental-v2.png'))
 # Explicit white probes for every intended compartment (tooth centers enlarged in C1).
 probes={'eye-white':(832,110),'pupil-hollow':(192,648),'nostril-hollow':(512,648),'tooth-left':(780,584),'tooth-right':(884,584),'cavity':(832,640),'tongue':(832,712),'patch':(192,888),'outer-around-mark':(480,888),'nested-annulus':(758,888),'nested-inner':(832,888)}
 for name,(x,y) in probes.items():assert (im[y-2:y+3,x-2:x+3]==255).all(),('white probe',name,(x,y))
 marks=[(448,136),(512,136),(584,136),(832,136),(128,376),(532,888)]
 for x,y in marks:assert (im[y-2:y+3,x-2:x+3]==[255,0,255]).all(),('mark',x,y)
 # Measure all bounded white components and their inscribed distance on the raster.
 mask=(im[:,:,1]<=235);labels,n=ndi.label(~mask);edges=np.unique(np.r_[labels[0],labels[-1],labels[:,0],labels[:,-1]])
 interiors=[]
 for k in range(1,n+1):
  if k not in edges:
   m=labels==k;interiors.append({'area':int(m.sum()),'max_white_distance_px':float(ndi.distance_transform_edt(m).max())})
 assert len(interiors)==11,interiors
 return {'raster':raster,'geometry':geometry,'white_probes_5x5':probes,'mark_probes_5x5':marks,'bounded_white_components':interiors,'measurement_mask':'green <=235 for descriptive raster geometry only; not production ink mask'}
def main():
 result={'documentary':documents(),'svg':svg_checks()}
 if '--pixels' in sys.argv:result['pixels']=pixels()
 print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
