from pathlib import Path
import math, sys, struct, zipfile
import numpy as np
from collections import Counter
root = Path(__file__).resolve().parents[1]/'STL'

from manifold3d import Manifold as M

side = 63
apothem = side*math.sqrt(3)/2
magnet=6.0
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
    assert obj.status().name=='NoError' and (name.startswith("Color/") or len(obj.decompose())==1)
    mesh=obj.to_mesh()
    p=mesh.vert_properties[:,:3]
    triangles=p[mesh.tri_verts]
    normals=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
    lengths=np.linalg.norm(normals,axis=1)
    assert lengths.min()>0
    normals/=lengths[:,None]
    edges=Counter()
    with ((root.parent if name.startswith('Color/') else root)/(name+'.stl')).open('wb') as f:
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

def up(o,z):return o.translate((0,0,z))
clips=[(30,26.0),(150,-26.0),(210,26.0),(330,-26.0)]
def edge(o,a,t):return spin(o.translate((0,t,0)),a)
def section(points,width):
    return CrossSection([np.asarray(points)]).extrude(width).rotate((90,0,0)).translate((0,width/2,0))
def key(drop=.0):
    p=[(49.7,9.94),(50.6,9.09+drop),(51.13,9.55),(53.98,9.55),(54.25,9.82),(54.25,22.62),(53.99,22.88),(51.12,22.88),(50.96,22.72),(50.96,21.55),(51.17,21.35),(52.02,21.35)]
    for a in range(85,-1,-5):
        p.append((52.02+.46*math.cos(math.radians(a)),20.89+.46*math.sin(math.radians(a))))
    for a in range(0,-91,-5):
        p.append((51.71+.77*math.cos(math.radians(a)),12.97+.77*math.sin(math.radians(a))))
    p.extend([(50.05,12.2),(49.7,11.85)])
    return section(p,8)
def keycut():
    return block(54.3,0,9.4,4.36,8.55,12)+block(52.7,0,9.4,6.65,8.55,3.0)+block(50.6,0,8.85,1.65,8.55,1.6)+block(54.3,0,8.0,2.6,5.6,2.2)
def lidcut():
    return block(54,0,-1,4.12,8.6,6)+block(53,0,1.2,4.4,8.6,5)
def roadslot():
    return block(apothem,0,1.8,7.4,42.2,6)
for name,drop in [('Side clip - print 4',0),('Side clip - light',.15),('Side clip - firm',-.09)]:
    save(name,key(drop).rotate((-90,0,0)).translate((-52,16,4)))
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
    tile-=block(0,52,5.9,19,16,10.0)
    for side in [-1,1]:
        x=14*side
        tile+=cyl(x,39.5,2.7,3.55,2.7)
        tile-=cyl(x,39.5,.85,.83,8)
        for y in (-10,10):
            for j in (-1,1):
                xx=39*side+j*3
                tile+=block(xx,y,2.8,1.4,6,4.6)
                tile+=block(xx-j*.42,y,7.3,2.24,6,.9)
    for z in (7.4,height-4):
        tile-=(hexagon(56,1.05)-hexagon(54,2)).translate((0,0,z))
    for a,t in clips:tile-=edge(keycut(),a,t)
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
    for a in [55,240]:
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


for a,t in clips:lid-=edge(lidcut(),a,t)
for a in range(30,360,60):lid-=spin(roadslot(),a)
# Header tunnels under rear ridge. Roof bridges span 7.4, not 25 mm.
for x in (-7.62,7.62):
    mountain+=M.hull_points(np.array([(x+i*dx,y,z) for i in [-1,1] for dx,y0,y1,z in [(9.5,17,49.42,2.7),(5.6,21,49.1,13.9),(2.9,26,44,17.1)] for y in (y0,y1)]))
for args in [(-8,37,15,13,23,-3,16),(7,36,13,12,22,2,18),(0,42,11,7,18,-2,16)]:
    mountain+=peak(*args)
def relief(obj):
    for x in [-7.62,7.62]:
        obj-=block(x,35.6,-1,7.4,25.0,13)
    return obj
