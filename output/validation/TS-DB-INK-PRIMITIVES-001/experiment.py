"""Deterministic fixtures and observations; extraction/segmentation are existing code."""
import sys, json, hashlib, csv, io, time
from pathlib import Path
from dataclasses import asdict
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
O=Path(__file__).resolve().parent
ROOT=O.parents[2]
sys.path.insert(0,str(ROOT))
from svg_generator import TraceOptions, convert_image
from svg_generator.tracing import _graph
from svg_generator.flat_color_regions import build_regions, RegionOptions
from svg_generator.image import prepare_image
def dump(p,v): p.write_text(json.dumps(v,indent=2,ensure_ascii=True)+'\n',encoding='utf-8')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def snapshot():
    paths=[]
    for name in ['svg_generator','studio','tests','.agents','.codex','output/baselines','output/imagegen','output/validation']:
        d=ROOT/name
        if d.exists(): paths.extend(p for p in d.rglob('*') if p.is_file() and O not in p.parents and '__pycache__' not in p.parts)
    return {p.relative_to(ROOT).as_posix():sha(p) for p in sorted(set(paths))}
def maskpng(p,m): Image.fromarray(np.where(m,0,255).astype('uint8')).save(p)
def matrix(): return json.loads((O/'matrix.json').read_text())
def prepare():
    assert not (O/'matrix.json').exists()
    dump(O/'protected-before.json',snapshot())
    names=['circulo hueco','circulo solido','punto','elipse solida','ceja trazo','ceja superficie','fosa hueca','fosa solida','boca cavidad hueca','boca trazo']
    rows=[]
    for n,name in enumerate(names,1):
      for w in [2,4]:
       for level in range(4):
        ratio=([.25,.5,1,2] if n==3 else [2,4,8,16])[level]; d=w*ratio
        for enclosed in [False,True]:
         cid=f'MP-{n:03d}-w{w}-s{level+1}-'+('inside' if enclosed else 'alone')
         rows.append(dict(id=cid,primitive=f'MP-{n:03d}',name=name,w=w,level=level+1,ratio=ratio,d=d,enclosed=enclosed))
    dump(O/'matrix.json',rows)
    opts=json.loads((ROOT/'output/validation/TS-DB-EXTRACTION-001/configuration.json').read_text())['options']
    assert asdict(TraceOptions(ink_mode='magenta'))==opts
    dump(O/'configuration.json',{'options':opts,'canvas':[256,256],'engine_files':{p.relative_to(ROOT).as_posix():sha(p) for p in (ROOT/'svg_generator').glob('*.py')},'date':'2026-12-01','segmentation':'build_regions / RegionOptions() existing working-tree code; no barriers'})
    (O/'MATRIX-BEFORE-EXECUTION.md').write_text('''# INK-PRIMITIVES-TEST-001 — matriz previa

160 casos = 10 primitivas × 2 grosores (w=2,4 px) × 4 tamaños × 2 contextos.
SVG 256×256, blanco #FFFFFF, tinta #FF00FF. Coordenadas centradas en (128,128).
Exterior opcional: círculo radio 108 y grosor w, sin contacto con el rasgo.
d/w=2,4,8,16 excepto punto d/w=0.25,0.5,1,2 (d=0.5 a 8 px).
MP-001/002: diámetro d de línea central/círculo sólido. MP-003: diámetro d.
MP-004: elipse 2d×d. MP-005: curva cuadrática de ancho 2d y flecha d/4, grosor w.
MP-006: superficie curva de ancho 2d y altura d/2; extremos afinados.
MP-007/008: fosa elíptica d×0.6d hueca/sólida. MP-009: cavidad elíptica 2d×d sin relleno.
MP-010: curva cuadrática de ancho 2d y flecha d/4, grosor w (convexidad inversa a ceja).
Las cavidades huecas usan fill=none, grosor w y extremos/uniones redondos.

Diseño fijado antes de rasterizar/procesar. Cada SVG se rasteriza mediante canvas del navegador
a 256×256, escala 1, fondo blanco y antialias nativo (los bordes pueden no ser magenta exacto).
Extracción: configuración completa idéntica a SKETCH-EXTRACTION-BASELINE-001.
Dos extracciones por caso para comprobar máscara y SVG; errores se conservan, no se corrigen.
Segmentación existente sobre original y copia cromática magenta del SVG extraído.
Se conserva el SVG negro original; la copia solo permite medir la geometría con el segmentador magenta.
No se confunde esto con una ruta de coloreado del SVG negro soportada en producción.

Métricas descriptivas, sin umbrales de aceptación nuevos: IoU y recall de tinta en recorte central
[56,56,200,200), componentes 8 y huecos del complemento con vecindad 4, paths finales del rasgo,
nodos/grados del grafo bruto existente, regiones/áreas/píxeles protegidos/editables.
Comparación de máscara extraída mediante prepare_image de la copia magenta; mismo detector cromático.
Regiones: IDs/áreas y mapas completos, antes/después, sin barreras manuales.
Clasificación geométrica observacional: ausente, punto, línea, ramificado, contorno o múltiple;
no se atribuye semántica facial al motor. Inspección visual mediante tableros por primitiva y recortes.
Limitaciones: raster a una resolución, sin contacto/solapamiento entre primitivas y exterior,
sin inferencia generativa, sin VideoScribe; animación solo inferida de paths y orden.
''',encoding='utf-8')
    for e in rows:
        f=O/e['id']; f.mkdir(); n=int(e['primitive'][-3:]); d=e['d']; w=e['w']
        attrs=f'fill="none" stroke="#FF00FF" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'
        if n in [1,2,3]: shape=f'<circle cx="128" cy="128" r="{d/2}" '+(attrs if n==1 else 'fill="#FF00FF"')+'/>'
        elif n in [4,7,8,9]:
            rx=d if n in [4,9] else d/2; ry=d/2 if n in [4,9] else .3*d
            shape=f'<ellipse cx="128" cy="128" rx="{rx}" ry="{ry}" '+(attrs if n in [7,9] else 'fill="#FF00FF"')+'/>'
        elif n in [5,10]:
            sign=-1 if n==5 else 1
            shape=f'<path d="M {128-d} 128 Q 128 {128+sign*d/2} {128+d} 128" {attrs}/>'
        else: shape=f'<path d="M {128-d} 128 Q 128 {128-d} {128+d} 128 Q 128 {128-d/2} {128-d} 128 Z" fill="#FF00FF"/>'
        outer=f'<circle cx="128" cy="128" r="108" {attrs}/>' if e['enclosed'] else ''
        (f/'original.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><rect width="256" height="256" fill="#FFFFFF"/>{outer}{shape}</svg>',encoding='utf-8')
    print('MATRIX FROZEN',len(rows))
