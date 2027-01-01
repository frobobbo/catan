from check import *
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
from PIL import ImageColor
items={n:model(n) for n in names}
rgb=[ImageColor.getrgb(c) for c in colors]
parts=[]
for i in range(4):
    for piece in around({n:v[i] for n,v in items.items()}):parts.append((piece,rgb[i]))
out=Image.new('RGB',(1800,1600),bg)
d=ImageDraw.Draw(out)
def label(x,y,msg,n,b=True,anchor='mm'):
    f=ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if b else '')+'.ttf',n)
    d.text((x,y),msg,font=f,fill=dark,anchor=anchor)
view(parts,(0,0,1050,1180),1.68,(0,0,15),0,.99)
label(525,492,'Tidewater',75)
label(525,580,'Six sides  /  Six corners',38,False)
label(525,653,'580 mm across the flats',30,False)
for j,n in enumerate(['Harbor','Islets']):
    view(list(zip(items[n],rgb)),(1050,50+545*j,735,440),6.45,(0,31,15),.09,.79)
    label(1415,515+545*j,n+'   ×   3',37)
view(list(zip(items['East'],rgb)),(5,1170,1790,420),7.55,(0,34,15),0,.57)
out.save('Coast.png')
out.resize((990,880)).save('Preview.png')