def cut(obj):
    obj-=cyl(*screen,-1,16.8,4,160)
    obj-=M.cylinder(10,16.8,26.8,quality=160).translate((*screen,2.8))
    for a in [-25,90,205]:
        x,y=8+23*math.cos(math.radians(a)),-10+23*math.sin(math.radians(a))
        obj-=cyl(x,y,-1,.83,6.6)
    return relief(obj)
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
# Broad one-colour feet replace the separate 2.36 mm grey stems.
# A continuous profile avoids unsupported shelves between the boughs.
def fir(h):
    H=2.5+.90*h
    r=3.55+.135*(h-8)
    profile=[(0,0),(.84*r,0),(r,.12*H),(.68*r,.33*H),
             (.88*r,.43*H),(.54*r,.61*H),(.74*r,.71*H),(.8,H),(0,H)]
    for (r0,z0),(r1,z1) in zip(profile[1:-2],profile[2:-1]):
        assert r1-r0 <= .85*(z1-z0)
    return CrossSection([np.array(profile)]).revolve(quality=12)

pine=M()
trees=[(-46,2,16),(-44,-7,11),(-40,15,18),(-38,-19,10),(45,7,13),(39,19,17),(34,29,12),(46.2,-4,10),(-26,38,11),(-19,42,14),(19,42,12),(-8,-41,9),(1,-44.8,12),(10,-45.4,8)]
for x,y,h in trees:
    pine+=fir(h).translate((x,y,3))
for size,h in [('small',8),('medium',12),('large',18)]:
    save('Fir repair - '+size,fir(h))
test=block(0,0,0,34,13,1.6)
for x,h in [(-11,8),(-1,12),(10,18)]:
    test+=fir(h).translate((x,0,1.6))
save('Fir strength sample',test)
for x,y,h in [(38,-12,10),(41,-10,7),(35,-16,6),(31,-29,6),(26,-33,4),(-23,4,9),(-20,7,12),(-42,-11,6)]:
    timber+=cyl(x,y,2.85,2.25,h,5)+M.cylinder(2.6,2.25,.45,quality=5).translate((x,y,2.85+h))
timber+=up(hexagon(50.7,.74)-hexagon(49.5,1),2.87)
stone+=block(-31,-6,2.8,10.9,11.2,.85)
stone=cut(stone)^up(hexagon(49.15,60),3)
pine=(pine-stone)^up(hexagon(49.1,60),3)
timber=(timber-stone-pine)^block(0,0,3,150,150,60)
# Corner platforms are sectors of one common circular recess
clear=M();lip=M()
for a in angles:
    clear+=spin(cyl(63,0,2.85,10.32,50,100),a)
    lip+=spin(cyl(63,0,3,10.1,1.25,100)-cyl(63,0,2.9,9.0,2,100),a)
lip=lip^up(hexagon(apothem-.18,3),2)
for a,t in clips:lip-=edge(lidcut(),a,t)
stone-=clear;pine-=clear;timber=(timber-clear)+lip
# irregular snow line
snowmask=block(0,0,24,140,140,40)
for x,y,r0,z0 in [(-8,23,15,19),(15,20,9,20),(-26,12,9,19),(-30,2,7,18)]:
    snowmask+=M.cylinder(14,1,r0*1.85,quality=11).translate((x,y,z0))
snow=stone^snowmask
rock=stone-snow
colors=[ground+pine,rock,timber,snow]
full=ground+stone+pine+timber
assert len(full.decompose())==1,[(x.volume(),x.bounding_box()) for x in full.decompose()[1:]]
save('Summit 8.1 - single material',full)
for name,obj in zip(['Meadow','Slate','Ochre','Snow'],colors):save('Color/'+name,obj)

