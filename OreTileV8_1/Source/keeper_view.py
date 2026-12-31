from keeper import *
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

out=Image.new('RGB',(1720,1020),bg)
d=ImageDraw.Draw(out)
def text(x,y,t,size,bold=False,c=(22,46,65)):
    f=ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if bold else '')+'.ttf',size)
    assert d.textlength(t,font=f)+x<1715,t
    d.text((x,y),t,fill=c,font=f)
text(48,25,'LCD keeper   /   6.2 mm pocket',47,True)
text(48,101,'V8.1 LCD lids     •     White plug toward the open end     •     Orange highlights are part of the same print',26)
d.line((48,164,1660,164),fill=(190,210,208),width=3)
def flip(obj):
    return obj.rotate((0,180,0)).translate((0,0,9.4))
def ring(o):return [(o(wall),slate),(o(seats(6.2)-wall),orange)]
view(ring(lambda x:x),(20,205,830,595),15.5,(0,3,4),.30,.706)
board=[(disc(18.75,.4,3.5)+box(0,17,1,14.3,9,2.7),(36,79,143)),
       (box(0,-8,3.9,20,6,4.0),(244,239,211)),(box(-6,3,3.9,5,6,1.2),dark)]
for x,y in centres:
    board.append((rod(x,y,1.75,3.9,2.1)-rod(x,y,.74,3,4),gold))
for s in [-1,1]:
    for i in range(-2,3):board.append((box(s*13.4,i*2.2,3.9,2.6,1.35,.85),metal))
for a in [-25,90,205]:
    x,y=23*math.cos(math.radians(a)),23*math.sin(math.radians(a))
    board.append((rod(x,y,1.98,9.4,1.4)-box(x,y,10.2,2.8,.56,1)-box(x,y,10.2,.56,2.8,1),dark))
view(board+ring(flip),(870,180,820,650),14,(0,3,5),0,1)
text(48,832,'01    Inside face',31,True,green)
text(48,896,'Four equal-height pads limit lift at the brass fittings.',26)
text(48,940,'The open middle clears the board components.',26)
text(895,832,'02    Installed from the back',31,True,green)
text(895,896,'Use only the three outer screws. The four inner',26)
text(895,940,'holes let you inspect alignment. Do not screw into them.',26)
out.save(source/'LCD-closeup.png')
