"""Deterministic experimental SVG library. Python standard library only.
Run: python build.py [--export] [--browser PATH]
Chrome/Chromium is required only for optional PNG export; never downloaded.
"""
import argparse
import copy
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)
INK = '#FF00FF'


def node(tag, **attrs):
    return ET.Element('{'+NS+'}'+tag, {k.replace('_', '-'): str(v) for k,v in attrs.items()})


def svg(w, h):
    e = node('svg', width=w, height=h, viewBox=f'0 0 {w} {h}')
    e.append(node('rect', id='background', x=0, y=0, width=w, height=h, fill='#FFFFFF'))
    return e


def group(id, transform=None):
    e = node('g', id=id, fill='none', stroke=INK, stroke_width=8,
             stroke_linecap='round', stroke_linejoin='round', opacity=1)
    if transform: e.set('transform', transform)
    return e


def add(g, tag, id, closed=True, **attrs):
    e = node(tag, id=id, **attrs)
    e.set('data-topology', 'closed' if closed else 'intentional-open')
    g.append(e)
    return e


def hollow():
    s = svg(1024,512)
    origins=[(48,32),(368,32),(688,32),(48,272),(368,272),(688,272)]
    for i,(x,y) in enumerate(origins):
        g=group('motif-'+str(i+1),f'translate({x} {y})');s.append(g)
        if i==0: add(g,'circle','pupil',cx=144,cy=104,r=36)
        if i==1: add(g,'ellipse','nostril',cx=144,cy=104,rx=44,ry=28,transform='rotate(20 144 104)')
        if i==2:
            add(g,'path','eyebrow',d='M 64 88 Q 144 56 224 88 A 24 24 0 0 1 224 136 Q 144 104 64 136 A 24 24 0 0 1 64 88 Z')
        if i==3:
            add(g,'rect','mouth-cavity',x=28,y=24,width=232,height=160,rx=40)
            # The top and bottom bases already belong to the outer contour.
            # Draw no duplicate shared edge; the union closes each compartment.
            t=add(g,'path','tooth-left',closed=False,d='M 84 24 L 104 56 L 124 24')
            t.set('data-topology','shared-boundary');t.set('data-shared-with','mouth-cavity')
            t=add(g,'path','tooth-right',closed=False,d='M 164 24 L 184 56 L 204 24')
            t.set('data-topology','shared-boundary');t.set('data-shared-with','mouth-cavity')
            t=add(g,'path','tongue',closed=False,d='M 112 184 Q 112 144 144 144 Q 176 144 176 184')
            t.set('data-topology','shared-boundary');t.set('data-shared-with','mouth-cavity')
        if i==4:
            add(g,'path','dark-region-outline',d='M 64 104 C 64 72 88 48 120 48 C 144 48 152 58 176 48 C 208 48 224 76 224 104 C 224 136 208 160 176 160 C 152 160 144 146 120 160 C 88 160 64 136 64 104 Z')
        if i==5:
            add(g,'rect','closed-outer',x=52,y=36,width=184,height=136,rx=32)
            add(g,'rect','closed-inner',x=92,y=76,width=104,height=56,rx=20)
    return s


def strokes(advanced=False):
    s=svg(1024,512);g=group('stroke-geometry');s.append(g)
    outer,struct,detail=(12,8,4) if advanced else (8,8,8)
    add(g,'rect','outer-contour',x=76,y=100,width=360,height=312,rx=44,stroke_width=outer)
    # Asymmetric placement avoids suggesting two eyes over a mouth.
    add(g,'path','structure-left',False,d='M 156 164 A 72 72 0 0 1 156 244',stroke_width=struct)
    add(g,'path','structure-right',False,d='M 356 252 A 72 72 0 0 1 356 332',stroke_width=struct)
    add(g,'ellipse','inner-oval',cx=256,cy=268,rx=36,ry=52,stroke_width=detail)
    if advanced:
        add(g,'path','detail-left',False,d='M 144 348 Q 180 372 216 348',stroke_width=detail)
        add(g,'path','detail-right',False,d='M 300 160 Q 324 184 348 160',stroke_width=detail)
    add(g,'path','line-horizontal',False,d='M 632 124 L 872 124',stroke_width=outer)
    dx=120*math.cos(math.radians(10));dy=120*math.sin(math.radians(10))
    add(g,'path','line-diagonal',False,d=f'M {752-dx:.9f} {220-dy:.9f} L {752+dx:.9f} {220+dy:.9f}',stroke_width=struct)
    radius=720/math.pi;half=radius/2
    add(g,'path','line-curved',False,d=f'M {752-half:.9f} 308 A {radius:.9f} {radius:.9f} 0 0 1 {752+half:.9f} 308',stroke_width=detail)
    for n,x in enumerate((652,752,852)):
        add(g,'circle','small-loop-'+str(n+1),cx=x,cy=408,r=20,stroke_width=detail)
    return s


