"""Rigid integrated ESP32 support and four-bolt keeper for 20 mm shell."""
from pathlib import Path
import math, struct
from collections import Counter
import numpy as np
from manifold3d import Manifold as M, Mesh

root=Path(__file__).resolve().parent
def box(x,y,z,w,d,h):
    return M.cube((w,d,h)).translate((x-w/2,y-d/2,z))
def cyl(x,y,z,r,h):
    return M.cylinder(h,r,quality=64).translate((x,y,z))
def up(m,z):
    return m.translate((0,0,z))
def export(name,obj):
    assert obj.status().name=='NoError' and len(obj.decompose())==1
    mesh=obj.to_mesh()
    tri=mesh.vert_properties[:,:3][mesh.tri_verts]
    normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    length=np.linalg.norm(normals,axis=1)
    assert length.min()>1e-8
    edges=Counter()
    with (root/(name+'.stl')).open('wb') as out:
        out.write(name.encode().ljust(80,b' ')+struct.pack('<I',len(tri)))
        for n,t in zip(normals/length[:,None],tri):
            out.write(struct.pack('<12fH',*n,*t.flatten(),0))
            a,b,c=map(tuple,t)
            edges.update(((a,b),(b,c),(c,a)))
    assert all(n==1 and edges[b,a]==1 for (a,b),n in edges.items())
    print(name,len(tri),obj.bounding_box())

def release_geometry():
    # Regenerate the original assembly in isolation for fit tests.
    import runpy
    return runpy.run_path(str(root.parent/'Lid/Source/build.py'))

def board_assembly():
    pcb=box(0,36.85,5.6,18,22.5,1.6)+box(0,46,2.2,9,6,3.4)
    pins=M()
    leads=M()
    for s in (-1,1):
        pcb+=box(7.62*s,36.85,2.2,2.54,20.32,7.4)
        for i in range(8):
            y=27.96+2.54*i
            pins+=box(s*10.62,y,9.9,6.64,.64,.64)+box(s*7.62,y,9.5,.64,.64,.8)
            leads+=box(s*17,y,8.95,15,2.5,2.54)
    return pcb,pins,leads

def check(a,b,name):
    overlap=a^b
    assert overlap.volume()<.0001,(name,overlap.volume(),overlap.bounding_box())

axes=[(s*x,y) for s in [-1,1] for x,y in [(8.85,24.85),(12.45,51.65)]]
def build():
    m=release_geometry()
    base=m['pieces'][0]-box(0,52,3.45,19,16,20)-box(0,53,10.6,31.6,10,15)
    bed=box(0,37.85,2.8,24,22.3,3.4)
    bed+=box(0,25.4,2.8,22.6,2.8,7.8)
    for s in [-1,1]:
        bed+=cyl(s*8.85,24.85,2.8,3,7.8)
        bed+=box(s*10.99,37.4,2.8,3.22,23.2,7)
        bed+=box(s*8.95,50.8,3.1,2.2,1.8,7.5)
        for y in [29.5,42.5]:
            bed+=box(5.17*s,y,6,1.28,3,2.6)
        bed-=box(7.62*s,38.35,4.65,3.85,21.4,8)
        bed-=cyl(s*15.63,22.32,0,3.8,20)
    bed-=box(0,38.35,8.6,18.76,23.1,10)
    bed-=box(0,35,2,10.8,20.2,2.6)
    bed-=box(0,47,4.6,10.2,8.5,8)
    bed-=box(0,50,3.45,15.7,2.5,10)
    bed-=cyl(0,0,0,24.55,20)
    base+=bed
    cap=box(0,25,10.6,22.8,5.4,7)+box(0,51.6,10.6,30.9,5.24,7)
    cap+=box(0,38,14,7.6,27,3.6)
    for y in [27.55,49.15]:
        cap-=box(0,y,10,10.8,2,4)
    holes=M()
    heads=M()
    for x,y in axes:
        holes+=cyl(x,y,5,.83,8)
        cap-=cyl(x,y,10,1.2,9)
        heads+=cyl(x,y,17.6,2,1.7)
    base-=holes
    test=base^box(0,38,0,52,35,25)
    return m,base,cap,heads,test

if __name__=='__main__':
    m,base,cap,heads,test=build()
    pcb,pins,leads=[a.translate((0,1.5,3)) for a in board_assembly()]
    plate=cap+heads+pcb+pins+leads
    check(plate,base,'shell')
    check(cap,pcb+pins+leads,'cap')
    check(base+cap,box(0,54,4.05,15,10,5.7),'plug')
    for h in np.linspace(0,12,13):
        check(up(pcb+pins,h),base,'entry')
        check(up(cap,h),base+pcb+pins+leads,'drop')
    for x,y in axes:check(cyl(x,y,10.6,2.3,25),pins+leads+pcb,'driver')
    for obj in [*m['pieces'][1:3],m['pieces'][4],*m['pieces'][6:],*m['keys']]:
        check(plate+(base-m['pieces'][0]),obj,'parts')
    for a in range(0,360,60):
        check(up(base+plate,4).rotate((0,0,a)),m['ports']+m['dock']+m['wire']+m['pcb']+m['springs'],'dock')
    for f in (root.parent/'Terrain').glob('*/*single material.stl'):
        if 'Desert' in f.name:continue
        ts=np.fromfile(f,dtype=[('n','3f'),('t','(3,3)f'),('x','u2')],offset=84)['t']
        vs,ids=np.unique(ts.reshape(-1,3),axis=0,return_inverse=True)
        top=M(Mesh(np.ascontiguousarray(vs),np.ascontiguousarray(ids.reshape(-1,3),dtype=np.uint32)))
        check(plate,up(top,20),f.name)
    export('01-Fit-section',test)
    export('02-Keeper',up(cap.rotate((0,180,0)),17.6))
    export('03-Integrated-base',base)
