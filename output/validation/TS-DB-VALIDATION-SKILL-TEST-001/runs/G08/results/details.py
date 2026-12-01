from pathlib import Path
from PIL import Image
from collections import Counter
import json, importlib.util, hashlib,xml.etree.ElementTree as ET
root=Path.cwd();out=root/'results';s=json.loads((out/'measurements.json').read_text('utf-8'))
regs={'face':((540,70,200,190),3),'cape_hand':((240,630,230,290),2),'grip_belt':((520,380,430,350),2),'bottom':((290,1080,620,174),2)}
for region,(box,scale) in regs.items():
 x,y,w,h=box;sheet=Image.new('RGB',(w*scale*3,h*scale),'white')
 for col,name in enumerate(['original','mask','render']):
  src=Image.open(root/'cases/K2'/f'{name}.png').convert('RGB');crop=src.crop((x,y,x+w,y+h)).resize((w*scale,h*scale),Image.Resampling.NEAREST);sheet.paste(crop,(col*w*scale,0))
  s['views'].append({'file':f'K2-{region}-triptych.png','source':f'cases/K2/{name}.png','box':list(box),'scale':scale,'resampling':'NEAREST','panel':col,'purpose':region})
 sheet.save(out/f'K2-{region}-triptych.png')
for case in ['K1','K2']:
 im=Image.open(root/'cases'/case/'original.png').convert('RGB');ct=Counter(im.getdata());pix=im.load()
 saturated=[(co,n) for co,n in ct.items() if co[0]>220 and co[2]>220 and co[1]<40]
 c=s['cases'][case];c['color_diagnostics']={'exact_magenta_pixels':ct[(255,0,255)],'exact_white_pixels':ct[(255,255,255)],'total_pixels':im.width*im.height,'saturated_magenta_like_pixels':sum(n for co,n in saturated),'top_saturated_colors':sorted(saturated,key=lambda t:t[1],reverse=True)[:8],'corner_samples':{str(pt):pix[pt] for pt in [(0,0),(50,50),(1253,1253),(50,1200)]}}
 c['edge_pixels_luminance_under240']={edge:sum(min(co)<220 for co in pixels) for edge,pixels in [('bottom',[pix[x,1253] for x in range(1254)]),('top',[pix[x,0] for x in range(1254)])]}
 tree=ET.parse(root/'cases'/case/'drawing.svg');els=list(tree.getroot().iter());paths=[e for e in els if e.tag.endswith('path')]
 c['svg']['path_attribute_keys']=sorted(set(k for e in paths for k in e.attrib));c['svg']['stroke_width_range']=sorted(set(e.attrib.get('stroke-width','inherit') for e in paths))[:30];c['svg']['initial_elements']=[{'tag':e.tag,'attributes':{k:v for k,v in e.attrib.items() if k!='d'}} for e in els[:6]]
s['available_modules']={x:importlib.util.find_spec(x) is not None for x in ['numpy','cairosvg','PIL','scipy']}
(out/'measurements.json').write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'colors':{k:s['cases'][k]['color_diagnostics'] for k in ['K1','K2']},'edges':{k:s['cases'][k]['edge_pixels_luminance_under240'] for k in ['K1','K2']},'modules':s['available_modules'],'svg':{k:s['cases'][k]['svg'] for k in ['K1','K2']}},indent=2))
