"""Experimental local-width coverage fit; intentionally not production code."""
import sys, json
from pathlib import Path
from dataclasses import replace
import numpy as np
from scipy.spatial import cKDTree
from scipy import ndimage as ndi
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parents[2]))
from svg_generator import TraceOptions, convert_image
from svg_generator.image import prepare_image
from svg_generator.models import Stroke
from svg_generator.svg import serialize
from svg_generator.color_regions import _color_selection
data=(out/'source.png').read_bytes(); options=TraceOptions(ink_mode='magenta',stroke_color='#000000')
p=prepare_image(data,options)
p=replace(p,gray=np.where(p.mask,0,255).astype('float32'),ink_luminance=0)
r=convert_image(data,options,_prepared=p)
samples=[]; intervals=[]
for s in r.strokes:
    points=np.array(s.points); part=[]
    for a,b in zip(points[:-1],points[1:]):
        n=max(1,int(np.ceil(np.linalg.norm(b-a)/0.5)))
        part.extend(a+(b-a)*t/n for t in range(n))
    part.append(points[-1]); begin=len(samples); samples.extend(part)
    intervals.append((begin,len(samples),s.width))
samples=np.array(samples)
y,x=np.nonzero(p.mask)
d,nearest=cKDTree(samples).query(np.column_stack((x+.5,y+.5)))
radii=np.zeros(len(samples)); np.maximum.at(radii,nearest,d+0.72)
new=[]
for begin,end,width in intervals:
    rad=radii[begin:end]
    # Preserve a minimum centerline, then quantize upward and merge equal widths.
    widths=np.ceil(2*np.maximum(np.maximum(rad[:-1],rad[1:]),0.5)*2)/2
    pts=samples[begin:end]; start=0
    for k in range(1,len(widths)+1):
        if k==len(widths) or widths[k]!=widths[start]:
            new.append(Stroke(tuple(map(tuple,pts[start:k+1])),float(widths[start]),'#000000',identifier=f'probe-{len(new)}'))
            start=k
(out/'adaptive-local.svg').write_text(serialize(new,p.width,p.height,0.05),encoding='utf-8')
(out/'adaptive.json').write_text(json.dumps({'original_paths':len(r.strokes),'adaptive_paths':len(new),'max_required_radius':float(radii.max()),'scope':'Coverage-first experiment; inspect spill and path count, not a production proposal.'},indent=2))
print(len(new),float(radii.max()))

# Merge short width runs while limiting support by the visible subject boundary.
# Normal centerline SVG paths only: no bitmap, fill, clipping or SVG masks.
fg=_color_selection(p,'auto')[0]
boundary=ndi.distance_transform_edt(np.pad(fg,1))[1:-1,1:-1]
caps=ndi.map_coordinates(boundary,[samples[:,1]-.5,samples[:,0]-.5],order=1,mode='constant',cval=0)
summary={}
for chunk in (4,8,16):
    grouped=[]
    for begin,end,width in intervals:
        # Samples spaced at most 0.5 px; use short overlapping path sections.
        step=chunk*2
        for start in range(begin,end-1,step):
            stop=min(end,start+step+1)
            need=max(.5,float(radii[start:stop].max())+.8)
            cap=max(.5,float(caps[start:stop].min())+.25)
            radius=min(need,cap)
            grouped.append(Stroke(tuple(map(tuple,samples[start:stop])),radius*2,'#000000',identifier=f'probe-{len(grouped)}'))
    (out/f'adaptive-bounded-{chunk}.svg').write_text(serialize(grouped,p.width,p.height,0.05),encoding='utf-8')
    summary[str(chunk)]={'paths':len(grouped)}
(out/'adaptive-bounded.json').write_text(json.dumps(summary,indent=2))
print(summary)
