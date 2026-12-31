"""Original replacement landscapes on the V8.1 mechanical interface."""
from pathlib import Path
import tempfile, shutil, runpy, io, contextlib, json, zipfile, re, math, sys
import numpy as np
from manifold3d import Manifold as M
folder=Path(__file__).resolve().parents[1]
ore=folder.parent/'OreTileV8_1'
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    for name in ['STL','Color','Source']:(d/name).mkdir()
    shutil.copytree(ore/'Reference',d/'Reference')
    shutil.copy(ore/'Source/build.py',d/'Source/build.py')
    with contextlib.redirect_stdout(io.StringIO()):
        g=runpy.run_path(str(d/'Source/build.py'))
b,c,spin,up,section,fir,hexagon,save=[g[k] for k in ('block','cyl','spin','up','section','fir','hexagon','save')]
swatches={
 'Forest':('Moss:8DA852','Pine:225944','Bark:804529','Honey:EAB567'),
 'Fields':('Grass:89A04D','Wheat:F2BA40','Cedar:9F482F','Flour:FFF1CE'),
 'Pasture':('Fern:73AB58','Brook:5AAFC1','Charcoal:424554','Fleece:FFF5D8'),
 'Clay Hills':('Ochre:D9995C','Clay:BF4933','Basalt:593D37','Limestone:F4CD94'),
 'Desert':('Sand:F2CA7B','Dune:D0883D','Lapis:207C91','Ivory:FFEBBA')}
def place(obj,x,y,z=0,a=0):return spin(obj,a).translate((x,y,z))
def taper(x,y,z,r,R,h,n=12):return M.cylinder(h,r,R,quality=n).translate((x,y,z))
def path(points,w,z,h):
    dots=[c(x,y,z,w/2,h,12) for x,y in points]
    return sum(((l+r).hull() for l,r in zip(dots,dots[1:])),M())
def brick(x,y,z,w,d,h):
    return (b(x,y,z,w,d,h-.45)+b(x,y,z+h-.5,w-.8,d-.8,.5)).hull()
