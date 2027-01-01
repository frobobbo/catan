from coast import *
from itertools import combinations
def read(p):
    t=np.fromfile(p,dtype=[('n','3f'),('t','(3,3)f'),('x','u2')],offset=84)['t']
    v,f=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
    o=M(Mesh(np.ascontiguousarray(v),np.ascontiguousarray(f.reshape(-1,3),dtype=np.uint32)))
    assert o.status().name=='NoError'
    return o
def check(a,b,label):
    x,y=a.bounding_box(),b.bounding_box()
    if any(x[i]>=y[i+3] or y[i]>=x[i+3] for i in range(3)):return
    z=a^b
    assert z.volume()<.01,(label,z.volume(),z.bounding_box())
def load(n):return read(prev.root/(n+'.stl'))
def around(models):
    for j in range(6):
        yield spin(place(models['Harbor' if j%2==0 else 'Islets'],0,5*h),-60*j)
        yield spin(place(models[sides[j]],0,220.5),-30-60*j)
if __name__=='__main__':
    frame=list(around({n:read(here/(n+'.stl')) for n in names}))
    docks=[spin(place(load('Triple-'+'ABC'[i%3]),141.75,-h),i*60) for i in range(6)]+[load('Center')]
    for (i,u),(j,v) in combinations(enumerate(docks+frame),2):check(u,v,(i,j))
    pos,seams,coast=layout()
    parts=here.parent/'Playing pieces'
    road=up(read(parts/'Road - 40.8 x 6.4.stl'),25.8)
    buildings=[up(read(parts/(n+'.stl')),27) for n in ['Settlement - alpine lodge','City - tower hall']]
    for x,y,a,*rest in coast:
        for p in frame:
            check(p,at(road,x,y,a),'road')
            for t in [-1,1]:
                check(p,at(place(load('Key-Close'),0,t*15),x,y,a),'socket')
                for b in buildings:check(p,at(place(b,0,t*31.5),x,y,a),'seat')
            if a in [90,270]:check(p,at(block(45,0,1.2,90,8,4),x,y,a),'cable exit')
    print('Pass: 12 coasts, 7 modules, 60 keys, roads, buildings, 10 exits')
