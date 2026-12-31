from build import *
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as blur
from numba import njit
@njit(cache=True)
def draw(v,f,D):
 for i,j,k in f:
  x,y,z=v[i];a,b,c=v[j];d,e,g=v[k]
  a-=x;b-=y;c-=z;d-=x;e-=y;g-=z
  m=a*e-b*d
  if abs(m)<1e-8:continue
  for u in range(max(0,int(x+min(0,a,d))),min(len(D[0]),int(x+max(0,a,d))+1)):
   for w in range(max(0,int(y+min(0,b,e))),min(len(D),int(y+max(0,b,e))+1)):
    t=((u-x)*e-(w-y)*d)/m;r=((w-y)*a-(u-x)*b)/m
    if t>=0 and r>=0 and t+r<=1:D[w,u]=max(D[w,u],z+t*c+r*g)
bg=(244,246,245)
out=Image.new('RGB',(1960,2020),bg)
def view(parts,rect,scale,center,angle,b):
 x0,y0,w,h=rect
 D=np.full((2*h,2*w),-2000.,'f')
 color=np.zeros((*D.shape,3),'f')
 for obj,tint in parts:
  mesh=obj.to_mesh(); x,y,z=(mesh.vert_properties[:,:3]-center).T
  u=x*math.cos(angle)+y*math.sin(angle);v=y*math.cos(angle)-x*math.sin(angle)
  a=math.sqrt(1-b*b);last=D.copy()
  draw(np.stack([w+scale*2*u,h-scale*2*(z*a+v*b),scale*2*(-v*a+z*b)],1),mesh.tri_verts,D)
  color[D>last]=tint
 mask=D>-1900
 Y,X=np.gradient(blur(D,1))
 L=(.72+.45*X+.4*Y)/np.sqrt(1+X*X+Y*Y)
 ao=0
 for size in [4,10,23]:
  B=blur(np.where(mask,D,0),size,truncate=2)/np.maximum(.001,blur(mask.astype('f'),size,truncate=2))
  ao+=np.clip((B-D)/size,0,1)
 rgb=np.where(mask[:,:,None],((.48+.66*np.maximum(0,L))*(1-.19*ao))[:,:,None]*color,bg)
 out.paste(Image.fromarray(np.uint8(np.clip(rgb,0,255))).resize((w,h),1),(x0,y0))
slate=(86,110,131);stone=(163,177,182);orange=(255,156,48);metal=(202,210,214);gold=(239,185,83);green=(20,128,110);dark=(30,46,59);blue=(61,176,184)
def modeltile():
    items=mounted(25)
    objs=[(items[0],slate),(items[3],orange),(items[6],green),(items[8],orange),(items[9],orange)]
    for i in [-1,1]:
        objs.append((block(-19.2,i*1.27,2.4,9,2.5,2.6),dark))
        objs.append((block(-12,i*1.27,2.55,9,.65,.65),gold))
        objs.append((block(-27,i*1.27,3.15,8,1.2,1.2),dark if i>0 else (208,48,41)))
    objs.append((block(-13.28,0,2.2,3.05,5.08,3.05),dark))
    for a in angles:objs.append((spin(cap().translate((38,0,2.81)),a),stone))
    return objs
def modeldock():
    objs=[(dock,slate),(pcb,green)]
    for a in [0,180]:
        objs.append((spin(block(0,-33,2.1,7.9,6,5.5)-block(0,-35,3.1,6,5,3.5),a),(237,233,223)))
        for i in [-1,1]:objs.append((spin(block(i,-32,2.1,.75,7,.6),a),gold))
    for y in [0,16]:
        pts=[(1,2.2),(-2.6,2.2),(-3.15,2.6),(-3.15,3.2),(-1,5.4),(.7,5.5),(1.1,5.2),(.8,4.8)]
        for (x1,z1),(x2,z2) in zip(pts,pts[1:]):
            objs.append((M.batch_hull([block(x1,y,z1,0.16,2.45,.16),block(x2,y,z2,.16,2.45,.16)]),gold))
    return objs
def label(x,y,t,n=31,b=False):
 d.text((x,y),t,font=ImageFont.truetype('segoeuib.ttf' if b else 'segoeui.ttf',n),fill='#193547')
palette=[(65,135,99),(119,133,155),(228,153,67),(245,248,255)]
display=cyl(8,-10,-.9,17,.8,128)
# Temporary numeral for illustration only
num=cyl(0,-3.4,-.09,6.3,.08)-cyl(0,-3.4,-1,3.2,2)
num+=M.batch_hull([cyl(x,y,-.09,1.65,.08) for x,y in [(-4.2,-1.5),(.6,7.9)]])
num=num.translate((8,-10,0))
folder=root.parent
def rise(parts,z):return [(up(o,z),col) for o,col in parts]
def ss(x,y,z,length):
 return (cyl(x,y,z-length,.96,length)+cyl(x,y,z,1.87,1.4))-block(x,y,z+.8,2.7,.4,1)-block(x,y,z+.8,.4,2.7,1)
def pinrow(x):
 return [(block(x,36.85,12.6,2.45,20.32,2.5),dark)]+[(block(x,36.85+i*2.54,8,.62,.62,12.8),gold) for i in np.arange(-3.5,4)]
