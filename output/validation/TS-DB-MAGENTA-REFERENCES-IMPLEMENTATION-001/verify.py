"""Experimental artifact verification; uses installed Pillow, NumPy and SciPy.
No TrazoStudio modules, image generation, network or installation.
"""
from pathlib import Path
import hashlib
import importlib.metadata
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

ROOT=Path(__file__).resolve().parent
NS='{http://www.w3.org/2000/svg}'
RESULT={'automatic':{},'reservations':[]}


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def path_points(d):
    t=re.findall(r'[A-Za-z]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?',d)
    points=[];i=0;cur=np.array([0.,0.]);start=None
    while i<len(t):
        op=t[i];i+=1
        if op=='Z':
            points.extend(np.linspace(cur,start,200));cur=start;continue
        n={'M':2,'L':2,'Q':4,'C':6,'A':7}[op]
        v=list(map(float,t[i:i+n]));i+=n
        if op=='M':cur=np.array(v);start=cur.copy();points.append(cur.copy());continue
        u=np.linspace(0,1,400)[:,None]
        if op=='L':end=np.array(v);p=(1-u)*cur+u*end
        if op=='Q':
            c=np.array(v[:2]);end=np.array(v[2:]);p=(1-u)**2*cur+2*(1-u)*u*c+u*u*end
        if op=='C':
            c1=np.array(v[:2]);c2=np.array(v[2:4]);end=np.array(v[4:]);p=(1-u)**3*cur+3*(1-u)**2*u*c1+3*(1-u)*u*u*c2+u**3*end
        if op=='A':
            rx,ry,rot,large,sweep,x,y=v;assert rx==ry and rot==0
            end=np.array([x,y]);diff=(cur-end)/2;r=rx
            ratio=max(0,(r*r-np.dot(diff,diff))/np.dot(diff,diff))
            c=(cur+end)/2 + (-1 if large==sweep else 1)*math.sqrt(ratio)*np.array([diff[1],-diff[0]])
            a0=math.atan2(cur[1]-c[1],cur[0]-c[0]);a1=math.atan2(end[1]-c[1],end[0]-c[0]);delta=a1-a0
            if sweep and delta<0:delta+=2*math.pi
            if not sweep and delta>0:delta-=2*math.pi
            angles=a0+u[:,0]*delta;p=c+np.column_stack([np.cos(angles),np.sin(angles)])*r
        points.extend(p);cur=end
    return np.array(points)


def shape_points(e):
    tag=e.tag.removeprefix(NS);a=e.attrib
    if tag=='path':return path_points(a['d'])
    if tag in ['ellipse','circle']:
        ang=np.linspace(0,2*math.pi,1600);rx=float(a.get('rx',a.get('r')));ry=float(a.get('ry',a.get('r')))
        return np.column_stack([float(a['cx'])+rx*np.cos(ang),float(a['cy'])+ry*np.sin(ang)])
    if tag=='rect':
        x,y,w,h=[float(a[k]) for k in ['x','y','width','height']];r=float(a.get('rx',0))
        if not r:return np.array([[x,y],[x+w,y],[x+w,y+h],[x,y+h],[x,y]])
        pts=[]
        for cx,cy,angle in [(x+w-r,y+r,-90),(x+w-r,y+h-r,0),(x+r,y+h-r,90),(x+r,y+r,180)]:
            ang=np.deg2rad(np.linspace(angle,angle+90,400));pts.extend(np.column_stack([cx+r*np.cos(ang),cy+r*np.sin(ang)]))
        # Straight edges sampled too; no endpoint-only clearance shortcuts.
        allpts=[]
        for j in range(len(pts)):
            if j%400==399:allpts.extend(np.linspace(pts[j],pts[(j+1)%len(pts)],400))
            else:allpts.append(pts[j])
        return np.array(allpts)
    raise ValueError(tag)


