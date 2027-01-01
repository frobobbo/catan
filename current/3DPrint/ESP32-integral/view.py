from mount import *
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as blur
from numba import njit
@njit(cache=False)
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
out=Image.new('RGB',(1800,1840),bg)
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
 for size in [4,11,21]:
  B=blur(np.where(mask,D,0),size,truncate=2)/np.maximum(.001,blur(mask.astype('f'),size,truncate=2))
  ao+=np.clip((B-D)/size,0,1)
 rgb=np.where(mask[:,:,None],((.48+.66*np.maximum(0,L))*(1-.19*ao))[:,:,None]*color,bg)
 out.paste(Image.fromarray(np.uint8(np.clip(rgb,0,255))).resize((w,h),1),(x0,y0))
slate=(86,110,131);stone=(163,177,182);orange=(255,156,48);metal=(202,210,214);gold=(239,185,83);green=(20,128,110);dark=(30,46,59);blue=(61,176,184)
def screw(x,y,z,l,r=1):
 return (cyl(x,y,z-l,r,l)+cyl(x,y,z,r*1.87,1.35*r))-box(x,y,z+.8*r,3*r,.5*r,r)-box(x,y,z+.8*r,.5*r,3*r,r)
def lift(group,h):return [(o.translate((0,0,h)),c) for o,c in group]
def flip(group):return [(o.rotate((180,0,0)),c) for o,c in group]
aqua=(40,153,168); ink=(22,46,65);white=(244,242,227);black=(32,39,54);pc=(26,95,164)
esp=[(box(0,0,5.6,18,22.5,1.6),black),(box(0,9.15,2.2,9,6,3.4)-box(0,11.6,2.67,8,3,2.46),metal),(box(0,11,3.8,6.2,2,.46),black)]
for i in range(8):
 for x in [-7.62,7.62]:
  y=(i-3.5)*2.54
  esp.extend([(box(x,y,7.2,2.5,2.51,2.4),slate),(box(x,y,2.2,.64,.64,8.35),gold),(cyl(x,y,4.7,1,1),metal)])
for y,w in [(-4,8),(2.1,9),(7,6)]:
 esp.append((box(0,y,7.2,w,3,.12),stone))
for i in range(6):
 esp.append((box(i-2.5,2.1,7.32,.48,1.7,.03),ink))

out=Image.new('RGB',(1720,1450),bg)
d=ImageDraw.Draw(out)
def text(x,y,t,size,bold=False,c=ink):
    f=ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if bold else '')+'.ttf',size)
    assert d.textlength(t,font=f)+x<1715,t
    d.text((x,y),t,fill=c,font=f)


m,shell,cap,heads,test=build()
def center(t):return t.translate((0,-38.35,-3))
base=[(center(test),blue)]
fix=[(screw(x,y-38.35,14.6,12),metal) for x,y in axes]
key=[(center(cap),orange)]
boots=[]
for s in [-1,1]:
    for i in range(8):
        y=(i-3.5)*2.54
        esp.append((box(s*10.62,y,9.9,6.64,.64,.64),gold))
        if i in [2,4,5]:
            boots.append((box(s*16.5,y,8.95,13.8,2.4,2.54),black))
            boots.append((cyl(0,0,0,.62,6).rotate((0,s*90,0)).translate((s*23.4,y,10.22)),[orange,green,stone][[2,4,5].index(i)]))
text(54,33,'ESP32-C3    /    Integrated base and screw-down keeper',48,True)
text(55,108,'Fit section shown    •    Four M2 × 12 mm pan heads    •    Bent headers face out',28)
d.line((55,175,1660,175),fill=(192,211,208),width=3)
def panel(x,y,t,u,v):
    text(x,y,t,31,True)
    text(x,y+54,u,24)
    text(x,y+91,v,24)
view(base,(22,200,795,412),11.2,(0,0,5),.32,.68)
panel(55,620,'01    Print the test section','The blue supports print as part of the base.','Check the four pilot holes and clear any strings.')
view(base+lift(esp,11),(856,200,827,412),10.8,(0,0,8),.44,.57)
panel(892,620,'02    Lower the board straight down','Face the USB socket toward the wall opening.','Both rows of solder tails go into the long channels.')
view(base+esp+lift(key,7)+lift(fix,21),(20,770,827,470),8.7,(0,0,17),-.46,.42)
panel(55,1250,'03    Seat the keeper on its stops','The wider end goes over USB. Start all four screws','by hand and tighten diagonally until just seated.')
view(base+fix+esp+key+boots,(856,792,827,452),11.6,(0,0,6),2.8,.57)
panel(892,1250,'04    Connect the jumpers','Check USB clearance with power off. Keep all','exposed terminals insulated and wires below the lid.')
out.save(root/'Assembly.png')
out.resize((860,725)).save(root/'Preview.png')
