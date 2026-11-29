"""Generate a compact README demo from the engine's ordered centerlines.

This is a Pillow rendering of the paths, rather than a Studio recording; it
starts with a short segment already visible so the GIF thumbnail is useful.
"""
from pathlib import Path
from math import dist
import io

from PIL import Image, ImageDraw
from svg_generator import TraceOptions, convert_image

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'examples/referencias/trex/trex.png'
OUTPUT = ROOT / 'examples/referencias/trex/demo-trazos.gif'

def main():
    data = SOURCE.read_bytes()
    result = convert_image(data, TraceOptions(threshold=90, ink_mode='neutral', simplify_tolerance=3))
    color = convert_image(data, TraceOptions(layer='colors', color_format='png'))
    scale = min(400/result.width, 480/result.height)
    size = (round(result.width*scale), round(result.height*scale))
    overlay = Image.open(io.BytesIO(color.png)).convert('RGBA').resize(size, Image.Resampling.LANCZOS)
    segments = []
    for stroke in result.strokes:
        points = [(x*scale,y*scale) for x,y in stroke.points]
        for a,b in zip(points, points[1:]):
            length=dist(a,b)
            if length: segments.append((a,b,length,max(1,round(stroke.width*scale))))
    total=sum(segment[2] for segment in segments)
    if not total: raise ValueError('La imagen no produjo trazos.')
    ink=Image.new('RGBA',size,(0,0,0,0)); draw=ImageDraw.Draw(ink)
    idx=0; consumed=0.; frames=[]
    for step in range(56):
        target=total*(.55+.45*step/55)
        while idx<len(segments) and consumed+segments[idx][2]<=target:
            a,b,length,width=segments[idx];draw.line((a,b),fill='black',width=width);consumed+=length;idx+=1
        frame=Image.new('RGBA',size,'white');layer=ink.copy()
        if idx<len(segments):
            a,b,length,width=segments[idx];f=(target-consumed)/length
            ImageDraw.Draw(layer).line((a,(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f)),fill='black',width=width)
        frame.alpha_composite(layer);frames.append(frame.convert('RGB'))
    for step in range(1,9):
        frame=Image.new('RGBA',size,'white'); faded=overlay.copy(); faded.putalpha(faded.getchannel('A').point(lambda a: round(a*step/8)))
        frame.alpha_composite(faded);frame.alpha_composite(ink);frames.append(frame.convert('RGB'))
    frames[0].save(OUTPUT,save_all=True,append_images=frames[1:],duration=[100]*63+[1100],loop=0,optimize=True,disposal=2)
    print(f'{OUTPUT}: {size}, {len(frames)} frames, {OUTPUT.stat().st_size} bytes, {len(result.strokes)} strokes')

if __name__=='__main__': main()
