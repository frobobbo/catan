import sys, math, json, re, zipfile
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'LinkedDock'))
from build import *

import build as prev
outer=290.
S=math.sqrt(3)
names=['Harbor','Islets','East','West','East-Reverse','West-Reverse']
# Clockwise from the upper corner. Reverse changes the underside cable exits only.
sides=['West-Reverse','East','West','East','West','East-Reverse']
def port_x(name):
    return 0 if name=='Harbor' else (-39.5 if name.startswith('East') else 39.5)
colors=['#13B7BF','#145487','#EDB556','#FFFAEA']
def poly(v):
    a=np.asarray(v,dtype=float)
    if sum(a[:,0]*np.roll(a[:,1],-1)-a[:,1]*np.roll(a[:,0],-1))<0:a=a[::-1].copy()
    return CS([a])
def dot(x,y,r):return CS.circle(r,32).translate((x,y))
def rect(x,y,w,d):return CS.square((w,d),center=True).translate((x,y))
def rock(x,y,r,k=1):
    return poly([(x+r*(1+.12*math.cos(5*t))*math.cos(t),y+k*r*(1+.16*math.cos(3*t))*math.sin(t)) for t in np.arange(20)*math.pi/10])
def wave(x,y,w):
    v=np.linspace(-w/2,w/2,21)
    z=.7*np.sin(v*2*math.pi/w)
    return poly([(a,b+.6) for a,b in zip(v,z)]+[(a,b-.6) for a,b in zip(v[::-1],z[::-1])]).translate((x,y))
def model(name):
    corner=name in names[:2]
    floor=5*h if corner else 220.5
    if corner:
        end=31.5+(outer-252)/2-.18
        tip=2*outer/S-floor
        area=poly([(-31.5+.14,.2),(31.5-.14,.2),(end,tip-end/S),(0,tip),(-end,tip-end/S)])
        edges=[(0,0,90)]
        beach=lambda x:0
    else:
        end=2*h-.2
        beach=lambda x:abs((x+h)%(2*h)-h)/S
        # high points at both ends and center
        beach=lambda x:31.5-abs((x+h)%(2*h)-h)/S
        area=poly([(x,beach(x)+.24) for x in [-end,-h,0,h,end]]+[(end,69.5),(-end,69.5)])
        edges=[((j-1.5)*h,15.75,60 if j%2==0 else 120) for j in range(4)]
    body=area.extrude(26.4)
    rim=CS(); roads=CS()
    for x,y,a in edges:
        body-=at(pair,x,y,a)
        roads+=rect(0,0,7.4,42.2).rotate(a).translate((x,y))
        for sign in [-1,1]:
            u,v=rot(0,31.5*sign,a)
            rim+=(dot(round(x+u,5),round(y+v,5),10.1)-dot(round(x+u,5),round(y+v,5),9))
        if corner or a==(60 if name.endswith('-Reverse') else 120):
            body-=at(block(44,0,-1,94,12,7.5),x,y,a)
    rim=area^rim
    body-=up(roads.extrude(1),25.8)
    top=area-roads
    def band(d,m):
        xs=np.linspace(-113,113,401) if not corner else np.linspace(-55,55,161)
        return poly([(x,beach(x)+d+m*(math.sin(.26*x)+.45*math.sin(.69*x)+.7*math.cos(.11*x))) for x in xs]+[(xs[-1],-4),(xs[0],-4)])
    sand=band(6,1.05)
    aqua=band(16,1.8)
    surf=band(7.25,1.05)-sand
    # Color masks on the common deck. Embossed details use only upward steps.
    ornaments=[]
    def add(i,mask,z=27,height=.6):
        ornaments.append((i,mask,z,height))
    def island(x,y,r):
        nonlocal aqua
        aqua+=rock(x,y,r+4,.77)
        shore=rock(x,y,r,.74)
        add(2,shore)
        add(3,rock(x-1,y+.2,r*.55,.7)^shore,27.6,.6)
        add(2,rock(x+r*1.15,y-3,1.7))
    def ship(x,y):
        # Bow, mast, two filled sails, pennant and wake
        def shape(v):return poly(v).translate((x,y))
        add(2,shape([(-15,-6),(15,-6),(10,-10),(-10,-10)]),27,1.2)
        add(2,rect(x-1,y+5,1.45,20),27,1.2)
        add(3,shape([(-3,-4),(-14,-4),(-11,2),(-3,11)]),27,1.6)
        add(3,shape([(1,-4),(14,-4),(9,5),(1,14)]),27,1.6)
        add(3,shape([(-3,13),(-10,15),(-3,17)]),27,.8)
        add(3,wave(x,y-12.5,13))
        for j in [-6,0,6]:add(1,dot(x+j,y-7.9,.9),28.2,.4)
    def bridge(vertex,landing):
        # The end of each causeway is centered on a building ring. Keep the
        # 9 mm seat and adjacent road notch clear, even at the oblique end.
        x,y=vertex
        dx,dy=landing[0]-x,landing[1]-y
        length=math.hypot(dx,dy)
        theta=math.degrees(math.atan2(dy,dx))
        def along(mask):return mask.rotate(theta).translate((x,y))
        def tread(lo,hi,width):return along(rect((lo+hi)/2,0,hi-lo,width))
        pad=tread(9.48,length,5.6)-dot(x,y,9.96)
        assert (pad^roads).area()<.001
        add(2,pad,27,.6)
        count=round((length-10.2)/3.1)
        pitch=(length-10.2)/count
        for j in range(count):
            start=10.2+j*pitch
            add(2,tread(start,start+pitch-.6,6.2),27.6,.6)
        for u in [11.65,length-1.75]:
            for v in [-2.14,2.14]:
                add(3,along(dot(u,v,.82)),27.6,1)
    if corner:
        if name=='Harbor':
            ship(0,31)
            for sign in [-1,1]:bridge((sign*31.5,0),(sign*9.8,21.15))
            island(-27,24,4.7);island(28,22,3.8)
        else:
            island(0,32,12);island(-20,21,6);island(20,23,7)
            island(-10,45,3.5)
        waves=[(-34,33,11),(32,31,12),(17,43,9),(-19,42,8),(1,52,10)]
    else:
        bridge((-h,0),(-49,33.15))
        bridge((0,31.5),(-28.5,34.05))
        ship(-39.5,43)
        island(49,29,10);island(69,41,6);island(31,42,4)
        island(-87,51,4.6)
        waves=[(-96,39,11),(-78,28,10),(-71,44,12),(-62,55,14),(-28,60,9),(-11,50,12),(10,57,12),(22,35,9),(45,54,16),(66,20,10),(83,49,12),(99,55,9)]
    for x,y,w in waves:add(3,wave(x,y,w))
    # A narrow bright line follows the outside perimeter.
    rail=(area-area.offset(-1.6))^rect(0,70 if corner else 80,260,82 if corner else 50)
    if not corner:rail=rect(0,66.9,2*end,1.25)
    masks=[(aqua-sand)-surf,top-aqua-sand-surf,sand,surf]
    parts=[M(),body,M(),M()]
    for i,mask in enumerate(masks):
        parts[i]+=up(((mask^top)-rail).extrude(.6),26.4)
    parts[3]+=up((rail^top).extrude(.6),26.4)
    # Subtract intersections once for unlike colors at shared levels.
    extra=[M() for _ in range(4)]
    for i,mask,z,H in ornaments:
        extra[i]+=up(((mask^top)-rim).extrude(H),z)
        assert extra[i].volume()>0

    extra[2]-=extra[3]
    assert extra[2].volume()>0
    extra[2]+=up(rim.extrude(1.2),27)

    parts=[a+b for a,b in zip(parts,extra)]
    if name.startswith('West'):parts=[o.mirror((1,0,0)) for o in parts]
    return parts