def scene(name):
    desert=name=='Desert'
    parts=[[],[],[],[]]
    def add(i,*items):parts[i].extend(items)
    # Broad bevelled bank behind the three 5.6 mm pilot holes.
    if not desert:
        add(0,taper(8,-10,2.8,29,25.8,3.9,60))
        add(3,c(8,-10,6.65,23.2,.65,80))
    # Retain a contrasting rail along the outer perimeter.
    stripe=up(hexagon(50.7,.74)-hexagon(49.5,1),2.87)
    def barn(wall,roof,trim):
        add(wall,b(0,33,2.8,29,32,13.4))
        add(roof,section([(-15.45,16),(15.45,16),(15.45,16.85),(0,26),(-15.45,16.85)],33.8).translate((0,33,0)))
        for x in [-13.1,13.1]:
            add(trim,b(x,16.8,2.95,1.5,1.15,13.05))
        for sign in [-1,1]:
            for y in [21,28,35,42]:
                add(trim,b(sign*14.48,y,8,1.2,4.5,5))
                add(roof,b(sign*14.73,y,8.6,1.2,3.3,3.75))
        for y in [17,24.8,32.6,40.4,48.2]:
            for sign in [-1,1]:
                add(roof,b(0,0,0,17.55,1.1,1.05).translate((0,0,-.5)).rotate((0,sign*30.6,0)).translate((sign*7.55,y,21.4)))
        add(roof,b(0,33,25.25,1.8,34,1.25))
    if name=='Forest':
        barn(2,1,3)
        add(3,b(0,16.7,3,10,1,10))
        for x in [-3,-1,1,3]:add(2,b(x,16.1,4,1.55,1,8))
        for x,y,h in [(-45,6,15),(-39,14,18),(-33,24,14),(-27,32,17),(-21,41,16),
            (-30,11,12),(-21,20,17),(-23,5,11),(-43,-6,9),(-35,-13,14),
            (-26,-22,10),(-19,-32,14),(-10,-42,10),(0,-44,8),
            (20,39,15),(29,31,17),(20,25,10),(37,18,14),(45,8,12),
            (41,-4,16),(45,-14,9),(32,-28,12),(24,-37,9)]:
            add(1,fir(h).translate((x,y,3)))
        # Logs in a cut bank. Embedded lower courses give the stack a flat foot.
        for x,z in [(-42,5.1),(-36.7,5.1),(-31.4,5.1),(-39.35,9.3),(-34.05,9.3),(-36.7,13.5)]:
            y=-22
            add(2,c(0,0,0,2.9,13,12).rotate((90,0,0)).translate((x,y+7,z)))
            add(3,c(0,0,0,2.1,.85,12).rotate((90,0,0)).translate((x,y-5.9,z)))
        add(3,path([(-2,17),(-14,10),(-20,-3),(-28,-9),(-46,-12)],4,2.9,.95))
    elif name=='Fields':
        # Square stone mill with hipped cap and a large, supported sail relief.
        add(3,brick(0,33.1,2.9,27,31.8,23.2))
        add(2,(b(0,33.1,25.8,28.6,33.1,.85)+b(0,33.1,32,10,14,1)).hull())
        add(1,b(0,33.1,32.9,10.5,14.5,1))
        for side in [-1,1]:
            for y in [22,33,44]:
                add(2,b(13.45*side,y,16,1.25,3.1,5.2))
            add(1,b(12.1*side,17.2,3,1.5,1,22.8))
        # Raised four-blade mill relief, backed by the full facade.
        for a in [34,124,214,304]:
            for radial,w,length in [(5.2,1.65,10.4),(7.9,3.0,5.7)]:
                add(2,b(radial,0,-w/2,length,1.65,w).rotate((0,a,0)).translate((0,16.65,14.8)))
        add(1,c(0,0,0,2.35,2.9,16).rotate((90,0,0)).translate((0,17.4,14.8)))
        for x,y,a,n,l in [(-34,0,12,9,29),(-25,26,-23,6,23),(-26,-25,-34,6,19),
            (-6,-40,6,8,11),(26,22,19,7,28),(42,-5,-12,4,27),(26,-33,-37,5,12)]:
            for j in range(n):
                add(1,place(brick((j-(n-1)/2)*3.05,0,2.95,2.48,l,2.5+(j%3)*.38),x,y,0,a))
        for x,y in [(-40,-17),(-34,-19),(19,40),(24,38),(-45,13)]:
            add(1,taper(x,y,3,3.35,2.9,4),taper(x,y,6.95,2.9,.55,3))
            add(2,c(x,y,5.1,3.25,.95,12))
    elif name=='Pasture':
        barn(3,2,1)
        add(3,b(-8,39,16,3.6,4,9))
        add(2,b(-8,39,24.8,4.35,4.6,1.45))
        add(2,b(0,16.8,3,8,1.3,10))
        for x,y,a in [(26,10,-29),(30,7,-29),(34,4,-29),(38,1,-29),(-22,22,25),(-26,20,25),(-30,18,25)]:
            add(2,place(brick(0,0,2.97,4.55,2.75,2.7),x,y,0,a))
        river=[(-29,33),(-36,19),(-33,9),(-36,-3),(-29,-16),(-22,-30),(-11,-44)]
        add(1,path(river,7,2.9,1.12))
        for i in range(5):add(2,brick(-34,5+i*2.5,3,13,2.13,2.25))
        for x,y,a in [(-45,2,-40),(-24,-3,50),(-22,12,-18),(-21,31,80),
                       (26,26,10),(36,14,-20),(43,-6,80),(34,-23,45),(8,-42,-15),(-13,-29,-35)]:
            def sheep(i,*items):add(i,*(place(o,x,y,0,a) for o in items))
            sheep(2,b(0,0,2.95,5.8,4.3,2.95))
            sheep(3,taper(0,0,4.25,2.25,3.5,2,12).scale((1.28,1,1)),
                  taper(0,0,6.24,3.5,2.15,2.5,12).scale((1.28,1,1)))
            sheep(2,taper(3.6,0,5.35,1.6,2.0,2.15),taper(3.6,0,7.49,2,1.25,1.25),
                  b(3.35,0,7.16,1.35,5,.92))
        for x,y in [(18,41),(-41,-15),(42,6)]:add(0,fir(10).translate((x,y,3)))
    elif name=='Clay Hills':
        # Brickworks, twin flues, cut terraces and stacked fired bricks.
        add(1,brick(0,32.9,2.9,30,32.6,13.6))
        for x in [-7.2,7.2]:
            add(2,b(x,16.5,3,8,1.3,6),c(0,0,0,4,1.3,20).rotate((90,0,0)).translate((x,17.15,9)))
            for j in range(7):
                a=math.pi*j/6
                add(3,b(0,0,-1,2.12,1.5,2).rotate((0,-a*180/math.pi,0)).translate((x+4.55*math.cos(a),16.25,9+4.55*math.sin(a))))
        for x,y,H in [(-6,31,14),(6,40,10)]:
            top=16+H
            add(1,taper(x,y,16,5.65,3.8,H,16))
            add(3,c(x,y,top-1,4.25,1.45,16),c(x,y,top-5,4.7,1.15,16))
            add(2,c(x,y,top+.4,2.9,.48,16))
        for x,y,r,h in [(-34,7,15,3),(-26,29,12,4),(27,24,13,3),(39,6,9,2),(-43,-6,7,2)]:
            for j in range(h):
                add(1 if j%2==0 else 0,taper(x,y,2.95+3*j,r-j*2.35,r-j*2.35-1,3.1,9))
        for x,y,a in [(-33,-20,14),(-16,-36,-26),(36,-18,-15),(16,-41,10)]:
            for j in range(3):
                for k in range(3-j):
                    add(1 if j!=1 else 2,place(brick((k-(2-j)/2)*6,0,2.97+j*2.5,5.7,6.8,2.6),x,y,0,a))
    elif desert:
        # Terraced sanctuary with stepped approach and a shallow spring.
        for x,y,w,n in [(-8,19,35,7),(24,16,19,4),(-34,-4,16,3)]:
            for j in range(n):
                width=w*(1-.87*j/n)
                add(1 if j%2==0 else 3,brick(x,y,2.98+j*2.95,width,width,3.03))
        for j in range(13):
            add(0,b(-8,-3.3+j*1.41,3,6.35,1.55,1.53*(j+1)))
        add(2,brick(-8,19,23.36,6,6,3))
        for x,y in [(9,-20),(16,-21),(22,-17),(2,-24)]:
            add(2,taper(x,y,2.9,9.7,8.6,1.18,14))
        for x,y,h in [(-30,20,5),(28,-5,5),(38,4,3),(-4,-34,3),(-32,-24,4),(15,37,3)]:
            for i in range(h):
                add(3,c(x,y,2.95+2.6*i,3.9 if i in (0,h-1) else 3.18,2.68,10))
        for x,y,a in [(-19,-32,-37),(34,-20,-55),(12,-39,14),(-42,8,69),(4,40,0)]:
            for j in range(3):
                add(1,place(taper(0,0,2.95,3.4,.45,2.2+j*.56).scale((3,.78,1)),x,y+j*4,0,a))
    border=up(hexagon(49.12,55),3)-g['clear']
    if not desert:
        border=g['relief'](border)-M.cylinder(4.6,16.8,21.4,quality=160).translate((8,-10,2.8))
        for a in [-25,90,205]:
            border-=c(8+23*math.cos(math.radians(a)),-10+23*math.sin(math.radians(a)),-1,.83,6.6)
        # Keep a clear bezel above the flare without slicing into buildings.
        border-=c(8,-10,7.4,21.4,42,160)
    base=g['lid'] if desert else g['ground']
    colors=[M() for i in range(4)]
    used=M()
    order=[2,1,3,0] if name=='Fields' else [2,3,1,0]
    if desert:order=[2,0,3,1]
    for i in order:
        body=sum(parts[i],M())^border
        colors[i]=body-used
        used+=body
    colors[0]+=base
    colors[3]+=(stripe^up(hexagon(51,2),3))-g['clear']
    colors[3]+=g['lip']
    return colors

