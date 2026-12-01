"""Bundled geometry sampling helpers; optional NumPy/SciPy verification only."""
import re,math
import numpy as np
NS="{http://www.w3.org/2000/svg}"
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