def extract():
    opts=TraceOptions(**json.loads((O/'configuration.json').read_text())['options'])
    for e in matrix():
      f=O/e['id']; raw=(f/'original.png').read_bytes(); masks=[]; svgs=[]; outcomes=[]
      for run in [1,2]:
        diag=[]; start=time.perf_counter()
        try:
          r=convert_image(raw,opts,_diagnostic=lambda m:diag.append(m.copy()))
          svg=r.svg; svgs.append(svg); dump(f/f'engine-report-{run}.json',r.report)
          if run==1:
            (f/'strokes.svg').write_text(svg,encoding='utf-8')
            (f/'strokes-magenta-diagnostic.svg').write_text(svg.replace('#000000','#FF00FF'),encoding='utf-8')
            dump(f/'strokes.json',[{'points':s.points,'width':s.width,'length':s.length} for s in r.strokes])
          outcomes.append({'run':run,'status':'OK','seconds':time.perf_counter()-start})
        except Exception as ex: outcomes.append({'run':run,'status':'ERROR','type':type(ex).__name__,'error':str(ex)})
        if diag:
          masks.append(diag[0]);
          if run==1:
            m=diag[0]; np.save(f/'ink-mask.npy',m); maskpng(f/'ink-mask.png',m)
            graph=_graph(m); sk=np.zeros_like(m)
            for y,x in graph: sk[y,x]=True
            maskpng(f/'raw-skeleton.png',sk)
            degrees=[len(v) for (y,x),v in graph.items() if 56<=x<200 and 56<=y<200]
            dump(f/'raw-graph.json',{'feature_vertices':len(degrees),'degree_histogram':{str(k):degrees.count(k) for k in sorted(set(degrees))},'stage':'raw existing _graph before pruning/junction collapse'})
      dump(f/'execution.json',{'runs':outcomes,'repeat_mask':len(masks)==2 and np.array_equal(*masks),'repeat_svg':len(svgs)==2 and svgs[0]==svgs[1]})
    print('EXTRACTION FINISHED',len(matrix()))
def topology(m):
    return {'pixels':int(m.sum()),'components8':int(ndi.label(m,np.ones((3,3)))[1]),'holes4':int(ndi.label(ndi.binary_fill_holes(m)&~m)[1])}