def project(name,parts):
    def mesh(obj):
        m=obj.to_mesh()
        return '<mesh><vertices>'+''.join(f'<vertex x="{x}" y="{y}" z="{z}"/>' for x,y,z in m.vert_properties[:,:3])+'</vertices><triangles>'+''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in m.tri_verts)+'</triangles></mesh>'
    it=iter(parts)
    mapping_slots=['1','1','2','1'] if name in ('Fields','Pasture') else ['1','2','1','1']
    with zipfile.ZipFile(next(ore.glob('*.3mf'))) as template,zipfile.ZipFile(folder/name/(name+' - four color X2D.3mf'),'w',8) as out:
        for f in template.namelist():
            data=template.read(f).decode()
            if f=='3D/3dmodel.model':data=re.sub('<mesh>.*?</mesh>',lambda m:mesh(next(it)),data,flags=re.S)
            if f=='Metadata/project_settings.config':
                vals=json.loads(data)
                vals['filament_colour']=['#'+s.split(':')[1] for s in swatches[name]]
                vals['default_filament_colour']=vals['filament_multi_colour']=vals['filament_colour']
                vals['filament_map']=mapping_slots
                vals['filament_nozzle_map']=[str(int(i)-1) for i in mapping_slots]
                data=json.dumps(vals,ensure_ascii=False)
            if f=='Metadata/model_settings.config':
                data=data.replace('key="filament_maps" value="1 2 1 1"', 'key="filament_maps" value="'+' '.join(mapping_slots)+'"')
                mapping=dict(zip(['Meadow','Slate','Ochre','Snow'],swatches[name]))
                data=re.sub(r'value="(Meadow|Slate|Ochre|Snow)"',
                    lambda m:'value="'+mapping[m[1]].split(':')[0]+'"',data)
            out.writestr(f,data.replace('Ore V8.1',name+' V8.1').encode())