def matrix(text):
    m=np.eye(3)
    for op,args in re.findall(r'(translate|rotate|scale)\(([^)]+)\)',text):
        v=list(map(float,args.replace(',',' ').split()));t=np.eye(3)
        if op=='translate':t[:2,2]=[v[0],v[1] if len(v)>1 else 0]
        if op=='scale':t[0,0]=v[0];t[1,1]=v[-1]
        if op=='rotate':
            angle=math.radians(v[0]);co,si=math.cos(angle),math.sin(angle);t[:2,:2]=[[co,-si],[si,co]]
            if len(v)==3:t[:2,2]=np.array(v[1:])-t[:2,:2]@np.array(v[1:])
        m=m@t
    return m


def positive_geometry(root):
    output=[]
    def walk(e,style,transform):
        style={**style,**e.attrib};transform=transform@matrix(e.get('transform',''))
        tag=e.tag.removeprefix(NS)
        if tag in ['path','ellipse','circle','rect'] and e.get('id')!='background':
            pts=shape_points(e);pts=(transform@np.column_stack([pts,np.ones(len(pts))]).T).T[:,:2]
            output.append(dict(id=e.get('id'),points=pts,width=float(style['stroke-width']),topology=e.get('data-topology')))
        for child in e:walk(child,style,transform)
    walk(root,{},np.eye(3));return output


def normalized(e):
    return (e.tag,tuple(sorted(e.attrib.items())),tuple(normalized(c) for c in e))


