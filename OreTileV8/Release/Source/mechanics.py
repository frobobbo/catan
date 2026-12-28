from pathlib import Path
import math, sys, struct, zipfile
import numpy as np
from collections import Counter
root = Path(__file__).resolve().parents[1]/'STL'

from manifold3d import Manifold as M

side = 63
apothem = side*math.sqrt(3)/2
import os
magnet = float(os.environ.get('V8_MAGNET_BORE','6.00'))
assert magnet in [5.9,6.0,6.1,6.2]
if magnet!=6.0:
    root=root.parent/'Fits'/('D%03d'%round(magnet*100))
    root.mkdir(parents=True,exist_ok=True)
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
    assert obj.status().name=='NoError' and len(obj.decompose())==1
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
    path=Path(__file__).resolve().parents[1]/'Reference'/(name+'.stl')
    tri=np.fromfile(path,dtype=[('n','3f'),('t','(3,3)f'),('x','u2')],offset=84)['t']
    pts,idx=np.unique(tri.reshape(-1,3),axis=0,return_inverse=True)
    from manifold3d import Mesh
    obj=M(Mesh(np.ascontiguousarray(pts),np.ascontiguousarray(idx.reshape(-1,3),dtype=np.uint32)))
    assert obj.status().name=='NoError'
    return obj


from manifold3d import CrossSection
clips=[30,150,210,330]
def up(o,z):return o.translate((0,0,z))
full=read_mesh('Summit - single material')
def section(h,repair=False):
    # Local coordinates are distance from the tile center and height.
    # The return and foot of the retrofit fit the original 7.8 mm sill.
    if repair:
        pts=[(43.2,3.12),(48.95,3.12),(48.95,7.8),(54.46,7.8)]
        z=9.05
    else:
        pts=[(49.22,5.2),(53.02,5.2),(54.46,7.0)]
        z=5.95
    pts.extend([(54.46,h+3.8),(53.52,h+3.8),(52.03,h+2.41),
        (52.03,h+2.10),(52.90,h+1.94),(52.90,h-0.5),(52.71,h-4.0),(52.71,z+2.65)])
    # smooth concave transition into broad root
    for j in range(1,19):
        a=-math.pi*j/36
        pts.append((50.06+2.65*math.cos(a),z+2.65+2.65*math.sin(a)))
    if repair:
        pts.extend([(47.12,z),(47.12,4.8),(43.2,4.8)])
    else:pts.append((49.22,z))
    return CrossSection([np.array(pts)]).extrude(10)
def orient(p):return p.rotate((90,0,0)).translate((0,5,0))
def latch(h):return orient(section(h))
def buildbase(height):
    foot=51.5
    deck=4
    seat=foot+.4
    pins=[(0,0),(16,0)]
    def tapered(a,b,h):
        return M.cylinder(h,a/math.cos(math.pi/6),b/math.cos(math.pi/6),quality=6)
    tile=hexagon(foot,3.4)+tapered(foot,apothem,3.4).translate((0,0,3.4))
    tile+=hexagon(apothem,height-6.8).translate((0,0,6.8))
    tile-=hexagon(foot-2.4,height).translate((0,0,3))
    tile-=block(0,52,7.8,19,16,12.2)
    for side in [-1,1]:
        x=14*side
        tile+=cyl(x,39.5,2.7,3.55,4.3)
        tile-=cyl(x,39.5,1,.83,8)
        for y in (-10,10):
            for j in (-1,1):
                xx=39*side+j*3
                tile+=block(xx,y,2.8,1.4,6,4.6)
                tile+=block(xx-j*.42,y,7.3,2.24,6,.9)
    for z in (9.5,height-4):
        tile-=(hexagon(56,1.05)-hexagon(54,2)).translate((0,0,z))
    for a in clips:
        tile-=spin(block(53,0,5.6,9,12.2,height),a)
        tile+=spin(latch(height),a)
    for a in angles:
        # six relief windows for stationary power sockets
        tile-=spin(block(0,35.2,-1,10.8,19.6,5),a)
        tile+=spin(cyl(38,0,2.8,5,1.2),a)
        tile-=spin(well(38,0,.6),a)
    # support the receiver around the perimeter with a 0.6 mm land
    tile-=cyl(0,0,-1,21.5,6,192)
    tile-=cyl(0,0,.6,24.17,6,192)
    tile-=block(-27.6,0,.6,12,8,4)
    for a in [0,60,120,240,300]:
        tile+=spin(cyl(24.43,0,.5,.48,2.5,36),a)
    for a in [60,240]:
        tile+=spin(cyl(27.25,0,2.8,2.9,2.2),a)
        tile-=spin(cyl(27.25,0,.7,.83,6),a)
    return tile
def well(x,y,z,dia=magnet):
    # open from above. Straight sides plus entry taper
    return cyl(x,y,z,dia/2,2.2)+M.cylinder(.38,dia/2,3.32,quality=64).translate((x,y,z+2.2))+cyl(x,y,z+2.58,3.32,3)
