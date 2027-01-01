"""V8.1 LCD retrofit. Run with Python, numpy and manifold3d 4."""
from pathlib import Path
import math, struct
from collections import Counter
import numpy as np
from manifold3d import Manifold as M, Mesh

source=Path(__file__).resolve().parents[1]
here=source.parent/'Hardware'
def read(p):
    t=np.fromfile(p,dtype=[('n','3f'),('t','(3,3)f'),('x','u2')],offset=84)['t']
    v,i=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
    return M(Mesh(np.ascontiguousarray(v),np.ascontiguousarray(i.reshape(-1,3),dtype=np.uint32)))
def write(name,obj,count=1):
    assert obj.status().name=='NoError' and len(obj.decompose())==count
    mesh=obj.to_mesh()
    tri=mesh.vert_properties[:,:3][mesh.tri_verts]
    normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    length=np.linalg.norm(normals,axis=1)
    assert length.min()>1e-7
    edges=Counter()
    with (here/(name+'.stl')).open('wb') as out:
        out.write(name.encode().ljust(80,b' ')+struct.pack('<I',len(tri)))
        for n,t in zip(normals/length[:,None],tri):
            out.write(struct.pack('<12fH',*n,*t.flatten(),0))
            a,b,c=map(tuple,t)
            edges.update(((a,b),(b,c),(c,a)))
    assert all(n==1 and edges[b,a]==1 for (a,b),n in edges.items())
    print(name,len(tri),obj.bounding_box())

def box(x,y,z,w,d,h):
    return M.cube((w,d,h)).translate((x-w/2,y-d/2,z))
def disc(r,z,h):
    return M.cylinder(h,r,quality=160).translate((0,0,z))

lid=read(source/'Summit 8.1 - single material.stl')
# Original outer contour, screw axes, tab and cable openings.
outer=disc(21.6,0,9.4)
holes=M()
for angle in (-25,90,205):
    p=(23*math.cos(math.radians(angle)),23*math.sin(math.radians(angle)),0)
    outer+=disc(3.5,0,9.4).translate(p)
    holes+=disc(1.2,-1,12).translate(p)
outer-=holes

# x,y centre estimates scaled from Waveshare's outline photograph.
# https://www.waveshare.com/img/devkit/LCD/1.28inch-LCD-Module/1.28inch-LCD-Module-details-size.jpg
centres=[(sx*13.45,sy*9.4) for sx in (-1,1) for sy in (-1,1)]
def rod(x,y,r,z,h):
    return M.cylinder(h,r,quality=80).translate((x,y,z))
# 38.1 mm pocket and a small entry chamfer. No continuous PCB lip.
wall=outer-disc(19.05,-1,12)
wall-=M.cylinder(.55,19.05,19.60,quality=160).translate((0,0,8.9))
wall-=box(0,-20,-1,23.6,16,12)
wall-=box(0,16,.9,16.6,13,10)
def seats(depth):
    h=round(9.4-depth,2)
    pads=M()
    for x,y in centres:
        # Hole shows the location of the threaded insert. No screw goes in it.
        tip=rod(x,y,2.5,0,h)
        arm=(tip+rod(x*1.195,y*1.195,1.8,0,h)).hull()
        pads+=arm-rod(x,y,.95,-1,h+2)
    return pads

def keeper(depth):
    return wall+seats(depth)

def check(depth):
    m=keeper(depth)
    assert (m.translate((8,-10,-9.4))^lid).volume()<1e-5
    assert (m^holes).volume()<1e-5
    # Conservative full disc and tab plus 2.2 mm high fittings and
    # components in keep-out bands. Heights are trial values, not specifications.
    z=9.4-depth+.2
    pcb=disc(18.75,z+2.2,9.4-z-2.2)+box(0,17.5,z+2.2,15,8.3,9.4-z-2.2)
    features=box(0,-12,-2,20.8,23,z+4.2)
    for x,y in centres:
        features+=rod(x,y,1.75,z,2.2)
        assert (rod(x,y,1.75,0,.1)^m).volume()>.60
    for sign in [-1,1]:
        features+=box(sign*13.5,0,.25,4.5,12,z+1.95)
    for dx,dy in [(0,0),(.2,0),(-.2,0),(0,.2),(0,-.2)]:
        clash=m^(pcb+features).translate((dx,dy,0))
        assert clash.volume()<1e-5,(clash.volume(),clash.bounding_box())
    write(f'LCD - {depth:.1f} mm pocket',m)
if __name__=='__main__':
    check(6.2)
