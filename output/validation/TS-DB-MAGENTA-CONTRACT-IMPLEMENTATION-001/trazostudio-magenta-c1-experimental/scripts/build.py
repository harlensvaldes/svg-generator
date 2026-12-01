"""Deterministic C1 SVG assets and catalog. Python standard library only."""
from pathlib import Path
import json,hashlib,copy
from vector import *
C=Path(__file__).resolve().parents[1]
ORIGINS=[(48,32),(368,32),(688,32),(48,272),(368,272),(688,272)]
POS='assets/positive/'
DIA='assets/diagnostic-human-only/'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def shape(g,tag,id,role='STROKE',closed=False,**attrs):
 e=add(g,tag,id,closed=closed,**attrs);e.set('data-role',role)
 if role=='MARK':e.set('fill',INK);e.set('stroke','none');e.set('stroke-width','0');e.set('data-reference-width','8')
 return e
def mark(g,id,x,y,r):return shape(g,'circle',id,'MARK',True,cx=x,cy=y,r=r)
def mouth(g,prefix,x=24,y=16,w=240,h=176,bad=False):
 shape(g,'rect',prefix+'-cavity','REGION',True,x=x,y=y,width=w,height=h,rx=32,**({'fill':INK} if bad else {}))
 if bad:return
 for suffix,d in [('tooth-left',f'M {x+32} {y} L {x+68} {y+64} L {x+104} {y}'),('tooth-right',f'M {x+136} {y} L {x+172} {y+64} L {x+208} {y}'),('tongue',f'M {x+80} {y+h} Q {x+80} {y+h-48} {x+120} {y+h-48} Q {x+160} {y+h-48} {x+160} {y+h}')]:
  e=shape(g,'path',prefix+'-'+suffix,'REGION',False,d=d);e.set('data-topology','shared-boundary');e.set('data-shared-with',prefix+'-cavity')
def wedge(g,id,x,y,fill=INK):return shape(g,'path',id,'REGION',True,d=f'M {x-70} {y+12} Q {x} {y-60} {x+70} {y+12} Q {x} {y-16} {x-70} {y+12} Z',fill=fill)
def master(which):
 s=svg(1024,512)
 for i,(x,y) in enumerate(ORIGINS):
  g=group(f'{which}-cell-{i+1}',f'translate({x} {y})');s.append(g);p=f'{which}-{i+1}'
  if which=='P11':
   if i==0:
    for j,d in enumerate(['M 64 48 L 224 48','M 64 104 Q 144 64 224 104','M 64 148 L 224 172']):shape(g,'path',p+f'-line-{j}',d=d)
   if i==1:
    for j,(cx,r) in enumerate([(80,8),(144,12),(216,16)]):mark(g,p+f'-point-{j}',cx,104,r)
   if i==2:
    shape(g,'ellipse',p+'-eye','REGION',True,cx=144,cy=104,rx=60,ry=44);mark(g,p+'-pupil',144,104,12)
   if i==3:
    mark(g,p+'-nostril',80,104,8);shape(g,'path',p+'-nostril-line',d='M 156 108 Q 180 84 204 108')
   if i==4:shape(g,'path',p+'-eyebrow',d='M 84 124 Q 144 84 204 124')
   if i==5:shape(g,'path',p+'-closed-mouth',d='M 84 104 Q 144 144 204 104')
  else:
   if i==0:shape(g,'circle',p+'-hollow-pupil','REGION',True,cx=144,cy=104,r=36)
   if i==1:shape(g,'ellipse',p+'-hollow-nostril','REGION',True,cx=144,cy=104,rx=44,ry=28)
   if i==2:mouth(g,p)
   if i==3:shape(g,'path',p+'-patch','REGION',True,d='M 64 104 C 64 72 88 48 120 48 C 144 48 152 58 176 48 C 208 48 224 76 224 104 C 224 136 208 160 176 160 C 152 160 144 146 120 160 C 88 160 64 136 64 104 Z')
   if i==4:
    shape(g,'rect',p+'-outer','REGION',True,x=44,y=28,width=200,height=152,rx=32);mark(g,p+'-inside',164,104,12)
   if i==5:
    shape(g,'rect',p+'-nested-outer','REGION',True,x=52,y=36,width=184,height=136,rx=32)
    shape(g,'rect',p+'-nested-inner','REGION',True,x=92,y=76,width=104,height=56,rx=20)
 return s
