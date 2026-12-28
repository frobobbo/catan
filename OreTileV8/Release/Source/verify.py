from pathlib import Path
from shapely.geometry import Point,LineString,box
from shapely.ops import unary_union
import gerbonara as g
import gerbonara.graphic_primitives as p
import csv,math
root=Path(__file__).resolve().parents[1]
def geom(layer):
    obj=Point().buffer(0)
    for op in layer.objects:
        for pr in op.to_primitives():
            if isinstance(pr,p.Circle):q=Point(pr.x,pr.y).buffer(pr.r,quad_segs=128)
            elif isinstance(pr,p.Rectangle):
                assert not pr.rotation
                q=box(pr.x-pr.w/2,pr.y-pr.h/2,pr.x+pr.w/2,pr.y+pr.h/2)
            elif isinstance(pr,p.Line):q=LineString([(pr.x1,pr.y1),(pr.x2,pr.y2)]).buffer(pr.width/2)
            else:raise ValueError(pr)
            obj=obj.union(q) if pr.polarity_dark else obj.difference(q)
    return obj
def components(sh):return list(sh.geoms) if hasattr(sh,'geoms') else [sh]
def read(name,w,h):
    folder=root/'Boards'/name
    z=g.LayerStack.open(folder/(name+'-Gerbers.zip'))
    ex=list(z.drill_layers);assert len(ex)==1
    holes=[(pt.x,pt.y) for pt in ex[0].objects if pt.aperture.plated and pt.aperture.diameter==.4]
    assert len(holes)==len(ex[0].objects)==(3 if name=='Dock' else 2)
    def check(a,b):return abs(a-b)<1e-5
    assert all(check(u,v) for e,f in zip(z['mechanical','outline'].bounding_box(),[(-.05,-.05),(w+.05,h+.05)]) for u,v in zip(e,f))
    outline=box(0,0,w,h) if name=='Dock' else Point(24,24).buffer(24,quad_segs=200)
    t,b,tm,bm,pa,si=[geom(z[i,j]) for i,j in [('top','copper'),('bottom','copper'),('top','mask'),('bottom','mask'),('top','paste'),('top','silk')]]
    assert outline.buffer(-.29).covers(t.union(b))
    assert tm.contains(pa) and t.contains(pa)
    assert len(components(pa))==len(components(tm))==(10 if name=='Dock' else 2)
    assert si.distance(tm)>.10,(name,si.distance(tm))
    copper=components(t)+components(b);nt=len(components(t));ids=list(range(len(copper)))
    for xy in holes:
        pts=[i for i,shape in enumerate(copper) if shape.contains(Point(*xy).buffer(.49))]
        assert len(pts)==2 and pts[0]<nt<=pts[1]
        lo,hi=map(ids.__getitem__,pts);ids=[lo if q==hi else q for q in ids]
    def net(x,y,side=0):
        q=[ids[k] for k,v in enumerate(copper) if (k>=nt)==side and v.contains(Point(x+w/2,y+h/2))]
        assert len(q)==1,(x,y);return q[0]
    if name=='Dock':
        pos=[net(-1,-28.8),net(1,28.8),net(-1,0)]
        neg=[net(1,-28.8),net(-1,28.8),net(-1,16)]
        floating={net(x,y) for x in [-3.35,3.35] for y in [-34.6,34.6]}
        assert len(floating)==4
    else:
        pos=[net(-8,-1.27),net(0,0,1)]
        neg=[net(-8,1.27)]+[net(16*math.cos(a*math.pi/3),16*math.sin(a*math.pi/3),1) for a in range(6)]
        floating=set()
        assert bm.contains(Point(24,24).buffer(5.95)) and bm.contains(Point(24,24).buffer(19.95).difference(Point(24,24).buffer(12.05)))
        assert all(bm.distance(Point(*xy))>1.3 for xy in holes)
    assert len(set(pos))==len(set(neg))==1 and pos[0]!=neg[0]
    assert len(set(ids))==2+len(floating) and not floating.intersection(pos+neg)
    clearance=min(x.distance(y) for i,x in enumerate(copper) for j,y in enumerate(copper[:i]) if (i>=nt)==(j>=nt) and ids[i]!=ids[j])
    assert clearance>=.2
    print(name,'readback PASS: two nets, isolated anchors',len(floating),'; min different-net gap %.3f mm; PTH'%clearance,holes)
    return outline,t,b,tm,bm,pa,si,holes
if __name__=='__main__':
 read('Dock',24,74);read('Tile',48,48)