dock=dockshell()
clamp=read_mesh('Receiver clamp - print 2')
assert (dock-read_mesh('Dock - 4mm seat')).volume()<.005
tray=read_mesh('Controller cradle V6.1')
keeper=read_mesh('LCD - 6.2 mm pocket')
def display(h):
    # Installed, 6.0 mm face-to-fitting height. Component depths are nominal.
    module=cyl(8,-10,h-3.9,18.75,3.9)+block(8,7.5,h-3.9,15,8.3,3.9)
    module+=block(8,-26,h-12,21,11,8.2)
    for sx in [-1,1]:
        for sy in [-1,1]:
            module+=cyl(8+sx*13.45,-10+sy*9.4,h-6,1.75,2.2)
    return module
def mounted(h):
    tile=buildbase(h)
    return [tile,up(full,h),keeper.translate((8,-10,h-9.4)),up(tray,5.4),
      display(h),
      block(0,36.85,11.0,18,22.5,1.6)+block(0,46,7.6,9,6,3.4)+block(7.62,36.85,4.8,2.54,20.32,16)+block(-7.62,36.85,4.8,2.54,20.32,16),
      cyl(0,0,.6,24,1.6,192),block(-16,0,2.2,23,6,3.6)]+[spin(clamp.rotate((180,0,0)).translate((27.25,0,6.6)),a) for a in (55,240)]
pcb=block(0,0,1.1,24,74,1)
ports=block(0,-35,2.1,8.6,16,5.8)+block(0,35,2.1,8.6,16,5.8)
springs=block(-1,0,2.1,5.2,3,2.5)+block(-1,16,2.1,5.2,3,2.5)
wire=block(0,0,2.1,4,115,1.55)-block(0,0,1,6,86,4)

def paving(x,y,z,w,d,h,k,bevel):
    return M.hull_points(np.array([(x+a*(ww/2-j),y+b*(dd/2-k+j),zz) for zz,ww,dd in [(z,w,d),(z+h-bevel,w,d),(z+h,w-2*bevel,d-2*bevel)] for a in (-1,1) for b in (-1,1) for j in (0,k)]))
road=paving(0,0,0,6.4,40.8,3.35,.65,.32)
for i in range(7):
    road+=paving(0,(i-3)*5.7,3.1,5.76,5.32,1.30,.47,.48)
save('Road - 40.8 x 6.4',road)
h=20
pieces=mounted(h)
tile=pieces[0]
keys=[edge(key(),a,t) for a,t in clips]
seat=up(road,21.8).translate((apothem,0,0))
roads=[spin(seat,a) for a in range(30,360,60)]
boots=[block(x,36.85,20.8,5.6,22.0,10.2) for x in (-7.62,7.62)]
parts=pieces+keys+roads+boots
for i,obj in enumerate(parts):
 for j,other in enumerate(parts[:i]):
    v=(obj^other).volume()
    if (i,j)==(6,0):assert v<.3
    elif v>.0001:raise ValueError(('collision',i,j,v))
for a in angles:
    for i,obj in enumerate(pieces):
        assert (spin(up(obj,4),a)^(dock+pcb+ports+springs+wire)).volume()<1e-4,(a,i)
save('Base 20mm - D600',tile)
# coupon pair contains one complete edge and its clip socket
cliparea=block(50,0,-1,15,62.4,30)
for name,obj in [('Base edge sample',tile),('Lid edge sample',lid)]:
    small=((spin(obj,-30)^cliparea)).translate((-49,0,0))
    save(name,small)
print('volume change',sum(p.volume() for p in colors)-full.volume())

# Original alpine markers, both sit on the same 16.4 mm disc.
def plinth():
    return cyl(0,0,0,8.2,1.45,80)+M.cylinder(.6,8.2,7.6,quality=80).translate((0,0,1.45))
def hall(x,y,w,d,z):
    # joined gables with a stepped eave and window relief
    obj=block(x,y,1.95,w,d,z-1.95)
    obj+=section([(-w/2-.55,z-.16),(w/2+.55,z-.16),(w/2+.55,z+.38),(0,z+w*.43),(-w/2-.55,z+.38)],d+1.15).translate((x,y,0))
    for k in (-1,1):
        for j in [-.23,.23]:obj-=block(x+k*w/2,y+d*j,z-3.1,1.1,1.45,1.85)
    obj-=block(x,y-d/2,1.94,1.85,1.35,3.25)
    obj-=cyl(0,0,0,.79,1.6,16).rotate((90,0,0)).translate((x,y-d/2+.5,z+.92))
    for i in [-1,1]:obj+=block(x+i*(w*.5-.4),y-d/2,2,.76,.6,z-2)
    return obj
