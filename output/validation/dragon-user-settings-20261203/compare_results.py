from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
p=Path(__file__).resolve().parent
previous=p.parent/'dragon-layer-seams-20261203'
mask=np.array(Image.open(previous/'mask.png'))>0
fg=np.array(Image.open(previous/'foreground.png'))>0
inside=mask & (ndi.distance_transform_edt(np.pad(fg,1))[1:-1,1:-1]>2)
names=['raw-fill-0-color-below','raw-fill-1-color-below','raw-fill-1-color-above','fill-1-margin-0-color-below-composite','fill-1-margin-0-color-above-composite']
labels=['Antes: PNG sin relleno + trazos encima','Tu ajuste: PNG con relleno + trazos encima','Mismo PNG con relleno, encima de trazos','Tras analizar: simplificado margen 0, debajo','Tras analizar: simplificado margen 0, encima']
metrics={};sheet=Image.new('RGB',(960,5*290),'#f4f4f4');draw=ImageDraw.Draw(sheet)
for i,(name,label) in enumerate(zip(names,labels)):
 im=Image.open(p/(name+'.png')).convert('RGBA');a=np.array(im)[...,3]/255
 metrics[name]={'interior_ink_pixels':int(inside.sum()),'pixels_with_more_than_10pct_uncovered':int((inside & (a<.9)).sum()),'uncovered_area_equivalent_px':float((1-a[inside]).sum())}
 bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im)
 draw.text((10,i*290+10),label,fill='black')
 for j,box in enumerate([(375,430,610,645),(1170,210,1440,390)]):
  crop=bg.crop(box).resize((460,250),Image.Resampling.NEAREST);sheet.paste(crop,(j*480+5,i*290+32))
sheet.save(p/'comparacion-observaciones.png')
for margin in [0,2]:
 metrics[f'simplified-margin-{margin}-fill-invariant']=(p/f'fill-0-margin-{margin}-color.svg').read_bytes()==(p/f'fill-1-margin-{margin}-color.svg').read_bytes()
for filled in [0,1]:
 exported=p/f'fill-{filled}-margin-0-edited-dragon-plano-celshading-color-simplificado.svg'
 metrics[f'export-fill-{filled}-svg-matches-preview']=exported.read_bytes()==(p/f'fill-{filled}-margin-0-color.svg').read_bytes()
(p/'metrics.json').write_text(json.dumps(metrics,indent=2))
print(json.dumps(metrics,indent=2))