esp=[(block(0,36.85,11,18,22.5,1.6),dark),(block(0,46,7.6,9,6,3.4)-block(0,48.45,8,8,3,2.5),metal)]+pinrow(-7.62)+pinrow(7.62)
for y in (31,38,44):esp.append((block(0,y,12.6,8,2.4,.1),stone))
cran=[(pieces[3],orange)]+[(ss(x,39.5,7.4,6),metal) for x in [-14,14]]
receiver=modeltile()[2:10]
for a in (55,240):receiver.append((spin(ss(27.25,0,6.6,5),a),metal))
lcd=[(cyl(8,-10,16.1,18.75,1.6,120)+block(8,7.5,16.1,15,8.3,1.6),green),(cyl(8,-10,17.7,17.5,2.25,140),dark),(block(8,-21,11,18,6,5.1),metal),(up(num,20),gold)]
for x in [-13.45,13.45]:
 for y in [-9.4,9.4]:
    lcd.append((cyl(8+x,-10+y,14,1.75,2.1)-cyl(8+x,-10+y,13,.8,4),gold))
keepergroup=[(pieces[2],orange)]
for a in [-25,90,205]:
 keepergroup.append((ss(0,0,0,14).rotate((180,0,0)).translate((8+23*math.cos(math.radians(a)),-10+23*math.sin(math.radians(a)),10.6)),metal))
summit=list(zip(colors,palette))
brick=(211,77,51); cream=(250,214,140)
shell=[(tile,slate)]
mag=[(spin(cyl(38,0,.6,3,2),a),metal) for a in angles]
plug=[(spin(cap().translate((38,0,2.81)),a),stone) for a in angles]
spread=[(edge(key().translate((11,0,0)),a,t),orange) for a,t in clips]
dockparts=modeldock()
stack=dockparts[:1]+rise(dockparts[1:],26)+rise(shell+spread,58)+rise(mag,93)+rise(plug,102)+rise(receiver,110)+rise(cran,123)+rise(esp,141)+rise(keepergroup,163)+rise(lcd,191)+rise(summit,239)
view(stack,(12,143,932,1778),6.35,(0,0,133),-.82,.365)
# Three neighbouring tiles at a shared junction
def junction(which):
 assembly=[]
 for a in [0,120,240]:
    for ob,col in rise(summit,20)+[(k,slate) for k in keys]+shell:
        assembly.append((at_corner(ob,a),col))
 return assembly+[(r,brick) for r in junction_roads]+[(up(which,23),brick)]
view(junction(city),(1124,205,795,430),10.3,(0,0,25),-.37,.77)
# Edge cutaway, outward is +X. Drop the local Y origin onto the clip.
zone=block(50,19,0,16,25,29)
demo=[(spin(tile,-30)^zone,slate),(spin(up(full,20),-30)^zone,palette[0]),(seat^zone,brick),(key().translate((6,26,0)),orange)]
view(demo,(1125,817,790,430),16,(53,21,13),.72,.35)
cut=[(o.rotate((180,0,0)),co) for o,co in summit]
view(cut,(1125,1433,790,410),9.2,(0,-33,0),-.1,.91)
d=ImageDraw.Draw(out)
label(55,27,'ALPINE MINE    /    V8.1',43,True);label(720,37,'20 mm tile    •    Assembly order and fit details',32)
d.line((48,120,1910,120),'#c1cfcf',2)
for y,t in [(335,'Summit lid'),(564,'Round LCD'),(745,'6.2 mm keeper'),(829,'ESP32-C3'),(978,'Cradle'),(1155,'Receiver'),(1250,'Magnets'),(1452,'Base + clips'),(1664,'Dock PCB'),(1802,'V8 dock')]:
 label(885,y,t,24,True)
for y,t,a,b in [(148,'01    Shared junction','Three rims form one seat. Swap the lodge for the tower.','The paving sits across the seam between two lids.'),(757,'02    Replaceable clip','Slide the long jaw into the wall with the short jaw above.','The clip sits below the playing surface.'),(1368,'03    Under the ridge','The two pockets clear the header rows and jumper ends.','Fit the keeper over the LCD before closing the shell.')]:
 label(1125,y,t,32,True);label(1125,y+505,a,24);label(1125,y+540,b,24)
label(55,1961,'Parts separated for visibility. Electronics simplified. Cables and dock magnets omitted. Detail views use different scales.',23)
out.save(folder/'Exploded.png')
out=Image.new('RGB',(1740,1200),bg)
group=rise(summit+[(num,cream),(display,dark)],20)+shell+[(k,slate) for k in keys]+[(up(dock,-4),dark)]
group+=[(roads[i],brick) for i in [3,4,5]]+[(spin(house.translate((63,0,23)),240),brick),(spin(city.translate((63,0,23)),300),brick)]
for a in [30,90,150,210,270,330]:
    group.append((spin(bank(1,1).translate((apothem,0,-4)),a),(55,134,164)))
view(group,(0,0,1740,1200),8.95,(0,0,10),-.22,.65)
out.save(folder/'Assembled.png')
