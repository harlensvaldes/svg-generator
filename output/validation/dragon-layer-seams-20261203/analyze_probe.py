from pathlib import Path
import json
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont

out=Path(__file__).resolve().parent
def arr(name): return np.array(Image.open(out/name).convert('RGBA'))
color=arr('color.png'); fill=arr('color-fill.png')
mask=np.array(Image.open(out/'mask.png'))>0
fg=np.array(Image.open(out/'foreground.png'))>0
interior=ndi.distance_transform_edt(np.pad(fg,1))[1:-1,1:-1]>2
scope=mask & interior
ref=np.zeros_like(color); ref[mask,3]=255
Image.fromarray(ref).save(out/'mask-reference.png')
metrics={}
composites={}
def measure(name, strokes, colors):
    sa=strokes[...,3]/255; ca=colors[...,3]/255
    deficit=(1-sa)*(1-ca)
    metrics[name]={'ink_interior_pixels':int(scope.sum()),
      'interior_gap_pixels_gt_10pct':int((scope & (deficit>0.1)).sum()),
      'interior_gap_equivalent_pixels':float(deficit[scope].sum()),
      'all_mask_gap_equivalent_pixels':float(deficit[mask].sum()),
      'stroke_alpha_covered_by_top_color':float((sa*ca)[scope].sum()),
      'stroke_alpha_outside_original_ink':float(sa[~mask].sum()),
      'color_rgb_changes_outside_ink':int(np.any(colors[~mask,:3]!=color[~mask,:3],axis=1).sum())}
    im=Image.alpha_composite(Image.fromarray(strokes),Image.fromarray(colors))
    # Deliberately use white to reveal gaps. Actual color-over-strokes ordering.
    bg=Image.new('RGBA',im.size,'white'); bg.alpha_composite(im)
    composites[name]=bg.convert('RGB')
    composites[name].save(out/f'composite-{name}.png')

for name in ['baseline','no-simplify','mask-geometry','widen-1','widen-2','widen-3','adaptive-local','adaptive-bounded-4','adaptive-bounded-8','adaptive-bounded-16']:
    measure(name,arr(name+'.png'),color)
measure('fill-under-ink',arr('baseline.png'),fill)
measure('mask-reference',ref,color)

# Prototype A: bounded color recovery only where the actual SVG fails to cover
# the removed ink; never alter existing color pixels. It is intentionally an
# experiment, not a production repair. Test whether it thins visible lines.
strokes=arr('mask-geometry.png'); sa=strokes[...,3]/255
seeds=(color[...,3]>0) & ndi.binary_erosion(~mask,iterations=2)
distance,indices=ndi.distance_transform_edt(~seeds,return_indices=True)
recover=mask & interior & (sa<0.98) & (distance<=5)
patched=color.copy(); patched[recover,:3]=color[indices[0][recover],indices[1][recover],:3]; patched[recover,3]=255
Image.fromarray(patched).save(out/'color-coverage-prototype.png')
measure('coverage-color-prototype',strokes,patched)

# Prototype B: local supporting ink only within the original detected mask.
# This is a static coverage oracle; NOT a validated animation implementation.
supported=strokes.copy(); supported[mask,:3]=0; supported[mask,3]=255
Image.fromarray(supported).save(out/'supported-ink-prototype.png')
measure('supported-ink-prototype',supported,color)

# Quantify source-color invariance after mask-only geometry on synthetic test.
(out/'metrics.json').write_text(json.dumps(metrics,indent=2),encoding='utf-8')
print(json.dumps(metrics,indent=2))
boxes=[(375,430,610,645),(1170,210,1440,390)]
names=['baseline','mask-geometry','fill-under-ink','coverage-color-prototype','supported-ink-prototype','mask-reference']
labels=['Actual','Geometria desde mascara','Rellenar bajo trazos (actual)','Prototipo: ajustar color','Prototipo: cobertura de tinta','Referencia: mascara exacta']
sheet=Image.new('RGB',(800,len(names)*350),'#eeeeee'); draw=ImageDraw.Draw(sheet)
for row,(name,label) in enumerate(zip(names,labels)):
    draw.text((10,row*350+8),label,fill='black')
    for col,box in enumerate(boxes):
        crop=composites[name].crop(box); crop.thumbnail((390,310),Image.Resampling.NEAREST)
        crop=crop.resize((390,310),Image.Resampling.NEAREST)
        sheet.paste(crop,(col*400+5,row*350+30))
sheet.save(out/'comparison-crops.png')
