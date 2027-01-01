import sys,math,time,zipfile,json,re
from pathlib import Path
work=Path(__file__).resolve().parent
sys.path.insert(0,str(work.parent/'3DPrint/HarborMarkers'))
from markers import *
from check import read,load
from PIL import Image,ImageColor
from numba import njit
from scipy.ndimage import uniform_filter
src=Path(__file__).resolve().parents[1]/'3DPrint'
scene=[]
def add(obj,tint,x=0,y=0,z=0,angle=0,special=0):
    if isinstance(obj,tuple):v,f=obj
    else:
        mesh=obj.to_mesh(); v=mesh.vert_properties[:,:3];f=mesh.tri_verts
    angle=math.radians(angle);a,b=math.cos(angle),math.sin(angle)
    v=v@np.asarray([[a,b,0],[-b,a,0],[0,0,1]],np.float32)+np.float32([x,y,z])
    color=ImageColor.getrgb(tint)
    scene.append((v,f,np.array([*color,special],'uint8')))
def projectmesh(p):
    import xml.etree.ElementTree as ET
    with zipfile.ZipFile(p) as z:
        j=json.loads(z.read('Metadata/project_settings.config'))
        root=ET.fromstring(z.read('3D/3dmodel.model'))
    for m,c in zip(root.findall('.//{*}mesh'),j['filament_colour']):
        vs=np.array([[float(x.attrib[k]) for k in 'xyz'] for x in m.find('{*}vertices')],np.float32)
        fs=np.array([[int(x.attrib[k]) for k in ('v1','v2','v3')] for x in m.find('{*}triangles')],np.int32)
        yield (vs,fs),c
def compose():
    lids={p.name.split(' ')[0]:list(projectmesh(p)) for p in src.rglob('*.3mf')}
    shell=read(src/'ESP32-integral/03-Integrated-base.stl')
    raw=prev.s
    local=dict(globals(),CrossSection=CS)
    exec(raw[raw.index('clips=['):raw.index('def keycut')],local)
    clips=[local['edge'](local['key'](),a,t) for a,t in local['clips']]
    cap=load('Center')
    for i in range(6):
        add(place(load('Triple-'+'ABC'[i%3]),141.75,-h),'#3B5159',angle=60*i)
    add(cap,'#3B5159')
    grid=['F5 P10 S8','C9 G6 F4 G11','P3 S11 D0 G9 C5','F8 P4 C3 F6','G10 S2 P12']
    typ=dict(F='Forest',P='Pasture',S='Summit',C='Clay',G='Fields',D='Desert')
    for col,items in enumerate(grid):
        for row,p in enumerate(items.split()):
            x=(col-2)*94.5;y=(len(items.split())-1-2*row)*h
            add(shell,'#374755',x,y,4)
            for k in clips:add(k,'#425766',x,y,4)
            for obj,c in lids[typ[p[0]]]: add(obj,c,x,y,24)
            n=int(p[1:])
            if n==0:continue
            X=x+8;Y=y-10
            add(cyl(0,0,-1,17,.9,128),'#101C25',X,Y,24,special=1)
            add(cyl(0,0,-.10,15.7,.01,128),'#1EE584' if n==6 else '#18252C',X,Y,24,special=2 if n==6 else 1)
            glyph=lettering(str(n),15.8 if n<10 else 13.6)
            add(glyph.extrude(.01),'#062E21' if n==6 else '#FFF4D9',X,Y+.15,23.92,special=3)
    trade=iter(['Wood','Any','Wool','Any','Grain','Brick','Any','Ore','Any'])
    coastparts={n:list(projectmesh(src/'Coast'/(n+'.3mf'))) for n in names}
    for j in range(6):
        for n,dy,theta in [('Harbor' if j%2==0 else 'Islets',5*h,-60*j),(sides[j],220.5,-30-60*j)]:
            x,y=rot(0,dy,theta)
            for o,c in coastparts[n]:add(o,c,x,y,0,theta)
            if n=='Islets':continue
            dx,dy=(0,31) if n=='Harbor' else (port_x(n),43)
            dx,dy=rot(dx,dy,theta)
            for o,c in zip(build_marker(next(trade))[0],colors):
                if not o.is_empty():add(o,c,x+dx,y+dy,28.6,theta)
    vv=[];ff=[];cc=[];idx=0
    for v,f,c in scene:
        vv.append(v);ff.append(f+idx);idx+=len(v);cc.append(np.tile(c,(len(f),1)))
    return np.vstack(vv),np.vstack(ff).astype(np.int32),np.vstack(cc)
if __name__=='__main__':
    v,f,c=compose();print(v.shape,f.shape,v.min(0),v.max(0))
    np.savez('geo.npz',v=v,f=f,c=c)
