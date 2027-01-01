from pathlib import Path
import sys
work=Path(__file__).resolve().parent
sys.path.insert(0,str(work.parent/'Coast'))
import coast
from coast import *
from PIL import Image,ImageFont,ImageDraw
import cv2
from functools import lru_cache
types=['Wood','Brick','Wool','Grain','Ore','Any']
def rounded(x,y,w,d,r):
    return rect(x,y,w-2*r,d-2*r).offset(r)
@lru_cache(None)
def lettering(s,cap):
    f=ImageFont.truetype('C:/Windows/Fonts/seguibl.ttf',320)
    im=Image.new('L',(1800,490));draw=ImageDraw.Draw(im);draw.text((10,5),s,font=f,fill=255)
    contours,_=cv2.findContours((np.asarray(im)>127).astype('uint8'),cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)
    paths=[cv2.approxPolyDP(v,1.25,True).reshape(-1,2)*np.array([1,-1]) for v in contours]
    o=CS.even_odd(paths)
    l,b,r,t=o.bounds()
    return o.translate((-(r+l)/2,-(b+t)/2)).scale((cap/(t-b),cap/(t-b)))
def stripe(x,y,u,v,r):
    return CS.batch_hull([dot(x,y,r),dot(u,v,r)])
def emblem(n):
    # Teal and ochre details on a dark medallion
    a=CS();b=CS()
    if n=='Wood':
        a=poly([(0,4.9),(-2.7,1.25),(-1.6,1.25),(-3.55,-.95),(-2,-.95),(-4,-3),(4,-3),(2,-.95),(3.55,-.95),(1.6,1.25),(2.7,1.25)])
        b=rect(0,-3.95,1.65,1.3)
    if n=='Brick':
        for x,y,w in [(0,2.6,5.9),(-2,0,3.45),(2,0,3.45),(0,-2.6,5.9)]:
            b+=rounded(x,y,w,1.95,.24)
    if n=='Wool':
        for x,y in [(-2.65,-2),(1.15,-2)]:b+=rect(x,y,1,2.4)
        for x,y in [(-2.65,.1),(-1.8,1.35),(-.4,1.5),(.9,.55),(.2,-.35),(-1.8,-.55)]:
            a+=dot(x,y,1.38)
        b+=rounded(2.8,.35,2.45,3.15,.96)+stripe(1.65,1.75,4.02,1.75,.56)
        a-=b.offset(.42)
    if n=='Grain':
        b+=rect(0,-.95,1,7.15)
        for y in [-3,-.5,2]:
            for k in [-1,1]:
                b+=poly([(k*.25,y),(k*1.5,y+.05),(k*3,y+1.15),(k*3,y+2.05),(k*1.7,y+1.8),(k*.25,y+.8)])
        b+=poly([(-.82,3),(0,4.9),(.82,3),(0,1.78)])
    if n=='Ore':
        a=poly([(-4.7,-1.5),(-2.4,2.35),(-.7,.5),(-2.1,-3.2)])+poly([(-1.35,-3.2),(1,2.4),(4.55,-1.3),(3.1,-3.2)])
        b=poly([(-1.95,2.85),(-.45,4.35),(1.25,3.55),(.4,2.45),(-.28,1.1)])
    if n=='Any':
        b=dot(0,2.97,1.65)-dot(0,2.97,.7)
        b+=rect(0,-1.25,1.05,5.65)+rect(0,.67,5.6,1)
        b+=poly([(-4.45,-.5),(-2,-1.25),(-2.72,-1.96),(0,-3.25),(2.72,-1.96),(2,-1.25),(4.45,-.5),(3.85,-3.05),(0,-4.65),(-3.85,-3.05)])
    if n=="Any":
        a=dot(0,2.97,1.65)-dot(0,2.97,.7)
        b-=a
    return a.translate((-8.55,7.2)),b.translate((-8.55,7.2))
# In assembled coordinates the lower edge runs along the gap above the hull.
outline=poly([(-16.9,-4.85),(16.9,-4.85),(16.9,4),(11.6,17.5),(-11.6,17.5),(-16.9,4)]).offset(.9)
def foot(gap=.4):
    # Short cross ribs straddle the mast. Sloped cheeks follow either mirrored sail.
    finger=rect(8,-5,8,2-2*gap)
    cheek=poly([(14.25+gap,-3.8),(16.65,-3.8),(16.65,4),(12.85,10),(5.95+gap,10),(9.35+gap,5),(11.2+gap,2)])
    m=finger+cheek
    return m+m.mirror((1,0))
def slab(p,z,d):
    return up(p.extrude(d),z)
def faceDown(m):return up(m.rotate((0,180,0)),2.2)
def build_marker(n,gap=.4):
    # z0 at the top of the sails
    ribs=slab(foot(gap),-1.4,1.4)
    teal,gold=emblem(n)
    med=dot(-8.55,7.2,5.6)
    text=lettering('3:1' if n=='Any' else '2:1',7.3).translate((6.05,7.1))
    label=lettering(n.upper(),4.05).translate((0,-1.58))
    band=rect(0,-4,41,10)^outline
    lining=(outline.offset(-.7)-outline.offset(-1.45))^rect(0,12,40,22)
    gold+=lining
    navy=(((med+text+band)-label)-teal)-gold
    white=outline-navy-gold-teal
    assert abs(sum(p.area() for p in [teal,navy,gold,white])-outline.area())<.001,n
    parts=[slab(p,1.6,.6) for p in [teal,navy,gold,white]]
    parts[1]+=slab(outline,0,1.6)+ribs
    # Single-color alternative uses engraved text and a recessed emblem.
    engraving=text+label+teal+gold
    single=slab(outline,0,2.2)+ribs-slab(engraving,1.6,1)
    return parts,single
def project(n,items):
    coast.here=work
    coast.project(n,items)
    p=work/(n+'.3mf')
    with zipfile.ZipFile(p) as z:f={k:z.read(k) for k in z.namelist()}
    k='3D/3dmodel.model'
    f[k]=f[k].replace(b'128 64 0',b'128 104 0')
    with zipfile.ZipFile(p,'w',8) as z:
        for k,v in f.items():z.writestr(k,v)
if __name__=='__main__':
    prev.root=work
    plate=[M() for _ in range(4)]
    for i,n in enumerate(types+['Any']*3):
        p,one=build_marker(n)
        if i<6:save(n,faceDown(one))
        for j,o in enumerate(p):
            if not o.is_empty():plate[j]+=place(faceDown(o),42*(i%3-1),30*(i//3-1)-6)
    for i,p in enumerate(plate):print(i,p.status(),p.volume())
    project('Nine-trades',plate)
    for size,clearance in [('Standard',.4),('Loose',.6)]:
        parts,one=build_marker('Any',clearance)
        project('Trial-'+size,[faceDown(p) for p in parts])
        if size=='Loose':save('Trial-Loose',faceDown(one))



    loose=[M() for _ in range(4)]
    for i,n in enumerate(types+['Any']*3):
        p,one=build_marker(n,.6)
        save('Loose-'+n,faceDown(one)) if i<5 else None
        for j,o in enumerate(p):
            if not o.is_empty():loose[j]+=place(faceDown(o),42*(i%3-1),30*(i//3-1)-6)
    project('Nine-trades-Loose',loose)
    from check import read
    test=read(work.parent/'Coast/Harbor.stl')^block(0,31,25.4,46,46,10)
    save('Ship-sample',test.translate((0,-31,-25.4)))
