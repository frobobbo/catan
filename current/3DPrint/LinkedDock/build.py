from pathlib import Path
import numpy as np, math, struct
from manifold3d import Manifold as M, Mesh
from collections import Counter
root=Path(__file__).resolve().parent
dock_export=True
s=(root.parent/'Lid/Source/build.py').read_text('utf8')
exec(s[s.index('side = 63'):s.index('def read_mesh')])
exec(s[s.index('def well('):s.index('import random')])
def up(obj,z):return obj.translate((0,0,z))
h=apothem
xyz=[(0,0),(94.5,h),(94.5,-h)]
def place(obj,x,y):
    return obj.translate((x,y,0))
def triple():
    # Trace the exterior once to eliminate coincident faces on the three seams.
    import manifold3d as md
    poly=[(-63,0),(-31.5,-h),(31.5,-h),(63,-2*h),(126,-2*h),(157.5,-h),(126,0),(157.5,h),(126,2*h),(63,2*h),(31.5,h),(-31.5,h)]
    return md.CrossSection([np.array(poly)]).extrude(6.4)
# Use a larger cutting blank so the slots open cleanly right through the rim.
def cutters():
    global apothem
    apothem=h+1.5
    cut=hexagon(apothem,6.4)-dockshell()
    apothem=h
    return cut
cut=cutters()
original=dockshell()
from manifold3d import CrossSection as CS
import json
# Local X points outward, local Y runs along an edge.
def at(o,x,y,a):
    return place(spin(o,a),x,y)
def rot(x,y,a):
    t=math.radians(a)
    return x*math.cos(t)-y*math.sin(t),x*math.sin(t)+y*math.cos(t)
def butterfly(clearance=0):
    p=CS([np.array([(-7,-5),(-5.5,-5),(0,-2.7),(5.5,-5),(7,-5),(7,5),(5.5,5),(0,2.7),(-5.5,5),(-7,5)])])
    if clearance: p=p.offset(-clearance)
    return p
def key(c):
    # Relief on the bed side and a chamfer at the insertion face
    p=butterfly(c)
    small=butterfly(c+.22)
    def taper(z,reverse):
        a,b=(p,small) if reverse else (small,p)
        # build each half separately to preserve the narrow waist
        return sum([M.batch_hull([up((a^half).extrude(.02),z),up((b^half).extrude(.02),z+.18)]) for half in halves],M())
    halves=[CS.square((8,12),center=True).translate((i*4,0)) for i in (-1,1)]
    return taper(0,False)+up(p.extrude(1.6),.1)+taper(1.6,True)
socket=up(butterfly().extrude(2.3),-.3)
pair=sum([place(socket,0,i) for i in (-15,15)],M())
# 1.1 mm floor under lead. Two short ledges carry each cover below the 4 mm seat.
throat=block(0,49.3,1.1,10.8,13.6,6)+block(0,50.4,3,16.6,5.6,5)
throat+=spin(throat,180)
lid=block(0,0,0,16,5,.8)
# extraction notch in the center of one long side
lid-=cyl(0,2.5,-.2,1.45,1.5)
def boundary(points):
    for x,y in points:
        for a in range(30,360,60):
            dx,dy=rot(h,0,a)
            if any(math.hypot(x+2*dx-u,y+2*dy-v)<.01 for u,v in points):continue
            yield (x+dx,y+dy,a)
def make(i):
    group=xyz if i!=6 else [(0,0)]
    obj=triple() if i!=6 else hexagon(h,6.4)
    for x,y in group:
        obj-=at(cut+throat,x,y,-60*i)
    for x,y,a in boundary(group):
        obj-=at(pair,x,y,a)
    return obj
def test_arch(left,right):
    slope=lambda m:(1 if m==1 else -1)/math.sqrt(3)
    outline=np.array([(x,sign*(31.5-.28+slope(n)*x)) for x,n,sign in [(.18,left,-1),(20,left,-1),(20,right,1),(.18,right,1)]])
    path=CS([outline])
    o=path.extrude(27)
    for sign in [-1,1]:
        o+=(cyl(0,31.5*sign,26.9,10.1,1.35,100)-cyl(0,31.5*sign,26,9,3,100))^path.extrude(29)
    o-=block(0,0,25.8,7.4,42.2,4)
    o-=block(10,0,-1,23,12,7.5)
    o-=pair
    return o
def layout():
    cells={(0,0):6}
    for i in range(6):
        for x,y in xyz:
            X,Y=rot(x+94.5,y-h,i*60)
            cells[round(X/94.5),round(Y/h)]=i
    assert len(cells)==19
    pos={(k*94.5,l*h):v for (k,l),v in cells.items()}
    seams=[];coast=[]
    for (X,Y),i in pos.items():
        for x,y,a in boundary([(X,Y)]):
            nb=cells.get((round((2*x-X)/94.5),round((2*y-Y)/h)))
            if nb is None:
                def land(t):
                    u,v=rot(0,t,a)
                    return sum(math.hypot(x+u-p,y+v-q)<63.01 for p,q in pos)
                coast.append((x,y,a,land(-31.5),land(31.5)))
            elif nb>i:seams.append((x,y,a))
    assert len(seams)==24 and len(coast)==30
    coast.sort(key=lambda p:-((math.atan2(p[1],p[0])-math.pi/2-.001)%(2*math.pi)))
    return pos,seams,coast
if __name__=='__main__':
    pos,seams,coast=layout()
    print(Counter((l,r) for x,y,a,l,r in coast))
    for i,n in [(0,'Triple-A'),(1,'Triple-B'),(2,'Triple-C'),(6,'Center')]:
        obj=make(i)
        save(n,place(obj,-47.25 if i!=6 else 0,0))
    for c,n in [(.1,'Close'),(.18,'Standard'),(.28,'Easy')]:
        save('Key-'+n,key(c))
    save('Cable-cover',lid)
    save('Dock-test-print-two',place(make(6)^block(0,h-7.5,-1,48,16,10),0,-h+7.75))
    save('Water-test',test_arch(1,1)^block(10,0,-1,24,48,10))