def svg_checks():
    reports={}
    allowed={'svg','g','rect','circle','ellipse','path','polyline'}
    for p in sorted(ROOT.rglob('*.svg')):
        root=ET.parse(p).getroot();rel=p.relative_to(ROOT).as_posix();pos=rel.startswith('positive/')
        ids=[e.get('id') for e in root.iter() if e.get('id')]
        assert len(ids)==len(set(ids)), 'Duplicate SVG IDs'
        w,h=map(int,[root.get('width'),root.get('height')]);expected_h=512 if p.stem in ['hollow-regions','basic-strokes','advanced-strokes'] else 1024
        assert (w,h)==(1024,expected_h) and root.get('viewBox')==f'0 0 1024 {expected_h}'
        assert list(root)[0].get('fill')=='#FFFFFF' and list(root)[0].get('width')=='1024' and list(root)[0].get('height')==str(expected_h)
        for e in root.iter():
            assert e.tag.removeprefix(NS) in allowed
            for k,v in e.attrib.items():
                assert not any(token in v.lower() for token in ['url(','http:','https:','file:','data:','javascript:'])
                assert k not in ['href','style'] and not k.startswith('on')
                if k=='fill':assert v in (['none','#FFFFFF'] if pos else ['none','#FFFFFF','#FF00FF'])
                if pos and k=='fill' and e.get('id')!='background':assert v=='none'
                if k=='stroke':assert v=='#FF00FF'
                if k in ['opacity','stroke-opacity','fill-opacity']:assert float(v)==1
            if pos:assert e.tag!=NS+'polyline' and 'scale(' not in e.get('transform','')
        report={'syntax':'PASS','dimensions':[w,h],'viewBox':root.get('viewBox'),'external_resources':'none','positive_no_fills_or_labels':pos,'colors_declared':['#FF00FF','#FFFFFF']}
        if pos:
            geom=positive_geometry(root);widths=sorted({x['width'] for x in geom})
            assert widths==([4.,8.,12.] if p.stem in ['advanced-strokes','positive-advanced'] else [8.])
            if p.stem in ['advanced-strokes','positive-advanced']:
                assignment={'outer-contour':12,'structure-left':8,'structure-right':8,'inner-oval':4,'detail-left':4,'detail-right':4,'line-horizontal':12,'line-diagonal':8,'line-curved':4,'small-loop-1':4,'small-loop-2':4,'small-loop-3':4}
                assert all(x['width']==assignment.get(x['id'],8) for x in geom)
            assert all(x['topology'] in ['closed','intentional-open','shared-boundary'] for x in geom)
            for x in geom:
                half=x['width']/2;lo=x['points'].min(axis=0)-half;hi=x['points'].max(axis=0)+half
                assert np.all(lo>0) and hi[0]<w and hi[1]<h,(rel,x['id'],'crop')
                if x['topology']=='closed':assert np.linalg.norm(x['points'][0]-x['points'][-1])<1e-7
            gaps=[]
            for i,a in enumerate(geom):
                for b in geom[i+1:]:
                    # These four curves form one intentional connected network.
                    mouth={'mouth-cavity','tooth-left','tooth-right','tongue'}
                    if a['id'] in mouth and b['id'] in mouth and 'mouth-cavity' in [a['id'],b['id']]:continue
                    dist=float(cKDTree(a['points']).query(b['points'])[0].min())-(a['width']+b['width'])/2
                    required=3*max(a['width'],b['width'])
                    assert dist>=required-0.1,(rel,a['id'],b['id'],dist,required)
                    gaps.append({'a':a['id'],'b':b['id'],'sampled_edge_gap':round(dist,4),'required':required})
            report.update(widths=widths,positive_shapes=len(geom),clearance_min=min(x['sampled_edge_gap'] for x in gaps),clearance_method='dense vector sampling plus half-width subtraction; approx, not formal interval proof',clearances=gaps)
        reports[rel]=report
    h=ET.parse(ROOT/'positive/hollow-regions.svg').getroot()
    for v in ['basic','advanced']:
        comp=ET.parse(ROOT/f'positive/positive-{v}.svg').getroot();master=ET.parse(ROOT/f'positive/{v}-strokes.svg').getroot()
        assert [normalized(e) for e in list(comp)[1]]==[normalized(e) for e in list(h)[1:]]
        assert [normalized(e) for e in list(comp)[2]]==[normalized(e) for e in list(master)[1:]]
        assert list(comp)[1].get('transform')=='translate(0 0)' and list(comp)[2].get('transform')=='translate(0 512)'
    # Independent check of the intentional shared-edge topology, in local units.
    mouth=next(e for e in h.iter() if e.get('id')=='mouth-cavity')
    assert (mouth.get('x'),mouth.get('y'),mouth.get('width'),mouth.get('height'))==('28','24','232','160')
    for id in ['tooth-left','tooth-right','tongue']:
        e=next(e for e in h.iter() if e.get('id')==id);pts=path_points(e.get('d'))
        assert e.get('data-shared-with')=='mouth-cavity'
        expected_y=184 if id=='tongue' else 24
        assert pts[0,1]==expected_y and pts[-1,1]==expected_y
        assert all(68<=x<=220 for x in [pts[0,0],pts[-1,0]])
    RESULT['automatic']['svg']=reports
    RESULT['automatic']['compositions_exact_master_subtrees']='PASS'
    RESULT['automatic']['shared_edges_mouth_no_duplicate_bases']='PASS'