# Vector lettering for the human-only sheet: no font file or system font.
GLYPHS={
 'A':['0,6 2,0 4,6','1,4 3,4'],'B':['0,6 0,0 3,0 4,1 4,2 3,3 0,3','3,3 4,4 4,5 3,6 0,6'],
 'C':['4,0 0,0 0,6 4,6'],'D':['0,6 0,0 2,0 4,2 4,4 2,6 0,6'],
 'E':['4,0 0,0 0,6 4,6','0,3 3,3'],'F':['0,6 0,0 4,0','0,3 3,3'],
 'G':['4,0 0,0 0,6 4,6 4,3 2,3'],'H':['0,0 0,6','4,0 4,6','0,3 4,3'],
 'I':['0,0 4,0','2,0 2,6','0,6 4,6'],'J':['4,0 4,6 0,6 0,4'],
 'L':['0,0 0,6 4,6'],'M':['0,6 0,0 2,3 4,0 4,6'],'N':['0,6 0,0 4,6 4,0'],
 'O':['0,0 4,0 4,6 0,6 0,0'],'P':['0,6 0,0 4,0 4,3 0,3'],
 'R':['0,6 0,0 4,0 4,3 0,3','2,3 4,6'],'S':['4,0 0,0 0,3 4,3 4,6 0,6'],
 'T':['0,0 4,0','2,0 2,6'],'U':['0,0 0,6 4,6 4,0'],'V':['0,0 2,6 4,0']}


def label(parent,text,x,y,scale=3):
    g=group('label-'+text.replace(' ','-').lower(),f'translate({x} {y}) scale({scale})')
    g.set('stroke-width','0.65');parent.append(g)
    for i,char in enumerate(text):
        for line in GLYPHS.get(char,[]):
            pts=[]
            for p in line.split():
                a,b=map(float,p.split(','));pts.append(f'{a+i*6},{b}')
            g.append(node('polyline',points=' '.join(pts)))


def diagnostic():
    s=svg(1024,1024)
    label(s,'SOLO USO HUMANO  NO GENERADOR',48,32,3)
    label(s,'CORRECTO',310,100,3);label(s,'INCORRECTO',680,100,3)
    for title,y in zip(['HUECO','CEJA','BOCA','CIERRE','GROSOR','ESPACIO'],[180,316,452,588,724,860]):
        label(s,title,48,y-8,2.5)
        g=group('diagnostic-'+title.lower());s.append(g)
        if title=='HUECO':
            add(g,'circle','good-ring',cx=400,cy=y,r=28)
            add(g,'circle','bad-disc',cx=800,cy=y,r=28,fill=INK)
        if title=='CEJA':
            for x,bad in [(400,False),(800,True)]:
                add(g,'path',('bad' if bad else 'good')+'-eyebrow',d=f'M {x-64} {y-12} Q {x} {y-44} {x+64} {y-12} A 16 16 0 0 1 {x+64} {y+20} Q {x} {y-12} {x-64} {y+20} A 16 16 0 0 1 {x-64} {y-12} Z',fill=INK if bad else 'none')
        if title=='BOCA':
            for x,bad in [(400,False),(800,True)]:
                add(g,'rect',('bad' if bad else 'good')+'-cavity',x=x-80,y=y-40,width=160,height=80,rx=24,fill=INK if bad else 'none')
            add(g,'path','good-inner-tongue',False,d=f'M 372 {y+40} Q 372 {y+4} 400 {y+4} Q 428 {y+4} 428 {y+40}')
        if title=='CIERRE':
            add(g,'rect','good-closure',x=340,y=y-32,width=120,height=64,rx=12)
            add(g,'path','bad-gap',False,d=f'M 780 {y-32} L 740 {y-32} L 740 {y+32} L 860 {y+32} L 860 {y-32} L 812 {y-32}')
        if title=='GROSOR':
            for i,dy in enumerate([-28,0,28]):
                add(g,'path','good-width-'+str(i),False,d=f'M 340 {y+dy} L 460 {y+dy}',stroke_width=8)
                add(g,'path','bad-width-'+str(i),False,d=f'M 740 {y+dy} L 860 {y+dy}',stroke_width=[4,8,16][i])
        if title=='ESPACIO':
            for i,x in enumerate([362,438]):add(g,'circle','good-space-'+str(i),cx=x,cy=y,r=22)
            for i,x in enumerate([782,818]):add(g,'circle','bad-space-'+str(i),cx=x,cy=y,r=22)
    return s


