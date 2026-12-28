from pathlib import Path
import math, sys, struct, zipfile
import numpy as np
from collections import Counter
root = Path(__file__).resolve().parent

from manifold3d import Manifold as M

side = 63
apothem = side*math.sqrt(3)/2
magnet = 6.3
bore = 2.0
angles = range(0,360,60)
def block(x,y,z,w,d,h):
    return M.cube((w,d,h)).translate((x-w/2,y-d/2,z))
def cyl(x,y,z,r,h,n=64):
    return M.cylinder(h,r,quality=n).translate((x,y,z))
def spin(obj,a):
    return obj.rotate((0,0,a))
def hexagon(flat_radius,h):
    return cyl(0,0,0,flat_radius/math.cos(math.pi/6),h,6)
def save(name,obj):
    assert obj.status().name=='NoError' and obj.volume()>0
    mesh=obj.to_mesh()
    p=mesh.vert_properties[:,:3]
    triangles=p[mesh.tri_verts]
    normals=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
    lengths=np.linalg.norm(normals,axis=1)
    assert lengths.min()>0
    normals/=lengths[:,None]
    edges=Counter()
    with (root/(name+'.stl')).open('wb') as f:
        f.write(name.encode().ljust(80,b' ')+struct.pack('<I',len(triangles)))
        for normal,tri in zip(normals,triangles):
            f.write(struct.pack('<12fH',*normal,*tri.flatten(),0))
            a,b,c=map(tuple,tri)
            edges.update([(a,b),(b,c),(c,a)])
    assert all(n==1 and edges[b,a]==1 for (a,b),n in edges.items())
    print(name,p.ptp(axis=0) if hasattr(p,'ptp') else np.ptp(p,axis=0),len(triangles))




def read_mesh(name):
    path=root.parent/(name+'.stl')
    tri=np.fromfile(path,dtype=[('n','3f'),('t','(3,3)f'),('x','u2')],offset=84)['t']
    pts,idx=np.unique(tri.reshape(-1,3),axis=0,return_inverse=True)
    from manifold3d import Mesh
    obj=M(Mesh(np.ascontiguousarray(pts),np.ascontiguousarray(idx.reshape(-1,3),dtype=np.uint32)))
    assert obj.status().name=='NoError'
    return obj

import random
from manifold3d import Mesh
screen=(8,-10)
lid=hexagon(apothem-.18,3)
# Uneven concentric contours follow the same spurs from summit to foothills.
rng=random.Random(26)
def peak(x,y,rx,ry,rise,lean,count):
    vertices=[]
    faces=[]
    spurs=[rng.uniform(.64,.8) if i%2 else rng.uniform(.93,1.1) for i in range(count)]
    for level,(radius,z) in enumerate([(1,0),(.72,.23),(.41,.53),(.17,.81)]):
        for i,spur in enumerate(spurs):
            theta=math.tau*i/count + rng.uniform(-.06,.06)
            r=radius*spur*rng.uniform(.91,1.08)
            elevation=z+rng.uniform(-.055,.055) if level else 0
            vertices.append((x+lean*z+rx*r*math.cos(theta),
                             y+ry*r*math.sin(theta),2.45+rise*elevation))
            a=level*count+i
            b=level*count+(i+1)%count
            if level:
                faces.extend([(a-count,b-count,b),(b,a,a-count)])
    top=len(vertices)
    vertices.extend([(x+lean,y,2.45+rise),(x,y,2.45)])
    for i in range(count):
        j=(i+1)%count
        faces.extend([(3*count+i,3*count+j,top),(j,i,top+1)])
    return M(Mesh(np.array(vertices,np.float32),np.array(faces,np.uint32)))
mountain=peak(-6,25,46,31,35,-3,32)
for args in [(-25,11,22,25,24,-1,18),(16,20,25,27,29,-3,20),
             (-32,-5,14,24,15,2,16),(31,7,17,22,18,-2,16),
             (-18,29,20,17,25,2,16),(1,30,20,18,31,-1,18)]:
    mountain+=peak(*args)
