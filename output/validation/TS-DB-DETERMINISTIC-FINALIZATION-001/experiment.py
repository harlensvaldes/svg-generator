from pathlib import Path
import sys, json, hashlib, io, platform, importlib.metadata
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from svg_generator.engine import convert_image
from svg_generator.image import magenta_ink_mask
from svg_generator.models import TraceOptions

HERE = Path(__file__).resolve().parent
CAMPAIGN = ROOT / 'output/validation/TS-DB-INTEGRATED-PRODUCTION-TEST-001'
sha = lambda b: hashlib.sha256(b).hexdigest()
opts = TraceOptions(layer='strokes', ink_mode='magenta')
cases = json.loads((CAMPAIGN/'campaign-results.json').read_text(encoding='utf-8'))['cases']

def png(a):
    b=io.BytesIO(); Image.fromarray(a).save(b, format='PNG', optimize=False); return b.getvalue()

def normalize(a, m):
    # Estimate magenta coverage from both chromatic differences. This is a
    # palette experiment, not a reconstruction of unknown source coverage.
    s=a.astype(np.int16); strength=np.maximum(0,np.minimum(s[:,:,0]-s[:,:,1],s[:,:,2]-s[:,:,1]))
    # Only a one-pixel neighborhood of selected ink may retain weak AA.
    near=ndi.binary_dilation(m, iterations=1)
    strength=np.where(m,np.maximum(strength,20),np.where(near,np.minimum(strength,19),0))
    strength=np.where(strength>=180,255,strength).astype(np.uint8)
    out=np.full_like(a,255); out[:,:,1]=255-strength
    return out

def measure(a):
    colors,counts=np.unique(a.reshape(-1,3),axis=0,return_counts=True)
    ix=np.argsort(counts)[-8:][::-1]
    return {'distinct':len(colors),'exact_white':int(np.all(a==255,axis=2).sum()),'exact_magenta':int(np.all(a==[255,0,255],axis=2).sum()),'dominant':[[colors[i].tolist(),int(counts[i])] for i in ix]}

def components(m):
    # Foreground 8-connected and background 4-connected; excludes exterior.
    _,fg=ndi.label(m,structure=np.ones((3,3))); labels,bg=ndi.label(~m,structure=ndi.generate_binary_structure(2,1))
    boundary=np.unique(np.concatenate([labels[0],labels[-1],labels[:,0],labels[:,-1]])); boundary=boundary[boundary!=0]
    return {'foreground_8':int(fg),'closed_background_4':int(bg-len(boundary))}

def trace(data):
    masks=[]; res=convert_image(data,opts,_diagnostic=lambda m:masks.append(m.copy()))
    return masks[0].astype(bool),res.svg.encode('utf-8'),res.report

results=[]; thumbs=[]
for case in cases:
    for i,c in enumerate(case['candidates'],1):
        name=f"{case['id']}-{i:02}"; src=CAMPAIGN/c['original']; raw=src.read_bytes(); a=np.asarray(Image.open(io.BytesIO(raw)).convert('RGB'))
        before,svg_before,_=trace(raw)
        out=normalize(a,before); encoded=png(out); after,svg_after,_=trace(encoded)
        direct=magenta_ink_mask(out,np.full(out.shape[:2],255,dtype=np.uint8))
        repeat=png(normalize(a,before))
        folder=HERE/name; folder.mkdir(exist_ok=True)
        (folder/'normalized.png').write_bytes(encoded); (folder/'before.svg').write_bytes(svg_before); (folder/'after.svg').write_bytes(svg_after)
        delta=before^after
        Image.fromarray(np.where(delta,0,255).astype('uint8')).save(folder/'mask-difference.png')
        row={'id':name,'source':str(src.relative_to(ROOT)).replace('\\','/'),'source_sha256':sha(raw),'original_unchanged':sha(src.read_bytes())==sha(raw),'size':[a.shape[1],a.shape[0]],'before_color':measure(a),'after_color':measure(out),'ink_before':int(before.sum()),'ink_after':int(after.sum()),'mask_xor':int(delta.sum()),'direct_mask_xor':int((before^direct).sum()),'before_components':components(before),'after_components':components(after),'svg_before_sha256':sha(svg_before),'svg_after_sha256':sha(svg_after),'svg_identical':svg_before==svg_after,'normalized_sha256':sha(encoded),'repeat_sha256':sha(repeat),'repeat_identical':encoded==repeat,'historical_notes':c.get('notes','')}
        results.append(row)
        orig=Image.fromarray(a); orig.thumbnail((250,250)); norm=Image.fromarray(out); norm.thumbnail((250,250))
        thumbs.append((name,orig.copy(),norm.copy(),row))
        print(name, 'xor',row['mask_xor'],'svg',row['svg_identical'],flush=True)
        if case['id']=='P06':
            canvas=np.full((1680,945,3),255,np.uint8); canvas[4:1676,2:943]=a
            data=png(canvas); (HERE/'P06-padding.png').write_bytes(data); maskpad,svgpad,_=trace(data)
            expected=np.zeros((1680,945),bool); expected[4:1676,2:943]=before
            row['padding']={'file':'P06-padding.png','source_region_pixels_identical':bool(np.array_equal(canvas[4:1676,2:943],a)),'white_padding':bool(np.all(canvas[~np.pad(np.ones(a.shape[:2],bool),((4,4),(2,2)))]==255)),'translation_xy':[2,4],'ratio_exact':945*16==1680*9,'mask_xor':int((maskpad^expected).sum()),'sha256':sha(data),'repeat_identical':data==png(canvas)}

version={p:importlib.metadata.version(p) for p in ['Pillow','numpy','scipy','scikit-image']}
(HERE/'results.json').write_text(json.dumps({'method':'experimental; thresholds are not a production contract','versions':version,'python':sys.version,'platform':platform.platform(),'cases':results},indent=2,ensure_ascii=False),encoding='utf-8')
html=['<!doctype html><meta charset="utf-8"><title>Comparación determinista</title><style>body{font:15px sans-serif;max-width:1100px;margin:auto}section{border-bottom:1px solid #ccc;padding:12px}img{width:30%;max-width:300px;vertical-align:middle}p{line-height:1.5}</style><h1>Comparación experimental</h1><p>Original, derivado y diferencia de máscara de extracción. Blanco en diferencia = sin diferencias. Comparar a tamaño original y revisar las regiones críticas; no es una certificación.</p>']
for name,orig,norm,row in thumbs:
    html.append(f'<section><h2>{name}</h2><p>Original / normalizado / diferencia máscara · XOR {row["mask_xor"]} · SVG idéntico: {row["svg_identical"]}</p><img src="../TS-DB-INTEGRATED-PRODUCTION-TEST-001/{row["source"].split("TS-DB-INTEGRATED-PRODUCTION-TEST-001/")[1]}"><img src="{name}/normalized.png"><img src="{name}/mask-difference.png"></section>')
html.append('</html>'); (HERE/'gallery.html').write_text('\n'.join(html),encoding='utf-8')