def project(name,parts):
    import xml.etree.ElementTree as ET
    with zipfile.ZipFile(here.parent/'Lid/Summit 8.1 - four color X2D.3mf') as z:
        files={f:z.read(f) for f in z.namelist()}
    def mesh(m):
        t=next(items).to_mesh()
        return '<mesh><vertices>'+''.join(f'<vertex x="{x}" y="{y}" z="{z}"/>' for x,y,z in t.vert_properties[:,:3])+'</vertices><triangles>'+''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in t.tri_verts)+'</triangles></mesh>'
    items=iter(parts)
    key='3D/3dmodel.model'
    files[key]=re.sub('<mesh>.*?</mesh>',mesh,files[key].decode(),flags=re.S).replace('Ore V8.1','Tidewater '+name).replace('128 109 0','128 64 0').encode()
    if name in names[2:]:files[key]=files[key].replace(b'1 0 0 0 1 0 0 0 1 128 64 0',b'0 1 0 -1 0 0 0 0 1 150 128 0')
    key='Metadata/model_settings.config'
    s=files[key].decode().replace('Ore V8.1','Tidewater '+name)
    for a,b in zip(['Meadow','Slate','Ochre','Snow'],['Lagoon','Ocean','Sand','Foam']):s=s.replace(a,b)
    files[key]=s.encode()
    key='Metadata/project_settings.config'
    j=json.loads(files[key])
    j['sparse_infill_density']='12%'
    j['filament_colour']=j['default_filament_colour']=colors
    j['wipe_tower_y']=['174']
    if name in names[2:]:j['wipe_tower_x']=['178']
    files[key]=json.dumps(j).encode()
    with zipfile.ZipFile(here/(name+'.3mf'),'w',8) as z:
        for k,b in files.items():z.writestr(k,b)
if __name__=='__main__':
    prev.root=here
    for n in names:
        parts=model(n)
        o=sum(parts,M())
        print(n,o.status(),len(o.decompose()),sum(x.volume() for x in parts)-o.volume())

        save(n,o)
        project(n,parts)