# Complete uppercase vector alphabet: diagnostic sheets have no font dependency.
GLYPHS.update({'K':['0,0 0,6','4,0 0,3 4,6'],'W':['0,0 1,6 2,3 3,6 4,0'],'X':['0,0 4,6','4,0 0,6'],'Y':['0,0 2,3 4,0','2,3 2,6'],'Z':['0,0 4,0 0,6 4,6']})
TITLES={
 'common-rules-v2':['STROKE OPEN  REGION CLOSED','REGION WHITE INSIDE','OPEN MOUTH COMPARTMENTS','CLEAR SEPARATION','READABLE WHITE CENTER','MARK ONLY IF BASIC PERMITS'],
 'basic-experimental-v2':['UNIFORM LINES','LOCAL MARK  NOT LARGE PATCH','PUPIL WITH WHITE AROUND','ICONIC NOSTRIL  NOT BLOB','LINE EYEBROW  NOT WEDGE','CLOSED LINE  OPEN CAVITY'],
 'advanced-v2':['CLEAR LINE HIERARCHY','HOLLOW PUPIL  NO SOLID MARK','HOLLOW NOSTRIL','OUTLINED EYEBROW','WHITE MOUTH AND ORGANS','SEPARATED DETAILS  NO HATCH']}
def diagnostic(kind):
 s=svg(1024,1536);label(s,'HUMAN ONLY  NEVER GENERATOR',48,22,3)
 label(s,kind.replace('-v2','').replace('-',' ').upper(),48,58,2.4)
 label(s,'ALLOWED IN CONTEXT',56,100,2.2);label(s,'VIOLATION',572,100,2.2)
 for row,title in enumerate(TITLES[kind]):
  y=128+row*224;label(s,title,48,y+8,2.5)
  for bad,x in [(False,264),(True,764)]:
   g=group(f'{kind}-{row}-'+('bad' if bad else 'good'));s.append(g);cy=y+126;p=f'{row}-{x}'
   g.set('data-diagnostic', 'violation' if bad else 'allowed-in-context')
   if kind=='common-rules-v2':
    if row==0:
     shape(g,'path',p+'-open',d=f'M {x-156} {cy} Q {x-120} {cy-32} {x-84} {cy}')
     if bad:shape(g,'path',p+'-broken','REGION',False,d=f'M {x+40} {cy-36} L {x-20} {cy-36} L {x-20} {cy+36} L {x+100} {cy+36} L {x+100} {cy-36} L {x+72} {cy-36}')
     else:shape(g,'rect',p+'-closed','REGION',True,x=x-20,y=cy-36,width=120,height=72,rx=12)
    if row==1:shape(g,'circle',p+'-region','REGION',True,cx=x,cy=cy,r=40,fill=INK if bad else 'none')
    if row==2:
     sub=group(p+'-mouth',f'translate({x-144} {cy-104}) scale(0.85)');g.append(sub);mouth(sub,p,bad=bad)
    if row==3:
     for j,cx in enumerate([x-42,x+42] if not bad else [x-18,x+18]):shape(g,'circle',p+f'-space-{j}','REGION',True,cx=cx,cy=cy,r=26)
    if row==4:shape(g,'circle',p+'-white','REGION',True,cx=x,cy=cy,r=40 if not bad else 5)
    if row==5:
     if not bad:mark(g,p+'-local',x,cy,12)
     else:
      for i in range(7):
       for j in range(3):mark(g,p+f'-cluster-{i}-{j}',x-60+i*20,cy-20+j*20,14)
   if kind=='basic-experimental-v2':
    if row==0:
     for j,dy in enumerate([-40,0,40]):shape(g,'path',p+f'-width-{j}',d=f'M {x-100} {cy+dy} L {x+100} {cy+dy}',stroke_width=[4,8,16][j] if bad else 8)
    if row==1:mark(g,p+'-mark',x,cy,64 if bad else 12)
    if row==2:
     shape(g,'ellipse',p+'-eye','REGION',True,cx=x,cy=cy,rx=72,ry=48,fill=INK if bad else 'none')
     if not bad:mark(g,p+'-pupil',x,cy,12)
    if row==3:
     if bad:shape(g,'path',p+'-blob','REGION',True,d=f'M {x-70} {cy} Q {x-20} {cy-48} {x+72} {cy-12} Q {x+96} {cy+24} {x-70} {cy} Z',fill=INK)
     else:mark(g,p+'-nostril',x,cy,10)
    if row==4:
     if bad:wedge(g,p+'-wedge',x,cy)
     else:shape(g,'path',p+'-brow',d=f'M {x-70} {cy+12} Q {x} {cy-28} {x+70} {cy+12}')
    if row==5:
     shape(g,'path',p+'-closed-mouth',d=f'M {x-170} {cy} Q {x-130} {cy+24} {x-90} {cy}')
     if bad:shape(g,'path',p+'-wrong-open',d=f'M {x+20} {cy} Q {x+80} {cy+24} {x+140} {cy}')
     else:shape(g,'ellipse',p+'-open-mouth','REGION',True,cx=x+80,cy=cy,rx=60,ry=36)
   if kind=='advanced-v2':
    if row==0:
     for j,dy in enumerate([-40,0,40]):shape(g,'path',p+f'-hierarchy-{j}',d=f'M {x-100} {cy+dy} L {x+100} {cy+dy}',stroke_width=8 if bad else [12,8,4][j])
    if row==1:shape(g,'circle',p+'-pupil','REGION',True,cx=x,cy=cy,r=36,fill=INK if bad else 'none')
    if row==2:shape(g,'ellipse',p+'-nostril','REGION',True,cx=x,cy=cy,rx=44,ry=28,fill=INK if bad else 'none')
    if row==3:wedge(g,p+'-eyebrow',x,cy,INK if bad else 'none')
    if row==4:
     sub=group(p+'-mouth',f'translate({x-144} {cy-104}) scale(0.85)');g.append(sub);mouth(sub,p,bad=bad)
    if row==5:
     for j in range(3 if not bad else 18):shape(g,'path',p+f'-detail-{j}',d=f'M {x-110+j*(60 if not bad else 12)} {cy-40} L {x-70+j*(60 if not bad else 12)} {cy+40}',stroke_width=4)
 return s
