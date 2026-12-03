from pathlib import Path
import json, base64
from playwright.sync_api import sync_playwright
out=Path(__file__).resolve().parent
def uri(name):return 'data:image/png;base64,'+base64.b64encode((out/name).read_bytes()).decode()
with sync_playwright() as p:
    b=p.chromium.launch(headless=True); page=b.new_page()
    for scale in [0.5,1,1.1,2]:
        for name in ['baseline','mask-reference','underlap-reference']:
            data=page.evaluate('''async ({stroke,color,scale}) => {
              const load=async u=>{const i=new Image();i.src=u;await i.decode();return i};
              const [s,c]=await Promise.all([load(stroke),load(color)]);
              const canvas=document.createElement('canvas');canvas.width=Math.ceil(c.width*scale);canvas.height=Math.ceil(c.height*scale);
              const ctx=canvas.getContext('2d');ctx.drawImage(s,0,0,canvas.width,canvas.height);ctx.drawImage(c,0,0,canvas.width,canvas.height);
              return canvas.toDataURL('image/png').split(',')[1];
            }''',{'stroke':uri(name+'.png'),'color':uri('color.png'),'scale':scale})
            (out/f'scale-{scale}-{name}.png').write_bytes(base64.b64decode(data))
        # Render the completely assembled mask reference once, then resize: ideal
        # reference for internal opacity, not a production implementation.
        data=page.evaluate('''async ({src,scale})=>{
          const i=new Image();i.src=src;await i.decode();const c=document.createElement('canvas');c.width=Math.ceil(i.width*scale);c.height=Math.ceil(i.height*scale);
          c.getContext('2d').drawImage(i,0,0,c.width,c.height);return c.toDataURL('image/png').split(',')[1];
        }''',{'src':uri('assembled-reference.png'),'scale':scale})
        (out/f'scale-{scale}-expected.png').write_bytes(base64.b64decode(data))
    b.close()