house=plinth()+hall(0,0,9.8,8.0,8.6)+block(3,1.45,8,1.7,1.85,4.9)
save('Settlement - alpine lodge',house)
city=plinth()+hall(-2.5,-.55,6.8,8.1,9.4)
tower=block(3.15,1,1.94,5.3,6,12.75)+block(3.15,1,13.65,6.45,6.95,1.15)
tower+=spin(M.cylinder(5.2,4.5,.65,quality=4),45).translate((3.15,1,14.78))
for sign in [-1,1]:
    tower-=block(3.15,1+sign*3,10.2,1.45,1.3,2.4)
    tower-=block(3.15+sign*2.65,1,10.2,1.3,1.45,2.4)
tower-=block(3.15,-2,2,2.1,1.4,4.05)
city+=tower
save('City - tower hall',city)
for piece in (house,city):
    for a in angles:
        pos=spin(piece.translate((63,0,23)),a)
        for obj in [pieces[1]]+keys+roads:
            assert (obj^pos).volume()<1e-5
# Check a three-way junction with each choice of lid orientation on each sector.
def at_corner(o,n):return spin(o.translate((-63,0,0)),n)
junction_roads=[at_corner(roads[0],a) for a in (0,120,240)]
for n in (0,120,240):
    for a in angles:
        for obj in [pieces[1],*keys]:
            sector=at_corner(spin(obj,a),n)
            for r in junction_roads:
                assert (sector^r).volume()<1e-4
for idx,k in enumerate(keys):
    for dist in (.4,1.2,2,3,4,5):
        a,t=clips[idx]
        test=edge(key().translate((dist,0,0)),a,t)
        assert (test^pieces[1]).volume()<1e-5
        overlap=(test^tile)
        if overlap.volume()>1e-5:assert overlap.bounding_box()[5]<=9.401,overlap.bounding_box()
print('Dock, lid, clip and three-way road junction checks passed')
# compact sector coupon for a 3-way junction
sample=(full^block(59,0,0,17,29,5)).translate((-56,0,0))
save('Junction sample - print 3',sample)
# Independent boundary fillers at the outside of one tile edge.
# An endpoint shared by 1 land tile requires two 120 degree sectors,
# an endpoint shared by 2 land tiles requires two 60 degree sectors.
def bank(left,right):
    slope=lambda m: (1 if m==1 else -1)/math.sqrt(3)
    outline=np.array([(x,sign*(31.5-.28+slope(n)*x)) for x,n,sign in [(.18,left,-1),(14,left,-1),(14,right,1),(.18,right,1)]])
    o=CrossSection([outline]).extrude(27)
    rim=M()
    for s in [-1,1]:
        rim+=cyl(0,31.5*s,26.9,10.1,1.35,100)-cyl(0,31.5*s,26,9,3,100)
    o+=rim^CrossSection([outline]).extrude(29)
    o-=block(0,0,25.8,7.4,42.2,4)
    o-=block(7,0,-1,17,11,7.5)
    return o
for e1 in [1,2]:
    for e2 in [1,2]:
        strip=bank(e1,e2)
        save('Shore '+str(e1)+'-'+str(e2),strip)
        assert (strip^up(road,25.8)).volume()<1e-5
        for a in [-1,1]:
            for o in [house,city]:
                assert (strip^o.translate((0,a*31.5,27))).volume()<1e-5
for n in [1,2]:
    first=bank(1,n).translate((0,-31.5,0))
    second=spin(bank(n,1).translate((0,31.5,0)),(60 if n==1 else -60))
    assert (first^second).volume()<1e-5
assert (pieces[0]^block(0,52,6.45,15,8,5.7)).volume()<.0001
assert abs(sum(p.volume() for p in colors)-full.volume())<.0001
print('Shore and cable clearances passed')