def compose(first,second):
    s=svg(1024,1024)
    for name,part,y in [('hollow-module',first,0),('variant-module',second,512)]:
        g=node('g',id=name,transform=f'translate(0 {y})')
        for e in list(part)[1:]:g.append(copy.deepcopy(e))
        s.append(g)
    return s


def write_svg(path,s):
    path.parent.mkdir(parents=True,exist_ok=True)
    ET.indent(s,space='  ')
    path.write_bytes(ET.tostring(s,encoding='utf-8',xml_declaration=True)+b'\n')


def browser_path(explicit):
    if explicit:return Path(explicit).resolve()
    for name in ['chromium','chromium-browser','google-chrome','chrome','chrome.exe']:
        p=shutil.which(name)
        if p:return Path(p)
    for var,tail in [('PROGRAMFILES','Google/Chrome/Application/chrome.exe'),('PROGRAMFILES(X86)','Google/Chrome/Application/chrome.exe'),('LOCALAPPDATA','Google/Chrome/Application/chrome.exe')]:
        p=Path(os.environ.get(var,''))/tail
        if p.is_file():return p
    raise SystemExit('Chrome/Chromium not found; supply --browser. No downloads performed.')


def export(browser):
    if os.name=='nt':
        env=dict(os.environ);env['TS_REFERENCE_BROWSER']=str(browser)
        version=subprocess.check_output(['powershell','-NoProfile','-Command','(Get-Item -LiteralPath $env:TS_REFERENCE_BROWSER).VersionInfo.ProductVersion'],env=env,text=True).strip()
    else:version=subprocess.check_output([str(browser),'--version'],text=True).strip()
    logs=[]
    for rel in ['positive/positive-basic','positive/positive-advanced','diagnostic/violations-human-only']:
        source=ROOT/(rel+'.svg');target=ROOT/(rel+'.png')
        with tempfile.TemporaryDirectory(prefix='magenta-reference-render-') as tmp:
            flags=['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--disable-crash-reporter','--hide-scrollbars','--force-device-scale-factor=1','--default-background-color=ffffffff','--window-size=1024,1024']
            cmd=[str(browser),*flags,'--user-data-dir='+tmp,'--screenshot='+str(target),source.as_uri()]
            run=subprocess.run(cmd,capture_output=True,timeout=45,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            stderr=run.stderr.decode(errors='replace').replace(str(ROOT),'<package>').replace(tmp,'<temporary-profile>')
            # Keep evidence portable, not an absolute machine location.
            logs.append(dict(source=rel+'.svg',target=rel+'.png',returncode=run.returncode,stderr=stderr))
            if run.returncode or not target.exists():raise RuntimeError('Rasterization failed: '+json.dumps(logs[-1]))
    evidence=ROOT/'evidence';evidence.mkdir(exist_ok=True)
    (evidence/'rasterizer.json').write_text(json.dumps(dict(browser_family='Chrome/Chromium',version=version,flags=flags,scale=1,viewport=[1024,1024],network_resources='none; local SVG only',font_resources='none; diagnostic labels are vector strokes',runs=logs),indent=2)+'\n',encoding='utf-8')


def build():
    h=hollow();b=strokes();a=strokes(True)
    assets={'positive/hollow-regions.svg':h,'positive/basic-strokes.svg':b,'positive/advanced-strokes.svg':a,'diagnostic/violations-human-only.svg':diagnostic(),'positive/positive-basic.svg':compose(h,b),'positive/positive-advanced.svg':compose(h,a)}
    for rel,s in assets.items():write_svg(ROOT/rel,s)
    catalog=[]
    for rel in assets:
        diag=rel.startswith('diagnostic/');stem=Path(rel).stem
        variant='advanced' if 'advanced' in stem else 'basic' if 'basic' in stem else 'common'
        parents=['positive/hollow-regions.svg','positive/'+variant+'-strokes.svg'] if stem.startswith('positive-') else []
        purpose={'hollow-regions':'White-centered pupils, nostrils, eyebrows, cavity, dark regions and nested closures','basic-strokes':'Uniform 8-unit strokes and separated essential details','advanced-strokes':'12/8/4 stroke hierarchy and separated internal details','violations-human-only':'Human-only comparison of correct and incorrect graphic rules','positive-basic':'Common hollow geometry plus basic uniform strokes','positive-advanced':'Common hollow geometry plus advanced width hierarchy'}[stem]
        catalog.append(dict(path=rel,role='human-diagnostic' if diag else 'positive-composite' if parents else 'positive-master',variant=variant,derived_from=parents,function=purpose,provenance={'design':'MAGENTA-REFERENCES-DESIGN-001','construction':'build.py','method':'explicit SVG geometry; no AI'}))
    for rel in ['positive/positive-basic.png','positive/positive-advanced.png','diagnostic/violations-human-only.png']:
        catalog.append(dict(path=rel,role='human-diagnostic' if rel.startswith('diagnostic/') else 'positive-raster',variant='advanced' if 'advanced' in rel else 'basic' if 'basic' in rel else 'common',derived_from=[rel.replace('.png','.svg')],function='Raster export of '+Path(rel).stem,provenance={'construction':'build.py --export','rasterizer_record':'evidence/rasterizer.json'}))
    (ROOT/'asset-catalog.json').write_text(json.dumps(dict(version='experimental-1',assets=catalog),indent=2)+'\n')
    (ROOT/'generator-index.json').write_text(json.dumps(dict(version='experimental-1',status='not yet integrated; A/B not run',references=[dict(variant=v,path='positive/positive-'+v+'.png',svg_alternative='positive/positive-'+v+'.svg',role='positive-technical-reference',derived_from=['positive/hollow-regions.svg','positive/'+v+'-strokes.svg']) for v in ['basic','advanced']]),indent=2)+'\n')
    rows=[]
    for rel in list(assets)+['positive/positive-basic.png','positive/positive-advanced.png','diagnostic/violations-human-only.png']:
        rows.append(f'<section><h2>{rel}</h2><a href="{rel}"><img src="{rel}" alt="{rel}"></a></section>')
    (ROOT/'previews.html').write_text('<!doctype html><html lang="es"><meta charset="utf-8"><title>Referencias experimentales — vista completa</title><style>body{font:16px sans-serif;margin:24px;background:white;color:#222}img{display:block;width:1024px;height:auto;max-width:none}section{margin-bottom:48px}h2{font-size:18px}</style><h1>Previsualizaciones completas</h1><p>Diagnóstico exclusivo para humanos. No cargar esta página en contextos generativos.</p>'+''.join(rows)+'</html>',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--export',action='store_true');parser.add_argument('--browser')
    args=parser.parse_args();build()
    if args.export:export(browser_path(args.browser))
    print('6 SVG built; '+('3 PNG exported.' if args.export else 'export not requested.'))