def cap(d=6.72):
    return cyl(0,0,0,d/2,.79)+M.cylinder(.32,d/2,2.98,quality=64).translate((0,0,.79))
def dockshell():
    d=hexagon(apothem,6.4)-up(hexagon(51.9,4),4)
    d-=up(M.cylinder(.7,51.9/math.cos(math.pi/6),52.6/math.cos(math.pi/6),quality=6),5.8)
    d-=block(0,0,1.1,24.36,74.36,7)
    # oversize inside corner clearance and crush ribs
    for i in [-1,1]:
        for j in [-1,1]:
            d-=cyl(11.85*i,36.85*j,1.1,.86,6)
            d+=cyl(i*12.40,21*j,1,.46,3)
            d+=cyl(i*8.5,37.4*j,1,.46,3)
        d-=block(0,46*i,1.6,10.8,21,6)
        d-=cyl(12*i,0,1.1,3.0,5)
    for a in angles:
        # mirrored access from underside of dock, 0.6 mm skin
        d-=spin(well(38,0,.6).rotate((180,0,0)).translate((0,0,4)),a)
    return d
dock=dockshell()
save('Dock - 4mm seat',dock)
save('Magnet plug - print 12',cap())
for d in [6.64,6.8]:save('Optional plug %.2f'%d,cap(d))
for a in angles:
    m=spin(cyl(38,0,.6,3,2),a)
    plug=spin(cap().translate((38,0,2.81)),a)
    assert (m^plug).volume()<.001
    assert (dock^m.rotate((180,0,0)).translate((0,0,4))).volume()<2.1
    assert (dock^plug.rotate((180,0,0)).translate((0,0,4))).volume()<2.1
# Print keeper broad face down. Once inverted the toe reaches the PCB.
clamp=block(-2,0,0,10,5.6,1.6)+block(-5.7,0,1.5,2.5,5.6,2.8)
clamp-=cyl(0,0,-1,1.15,6)
save('Receiver clamp - print 2',clamp)
sample=block(0,0,0,54,14,4)
for i,dia in enumerate([5.9,6,6.1,6.2]):
    x=-19.5+13*i
    sample-=well(x,0,.6,dia)
    for k in range(i+1):sample-=cyl(x-3+2*k,-5.25,3.35,.6,1.5)
save('Magnet gauge - 590 600 610 620',sample)
# small full diameter receiver and 24mm wide dock belt
tray=read_mesh('Controller cradle V6.1')
keeper=read_mesh('LCD keeper V6.1')
def mounted(h):
    tile=buildbase(h)
    return [tile,up(full,h),keeper.translate((8,-10,h-9.4)),up(tray,7),
      (cyl(8,-10,h-7.1,18.75,7)+block(8,7.5,h-7.1,15,7.5,7)+block(8,-26,h-12,21,11,5)),
      block(0,36.85,12.6,18,22.5,1.6)+block(0,46,9.2,9,6,3.4)+block(7.62,36.85,6.4,2.54,20.32,16)+block(-7.62,36.85,6.4,2.54,20.32,16),
      cyl(0,0,.6,24,1.6,192),block(-16,0,2.2,23,6,3.6)]+[spin(clamp.rotate((180,0,0)).translate((27.25,0,6.6)),a) for a in (60,240)]
pcb=block(0,0,1.1,24,74,1)
ports=block(0,-35,2.1,8.6,16,5.8)+block(0,35,2.1,8.6,16,5.8)
springs=block(-1,0,2.1,5.2,3,2.5)+block(-1,16,2.1,5.2,3,2.5)
wire=block(0,0,2.1,4,115,1.55)-block(0,0,1,6,86,4)
print('dock rib interference volume', (dock^pcb).volume())
assert (dock^pcb).volume()<.3
assert (dock^(ports+wire+springs)).volume()<.001
for h in (25,30):
    items=mounted(h);tile=items[0]
    for aa in angles:
        assert (tile^spin(cyl(38,0,.6,3,2),aa)).volume()<2.1
        assert (tile^spin(cap().translate((38,0,2.81)),aa)).volume()<2.1
    for i,obj in enumerate(items):
        for j,q in enumerate(items[:i]):
            v=(obj^q).volume()
            if (i,j)==(6,0):print('receiver rib interference',v);assert v<.3
            elif v>.0001:raise ValueError((i,j,v))
    for a in angles:
        for i,obj in enumerate(items):
            assert (spin(up(obj,4),a)^(dock+pcb+ports+springs+wire)).volume()<1e-4,(a,i)
    save('Tile base '+str(h)+'mm',tile)
save('Receiver fit gauge',tile^cyl(0,0,0,31,6,120))
save('Dock fit gauge',dock^block(0,0,0,32,81,4))