def segment(raw,f,prefix):
    try: r=build_regions(raw,RegionOptions())
    except Exception as ex:
        dump(f/(prefix+'-regions.json'),{'error':str(ex)}); return {'regions':[],'error':str(ex)}
    for name in ['labels','topology_labels','protected','editable']: np.save(f/(prefix+'-'+name+'.npy'),getattr(r,name))
    maskpng(f/(prefix+'-protected.png'),r.protected); maskpng(f/(prefix+'-editable.png'),r.editable)
    im=np.full((256,256,3),255,dtype='uint8'); im[r.protected]=[255,0,255]
    for i,region in enumerate(r.regions,1): im[r.labels==i]=[(47*i)%200+30,(89*i)%200+30,(131*i)%200+30]
    Image.fromarray(im).save(f/(prefix+'-regions.png'))
    data={'regions':[asdict(v) for v in r.regions],'protected_pixels':int(r.protected.sum()),'editable_pixels':int(r.editable.sum()),'segmentation_hash':r.segmentation_hash}
    dump(f/(prefix+'-regions.json'),data); return data
def analyze():
    rows=[]
    for e in matrix():
      f=O/e['id']; a=np.load(f/'ink-mask.npy'); a=a[56:200,56:200]
      orig=segment((f/'original.png').read_bytes(),f,'original')
      row={**e,'input':topology(a),'original_region_count':len(orig['regions'])}
      if (f/'strokes-preview.png').exists():
        raw=(f/'strokes-magenta-diagnostic.png').read_bytes(); b=prepare_image(raw,TraceOptions(ink_mode='magenta')).mask[56:200,56:200]
        aft=segment(raw,f,'extracted'); row.update(output=topology(b),extracted_region_count=len(aft['regions']),iou=float((a&b).sum()/max(1,(a|b).sum())),recall=float((a&b).sum()/max(1,a.sum())),protected_original=orig.get('protected_pixels'),protected_extracted=aft.get('protected_pixels'),lost_original_ink=int((a&~b).sum()))
        strokes=json.loads((f/'strokes.json').read_text()); feat=[s for s in strokes if all(56<=x<200 and 56<=y<200 for x,y in s['points'])]
        row['feature_paths']=len(feat); row['feature_lengths']=[s['length'] for s in feat]; row['feature_widths']=[s['width'] for s in feat]
        if not b.any(): cls='ausente'
        elif row['output']['holes4']: cls='contorno'
        elif feat and max(s['length'] for s in feat)<=1.5: cls='punto/capsula casi puntual'
        elif len(feat)==1: cls='linea'
        else: cls='linea dividida en perfiles'
        row['representation']=cls
      else: row['representation']='extraccion fallida'
      rows.append(row)
      ims=[Image.open(f/'original.png').convert('RGB'),Image.open(f/'ink-mask.png').convert('RGB')]
      ims.append(Image.open(f/'strokes-preview.png').convert('RGB') if (f/'strokes-preview.png').exists() else Image.new('RGB',(256,256),'#eeeeee'))
      for p in ['original-regions.png','extracted-regions.png']:
        ims.append(Image.open(f/p).convert('RGB') if (f/p).exists() else Image.new('RGB',(256,256),'#eeeeee'))
      board=Image.new('RGB',(1280,280),'white'); draw=ImageDraw.Draw(board)
      for i,(im,label) in enumerate(zip(ims,['original','mascara real','SVG negro','regiones original','regiones SVG (magenta)'])):
        board.paste(im,(i*256,24)); draw.text((i*256+3,4),label,fill='black')
      board.save(f/'comparison.png')
    dump(O/'results.json',rows)
    fields=['id','primitive','w','ratio','d','enclosed','representation','feature_paths','iou','recall','original_region_count','extracted_region_count','lost_original_ink']
    with (O/'metrics.csv').open('w',newline='',encoding='utf-8') as out:
      w=csv.DictWriter(out,fields,extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    for n in range(1,11):
      selected=[r for r in rows if r['primitive']==f'MP-{n:03d}']
      board=Image.new('RGB',(1280,16*180),'white'); draw=ImageDraw.Draw(board)
      for i,r in enumerate(selected):
        f=O/r['id']; draw.text((3,i*180+2),r['id']+' '+r['representation'],fill='black')
        for j,p in enumerate(['original.png','ink-mask.png','strokes-preview.png','original-regions.png','extracted-regions.png']):
          if (f/p).exists():
            im=Image.open(f/p).convert('RGB').crop((48,48,208,208)); board.paste(im,(j*256+48,i*180+20))
      board.save(O/f'MP-{n:03d}-board.png')
    print('ANALYSIS',len(rows),'preview',sum('output' in r for r in rows))
if __name__=='__main__': {'prepare':prepare,'extract':extract,'analyze':analyze}[sys.argv[1]]()
