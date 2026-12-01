"""Locally bundled deterministic vector helpers, derived from experimental-1. Standard library only."""
import copy,xml.etree.ElementTree as ET
NS="http://www.w3.org/2000/svg"
ET.register_namespace("",NS)
INK="#FF00FF"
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


