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


from manifold3d import CrossSection
clips=[30,150,210,330]
def up(o,z):return o.translate((0,0,z))
full=read_mesh('OreTileV7/Summit - single material')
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
        tile-=spin(block(53,0,5.6,9,12.2,height),a)
        tile+=spin(latch(height),a)
    return tile
for h in [25,30]:
    base=buildbase(h)
    assert len(base.decompose())==1
    save('V7.1 Base '+str(h)+' mm',base)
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
    sample=(spin(tile,-30)^block(49,0,-1,19,25,40)).translate((-49,0,0))
    save('V7.1 Clip sample '+str(h)+' mm',sample)
    part=section(h,True)
    save('Repair tab '+str(h)+' mm',part.translate((-43.2,-3.12,0)))
    old=read_mesh('OreTileV7/Base '+str(h)+' mm')
    for a in clips:
        old-=spin(block(53,0,7.8,9,11.79,h),a)
    for a in clips:
        tab=spin(orient(part),a)
        assert (old^tab).volume()<1e-4
        assert (up(full,h)^tab).volume()<1e-4
        old+=tab
    for a in angles:assert (spin(up(old,8),a)^dock).volume()<1e-4
    assert (up(full,h)^old).volume()<1e-4
    assert len(part.decompose())==len(sample.decompose())==1
    print('repair clearances OK')