def release(name):
    print(name,flush=True)
    cols=scene(name)
    full=sum(cols,M())
    assert full.status().name=='NoError'
    assert len(full.decompose())==1,[(round(m.volume(),3),m.bounding_box()) for m in full.decompose()[1:]][:6]
    assert abs(sum(m.volume() for m in cols)-full.volume())<.001
    mounted=up(full,20)
    for i,obj in enumerate(g['parts']):
        if i==1 or (name=='Desert' and i in [2,3,4,5,6,7,8,9]):continue
        if name=='Desert' and i>=len(g['parts'])-2:continue
        assert (mounted^obj).volume()<1e-5,(i,(mounted^obj).volume())
    for a in g['angles']:
        for item in [g['house'],g['city']]:
            assert (full^spin(item.translate((63,0,3)),a)).volume()<1e-5
    for a,t in g['clips']:
        for d in [0,1,2,3,4,5]:
            assert (mounted^g['edge'](g['key']().translate((d,0,0)),a,t)).volume()<1e-5
    target=folder/name
    (target/'Color').mkdir(exist_ok=True,parents=True)
    save.__globals__['root']=target
    save(name+' - single material',full)
    save.__globals__['root']=target/'STL'
    for obj,key in zip(cols,swatches[name]):
        save('Color/'+key.split(':')[0],obj)
    project(name,cols)
if __name__=='__main__':
    for n in sys.argv[1:] or swatches:release(n)