mountain=mountain ^ hexagon(apothem-5,55)
mountain-=M.cylinder(55,21,51,quality=14).translate((*screen,0))
# A single faceted shoulder surrounds a flared viewing opening.
verts=[];faces=[];n=36
rng=random.Random(64)
for k in range(3):
    for i in range(n):
        t=math.tau*i/n
        r=[rng.uniform(32,39),rng.uniform(25.8,29.8),21.2][k]
        z=[2.6,rng.uniform(6.85,8.5),6.85][k]
        verts.append((8+r*math.cos(t),-10+r*math.sin(t),z))
        j=i+k*n; l=(i+1)%n+k*n
        if k:faces.extend([(j-n,l-n,l),(l,j,j-n)])
verts.extend([(8,-10,2.6),(8,-10,6.85)])
for i in range(n):
    j=(i+1)%n
    faces.extend([(j,i,3*n),(2*n+i,2*n+j,3*n+1)])
shoulder=M(Mesh(np.array(verts,np.float32),np.array(faces,np.uint32)))

clips=[30,150,210,330]
def slot():
    return block(55,0,-1,4.9,11,7)+block(54,0,1.65,5.6,11.4,6)
for a in clips:lid-=spin(slot(),a)
def latch(h):
    arm=block(53.65,0,7.2,1.5,10,h-7.2+1.95)
    head=M.hull_points(np.array([(u,y,h+z) for y in [-5,5] for u,z in [(51.8,1.95),(51.8,2.25),(53.35,3.8),(54.4,3.8),(54.4,1.8),(52.9,1.8)]]))
    return arm+head
def buildbase(height):
    foot=51.5
    deck=8
    seat=foot+.4
    pins=[(0,0),(16,0)]
    def tapered(a,b,h):
        return M.cylinder(h,a/math.cos(math.pi/6),b/math.cos(math.pi/6),quality=6)
    tile=hexagon(foot,3.4)+tapered(foot,apothem,3.4).translate((0,0,3.4))
    tile+=hexagon(apothem,height-6.8).translate((0,0,6.8))
    tile-=hexagon(foot-2.4,height).translate((0,0,3))
    for ang in angles:
        # Blind internal pockets leave a solid 0.8 mm plastic skin toward the dock.
        tile-=spin(cyl(38,0,.8,magnet/2,4),ang)
    def station(base):
        base+=block(8,0,2.8,26,12,7)
        for x,y in pins:
            base-=cyl(x,y,-1,1.225,7)
            base-=cyl(x,y,5.8,1.68,6)
        for y in [-3,3]:base-=cyl(8,y,3,.83,8)
        return base
    tile=station(tile)
    tile-=block(0,52,7.8,19,16,12.2)
    for side in [-1,1]:
        x=14*side
        tile+=cyl(x,39.5,2.7,3.55,4.3)
        tile-=cyl(x,39.5,1,.83,8)
        for y in (-9,6,20):
            for j in (-1,1):
                xx=30*side+j*3
                tile+=block(xx,y,2.8,1.4,6,4.6)
                tile+=block(xx-j*.42,y,7.3,2.24,6,.9)
    for z in (9.5,height-4):
        tile-=(hexagon(56,1.05)-hexagon(54,2)).translate((0,0,z))
    for a in clips:
        tile-=spin(block(53,0,7.8,9,11.8,height),a)
        tile+=spin(latch(height),a)
    return tile
def up(o,z):return o.translate((0,0,z))
def cut(obj):
    obj-=cyl(*screen,-1,16.8,4,160)
    obj-=M.cylinder(10,16.8,26.8,quality=160).translate((*screen,2.8))
    for a in [-25,90,205]:
        x,y=8+23*math.cos(math.radians(a)),-10+23*math.sin(math.radians(a))
        obj-=cyl(x,y,-1,.83,6.6)
    return obj
ground=cut(lid)
# miniature tunnel carved into the west ridge
stone=mountain+shoulder+peak(-31,1,17,22,20,1,21)
stone+=block(-31,-7,2.8,17,11,11.6)
stone-=block(-31,-12,2,10.4,19,9.8)
stone-=block(-31,-23.5,2,18,22,14)
timber=block(-31,-13.1,12,18.5,3.4,2.65)
for x in [-37.45,-24.55]:
    timber+=block(x,-13,2.9,2.7,3.5,10)
    timber+=block(x,-13,2.95,3.5,4.1,2)
# curving narrow gauge line
def railpt(t):return (-31+14*t*t,-11-31*t)
def plank(x,y,z,w,d,h,angle):
    return spin(block(0,0,z,w,d,h),angle).translate((x,y,0))
for i in range(10):
    f=i/9
    timber+=plank(*railpt(f),2.9,10.4,1.7,.87,math.degrees(math.atan(28*f/31)))