def raster_checks():
    reports={}
    for p in [ROOT/'positive/positive-basic.png',ROOT/'positive/positive-advanced.png',ROOT/'diagnostic/violations-human-only.png']:
        im=Image.open(p);a=np.asarray(im.convert('RGBA'));rgb=a[:,:,:3];rel=p.relative_to(ROOT).as_posix()
        assert im.size==(1024,1024) and im.mode=='RGB'
        assert np.all(a[:,:,3]==255)
        # Native antialiasing can vary green; red/blue remain the exact endpoints.
        assert np.all(rgb[:,:,0]==255) and np.all(rgb[:,:,2]==255)
        colors,counts=np.unique(rgb.reshape(-1,3),axis=0,return_counts=True)
        ink=np.all(rgb==[255,0,255],axis=2);white=np.all(rgb==255,axis=2)
        assert int(ink.sum())>0 and int(white.sum())>0 and len(colors)>2
        assert white[:4].all() and white[-4:].all() and white[:,:4].all() and white[:,-4:].all()
        yy,xx=np.nonzero(~white);margin=[int(yy.min()),int(1023-yy.max()),int(xx.min()),int(1023-xx.max())]
        binary=rgb[:,:,1]<128;labels,n=ndimage.label(binary,np.ones((3,3)));white_labels,nw=ndimage.label(~binary)
        bg=int(white_labels[0,0]);holes=[i for i in range(1,nw+1) if i!=bg]
        radii=[]
        for i in holes:
            region=white_labels==i
            radii.append(dict(area=int(region.sum()),max_inscribed_radius_pixels=float(ndimage.distance_transform_edt(region).max())))
        report=dict(dimensions=list(im.size),mode=im.mode,opaque=True,unique_rgb=len(colors),exact_magenta_pixels=int(ink.sum()),exact_white_pixels=int(white.sum()),intermediate_pixels=int((~ink & ~white).sum()),margins_T_B_L_R=margin,ink_components8=n,enclosed_white_regions4=len(holes),white_regions=radii,sha256=sha(p))
        if rel.startswith('positive/'):
            assert len(holes)==15,(rel,len(holes))
            assert n==(19 if 'advanced' in rel else 17),(rel,n)
            assert all(np.any(ink & (labels==i)) for i in range(1,n+1)), 'A connected ink component has no exact magenta core'
            seeds={'pupil':(192,136),'nostril':(512,136),'eyebrow':(832,128),'mouth':(192,376),'tooth_left':(152,310),'tooth_right':(232,310),'tongue':(192,437),'dark_region':(512,376),'nested_inner':(832,376),'nested_band':(832,328),'small_loop_1':(652,920),'small_loop_2':(752,920),'small_loop_3':(852,920)}
            probes={}
            for name,(x,y) in seeds.items():
                assert white[y-2:y+3,x-2:x+3].all(),(rel,name,'missing 5x5 white core')
                probes[name]=dict(center=[x,y],white_patch_5x5=True,region=int(white_labels[y,x]))
            report['white_center_probes']=probes
            report['horizontal_line_exact_core_thickness']=int(ink[624:648,752].sum())
            assert report['horizontal_line_exact_core_thickness']==(12 if 'advanced' in rel else 8)
        reports[rel]=report
        with (ROOT/'evidence'/(p.stem+'-rgb.csv')).open('w',encoding='ascii') as f:
            f.write('R,G,B,pixels\n')
            for c,nc in zip(colors,counts):f.write(','.join(map(str,[*map(int,c),int(nc)]))+'\n')
    RESULT['automatic']['png']=reports
    RESULT['reservations'].append('Design conflict: 40x32 teeth with width-8 edges cannot enclose a 32-unit white core. Approved tooth dimensions retained; actual white centers measured and visible. No universal 32-unit claim for oral subcompartments.')


def index_checks():
    catalog=json.loads((ROOT/'asset-catalog.json').read_text());index=json.loads((ROOT/'generator-index.json').read_text())
    assert len(catalog['assets'])==9 and len(index['references'])==2
    for r in index['references']:
        assert r['role']=='positive-technical-reference'
        for key in ['path','svg_alternative']:
            assert r[key].startswith('positive/') and (ROOT/r[key]).is_file()
        assert all(p.startswith('positive/') for p in r['derived_from'])
    for a in catalog['assets']:
        assert (ROOT/a['path']).exists() and not Path(a['path']).is_absolute() and '..' not in Path(a['path']).parts
        assert (a['role']=='human-diagnostic')==a['path'].startswith('diagnostic/')
    RESULT['automatic']['positive_index_excludes_diagnostics']='PASS'


if __name__=='__main__':
    (ROOT/'evidence').mkdir(exist_ok=True)
    svg_checks();raster_checks();index_checks()
    RESULT['verification_dependencies']={x:importlib.metadata.version(x) for x in ['Pillow','numpy','scipy']}
    RESULT['status']='PASS_WITH_RESERVATION'
    (ROOT/'evidence/automatic-checks.json').write_text(json.dumps(RESULT,indent=2)+'\n',encoding='utf-8')
    print('SVG syntax/colors/widths/closures/clearances/composition: PASS; PNG pixels/topology: PASS; index isolation: PASS. Oral minimum-size reservation retained.')
