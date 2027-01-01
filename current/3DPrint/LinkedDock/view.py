from build import *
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
out=Image.new('RGB',(1760,1440),bg)
d=ImageDraw.Draw(out)
def text(x,y,t,n=25,b=False,col=dark):
    f=ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if b else '')+'.ttf',n)
    assert x+d.textlength(t,font=f)<1750,t
    d.text((x,y),t,font=f,fill=col)
text(55,25,'Linked docks    /    First fit',52,True)
text(58,105,'Orange parts are removable.   •   Use the two short dock samples before printing the full modules.',29)
d.line((55,170,1700,170),fill=stone,width=3)
def panel(x,y,title,line1,line2):
    text(x,y,title,32,True)
    text(x,y+57,line1)
    text(x,y+94,line2)
a=place(make(6)^block(0,h-7.5,-1,48,16,10),0,-h)
def upside(o):return o.rotate((180,0,0))
dk=[(a,green),(spin(a,180),slate)]
keys=[(place(key(.18),x,0).rotate((0,0,90)),orange) for x in []]
keys=[(place(spin(key(.18),90),x,0),orange) for x in [-15,15]]
view([(upside(o),c) for o,c in dk]+[(up(upside(o),7),c) for o,c in keys],(26,184,830,410),11.7,(0,0,0),.25,.69)
panel(58,601,'01    Join the undersides','Match the two edge samples and try two keys.','Both must recess fully without forcing the seam.')
wires=[(block(x,0,1.22,1.52,31,1.52),c) for x,c in [(-1,(190,57,52)),(1,dark)]]
covers=[(place(up(lid,3),0,-h+50.4),orange),(place(up(spin(lid,180),9),0,h-50.4),orange)]
view(dk+wires+covers,(898,184,830,410),11.7,(0,0,4),-.29,.63)
panel(926,601,'02    Route the wires from above','Lay insulated wires side by side in the center path.','Drop a cover onto each pair of ledges. Never pinch.')
sea=(37,137,196)
import sys
sys.path.insert(0,str(root.parent/'Coast'))
from coast import model
w=sum(model('Harbor'),M())^block(0,10,-1,48,20,35)
view([(upside(o),c) for o,c in [dk[0],(w,sea)]+keys],(25,775,830,424),8.6,(0,-2,-6),.17,.89)
panel(58,1220,'03    Check the water joint','Underside shown. Align both keys before lowering.','The open arch sits between the two butterfly keys.')
view([dk[0],(w,sea)]+keys+[(covers[0][0],orange)]+[(block(x,3,1.22,1.52,37,1.52),c) for x,c in [(-1,(190,57,52)),(1,dark)]],(899,775,830,424),8.5,(0,2,11),2.85,.75)
panel(926,1220,'04    Seat the border on the table','Guide the cable through the arch as you lower the','shore onto the keys. Keep the road notch facing land.')
out.save(root/'Assembly.png')
out.resize((880,720)).save(root/'Fit-preview.png')
