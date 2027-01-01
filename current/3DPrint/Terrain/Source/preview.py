from build_terrain import *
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

def label(x,y,t,n=28,col='#163948'):
    ImageDraw.Draw(out).text((x,y),t,font=ImageFont.truetype('segoeuib.ttf',n),fill=col)
out=Image.new('RGB',(2110,1370),bg)
label(52,24,'RIDGE COUNTRY    /    V8.1',44)
label(1340,34,'Replacement lids     •     Print preview',32)
ImageDraw.Draw(out).line((48,110,2062,110),fill='#b8c9c6',width=3)
for i,n in enumerate([*swatches,'Summit']):
    x=17+i%3*694;y=120+i//3*615
    if n=='Summit':
        cols=g['colors']
        pal=[(65,135,99),(119,133,155),(228,153,67),(245,248,255)]
    else:
        cols=scene(n)
        pal=[tuple(bytes.fromhex(v.split(':')[1])) for v in swatches[n]]
    group=[(up(g['tile'],-20),dark)]+[(up(k,-20),slate) for k in g['keys']]+list(zip(cols,pal))
    if n!='Desert':group.append((c(8,-10,-.95,17,.9,128),dark))
    view(group,(x,y,690,538),4.7,(0,0,1),-.24,.675)
    label(x+59,y+534,n,34)
    for j,tint in enumerate(pal):
        left=x+454+40*j
        ImageDraw.Draw(out).ellipse((left,y+545,left+28,y+573),fill=tint,outline='#899a99')
out.save(folder/'Preview.png')
