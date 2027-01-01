import sys
from build import *
from itertools import combinations
def read(path):
    t=np.fromfile(path,dtype=[('n','3f'),('t','(3,3)f'),('x','u2')],offset=84)['t']
    v,f=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
    o=M(Mesh(np.ascontiguousarray(v),np.ascontiguousarray(f.reshape(-1,3),dtype=np.uint32)))
    assert o.status().name=='NoError'
    return o
def check(u,v,desc,tol=.0002):
    a,b=u.bounding_box(),v.bounding_box()
    if any(a[i]>=b[i+3] or b[i]>=a[i+3] for i in range(3)):return
    o=u^v
    assert o.volume()<tol,(desc,o.volume(),o.bounding_box())
def load(n):return read(root/(n+'.stl'))
parts=root.parent
pos,seams,coast=layout()
print('clockwise',[(round(x),round(y),a,l,r) for x,y,a,l,r in coast[:6]])
docks=[spin(place(load('Triple-'+'ABC'[i%3]),141.75,-h),i*60) for i in range(6)]+[load('Center')]
sys.path.insert(0,str(root.parent/'Coast'))
from check import around
from coast import names
banks=list(around({n:read(root.parent/'Coast'/(n+'.stl')) for n in names}))
for (i,u),(j,v) in combinations(enumerate(docks+banks),2):check(u,v,(i,j),.01)
print('seven modules and 12 frame parts')
keys=[]
for x,y,a,*rest in seams+coast:
    for t in [-15,15]:
        k=at(place(load('Key-Close'),0,t),x,y,a)
        for j,u in enumerate(docks+banks):check(u,k,(j,x,y,a,t))
        for z in keys:check(z,k,'adjacent keys')
        keys.append(k)
print(len(keys),'keys')
base=read(parts/'ESP32-integral/03-Integrated-base.stl')
board=block(0,0,1.1,24,74,1)
spring=block(-1,0,2.1,5.2,3,2.5)+block(-1,16,2.1,5.2,3,2.5)
port=block(0,35,2.1,8.6,16,5.8)
cover=place(up(load('Cable-cover'),3),0,50.4)
lead=M.batch_hull([block(0,43.05,2.1,4,.1,1.55),block(0,47.3,1.21,4,.1,1.55)])+block(0,61,1.21,4,27.5,1.55)
for a in angles:
    check(spin(up(base,4),a),cover+lead+port+spring+board+load('Center'),'base')
for (x,y),i in pos.items():
    fixture=place(spring+cover+spin(cover,180)+port+spin(port,180),x,y)
    assert abs((place(board,x,y)^docks[i]).volume()-(board^original).volume())<.0002 # stock crush ribs
    for j,sub in enumerate(docks+banks):check(sub,fixture,('power',i,j,x,y))
    for a in [0,180]:
        internal=(x,y+(2*h if a==0 else -2*h)) in pos or any(abs(x-u)<.01 and abs(y+(2*h if a==0 else -2*h)-v)<.01 for u,v in pos)
        route=at(lead ^ block(0,0,0,10,2*h,8) if internal else lead,x,y,a)
        check(route,fixture,'cover')
        check(route,docks[i],'floor')
        for bank in banks:check(route,bank,'arch')
print('all 38 cable exits, covers, six base orientations')