def build():
 p11=master('P11');p12=master('P12')
 assets={POS+'basic-strokes-marks-v2.svg':p11,POS+'basic-regions-v2.svg':p12,POS+'positive-basic-experimental-v2.svg':compose(p11,p12)}
 for kind in TITLES:assets[DIA+kind+'.svg']=diagnostic(kind)
 for rel,s in assets.items():write_svg(C/rel,s)
 entries=[]
 for rel in assets:
  root=assets[rel];diag=rel.startswith(DIA);parents=[POS+'basic-strokes-marks-v2.svg',POS+'basic-regions-v2.svg'] if 'positive-basic-' in rel else []
  purpose={'basic-strokes-marks-v2':'Uniform basic STROKE and optional compact non-colorable MARK; isolated pupil and nostril examples','basic-regions-v2':'Hollow colorable REGION, mouth compartments, protected ink island and nested boundaries','positive-basic-experimental-v2':'Combined basic C1 reference: uniform STROKE, limited optional MARK, hollow REGION'}
  entries.append({'path':rel,'variant':'human-only' if diag else 'basic','role':'human-diagnostic' if diag else 'positive-composite' if parents else 'positive-master','dimensions':[int(root.get('width')),int(root.get('height'))],'derived_from':parents,'function':purpose.get(Path(rel).stem,'Human-only allowed/violation examples for '+Path(rel).stem+'; NEVER generator input'),'provenance':'MAGENTA-CONTRACT-REVISION-DESIGN-001; deterministic explicit geometry; no AI','sha256':sha(C/rel)})
 jobs=[]
 for rel in [POS+'positive-basic-experimental-v2.svg',*[DIA+k+'.svg' for k in TITLES]]:
  png=rel.replace('.svg','.png');parent=next(e for e in entries if e['path']==rel)
  entries.append({**parent,'path':png,'role':'human-diagnostic' if rel.startswith(DIA) else 'positive-raster','derived_from':[rel],'sha256':sha(C/png) if (C/png).exists() else None})
  jobs.append({'source':rel,'target':png,'width':parent['dimensions'][0],'height':parent['dimensions'][1]})
 for ext in ['svg','png']:
  rel='assets/legacy-c0/positive-advanced.'+ext
  entries.append({'path':rel,'variant':'advanced','role':'legacy-positive','dimensions':[1024,1024],'derived_from':['experimental-1: positive/positive-advanced.'+ext],'function':'Advanced hollow regions and 12/8/4 hierarchy; previous teeth reservation preserved','provenance':'byte-exact copy of MAGENTA-REFERENCES-IMPLEMENTATION-001; no rebuild','sha256':sha(C/rel)})
 dump(C/'asset-catalog.json',{'version':'C1-experimental','new_assets':10,'legacy_assets_copied':2,'assets':entries})
 refs=[]
 for v,rel in [('basic',POS+'positive-basic-experimental-v2.png'),('advanced','assets/legacy-c0/positive-advanced.png')]:
  e=next(e for e in entries if e['path']==rel)
  refs.append({'variant':v,'path':rel,'role':'optional-positive-technical-reference','function':e['function'],'provenance':e['provenance'],'derived_from':e['derived_from'],'sha256':e['sha256'],'status':'experimental; generative efficacy not evaluated'})
 dump(C/'generator-index.json',{'version':'C1-experimental','automatic_loading':False,'diagnostics_permitted':False,'references':refs})
 dump(C/'render-jobs.json',jobs)
 page=['<!doctype html><meta charset="utf-8"><title>C1 experimental references</title><style>body{font:16px system-ui;margin:32px}img{max-width:100%;height:auto}section{border-bottom:1px solid #ddd;padding-bottom:24px}a{color:#70327c}</style><h1>C1 experimental references</h1><p>Not functionally approved. Positive references and human-only diagnostics are separated. No generative calls.</p>']
 for e in entries:
  page.append(f'<section><h2>{e["path"]}</h2><p>{e["role"]} · {e["variant"]}</p><img loading="lazy" src="{e["path"]}" alt="{e["function"]}"></section>')
 (C/'previews.html').write_text('\n'.join(page),encoding='utf-8')
 print('Built 6 SVG; catalog 10 new + 2 legacy. PNG export separate.')
if __name__=='__main__':build()