for sign in [-1,1]:
    last=None
    for f in np.linspace(0,1,10):
        x,y=railpt(f);a=math.atan(28*f/31)
        p=cyl(x+3*sign*math.cos(a),y+3*sign*math.sin(a),2.98,.63,1.54,12)
        if last is not None: stone+=M.batch_hull([last,p])
        last=p
# trees graded by height, gold ore and a fine perimeter stripe
pine=M()
for x,y,h in [(-46,2,16),(-44,-7,11),(-40,15,18),(-38,-19,10),(45,7,13),(39,19,17),(34,29,12),(47,-4,10),(-26,38,11),(-19,43,14),(19,42,12),(-8,-41,9),(1,-46,12),(10,-46,8)]:
    stone+=cyl(x,y,2.8,1.18,3.6,8)
    for k in range(3):
        pine+=M.cylinder(h*.46,h*(.26-.043*k),.35,quality=9).translate((x,y,5.5+h*.22*k))
for x,y,h in [(38,-12,10),(41,-10,7),(35,-16,6),(31,-29,6),(26,-33,4),(-23,4,9),(-20,7,12),(-42,-11,6)]:
    timber+=cyl(x,y,2.85,2.25,h,5)+M.cylinder(2.6,2.25,.45,quality=5).translate((x,y,2.85+h))
timber+=up(hexagon(50.7,.74)-hexagon(49.5,1),2.87)
stone+=block(-31,-6,2.8,10.9,11.2,.85)
stone=cut(stone)^up(hexagon(49.15,60),3)
pine=(pine-stone)^up(hexagon(49.1,60),3)
timber=(timber-stone-pine)^block(0,0,3,150,150,60)
# irregular snow line
snowmask=block(0,0,24,140,140,40)
for x,y,r0,z0 in [(-8,23,15,19),(15,20,9,20),(-26,12,9,19),(-30,2,7,18)]:
    snowmask+=M.cylinder(14,1,r0*1.85,quality=11).translate((x,y,z0))
snow=stone^snowmask
rock=stone-snow
colors=[ground+pine,rock,timber,snow]
full=ground+stone+pine+timber
assert len(full.decompose())==1,[(x.volume(),x.bounding_box()) for x in full.decompose()[1:]]
save('Summit - single material',full)
for name,obj in zip(['Meadow','Slate','Ochre','Snow'],colors):save(name,obj)
for h in [25,30]:
    base=buildbase(h)
    assert len(base.decompose())==1
    save('Base '+str(h)+' mm',base)
    assert (base^up(full,h)).volume()<1e-5
# Actual V6 components, relaxed fit and static envelopes
dock=read_mesh('OreTileV6/Power dock')
keeper=read_mesh('OreTileV6_1/LCD keeper V6.1')
tray=read_mesh('OreTileV6_1/Controller cradle V6.1')
for h in [25,30]:
    tile=buildbase(h)
    for a in angles:assert (spin(up(tile,8),a)^dock).volume()<.0001
    things=[tile,up(full,h),keeper.translate((8,-10,h-9.4)),up(tray,7),
      cyl(8,-10,h-7.1,18.75,7),block(8,7.5,h-7.1,15,7.5,7),
      block(8,-26,h-12,21,11,5),block(0,36.85,12.6,18,22.5,1.6),
      block(0,46,9.2,9,6,3.4),up(read_mesh('OreTileV6/Probe plate'),9.8)]
    for x in [-7.62,7.62]:things.append(block(x,36.85,6.4,2.54,20.32,16))
    for x in [0,16]:things.append(cyl(x,0,11.8,1.7,h-19.4))
    for i,o in enumerate(things):
        for j,q in enumerate(things[:i]):
            if (i,j) in [(5,4),(6,4),(10,7),(11,7)]:continue
            v=(o^q).volume()
            assert v<1e-4,(i,j,v)
    print(h,'mm static checks passed')
for i,o in enumerate(colors):
    for q in colors[:i]:assert (o^q).volume()<.0001
assert abs(sum(o.volume() for o in colors)-full.volume())<.01
for name,obj in [('Clip sample',buildbase(25)),('Rim sample',lid)]:
    sample=(spin(obj,-30)^block(50,0,-1,15,22,40)).translate((-49,0,0))
    assert len(sample.decompose())==1
    save(name,sample)
