from mechanics import *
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
out=Image.new('RGB',(1800,1020),bg)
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
 for size in [5,14,26]:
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
d=ImageDraw.Draw(out)
view(modeltile(),(10,161,875,710),6.45,(0,0,12),-.23,.78)
view(modeldock(),(903,161,876,710),6.6,(0,0,3),.23,.79)
label(55,28,'ALPINE MINE     /     V8',39,True)
label(56,109,'Tile interior    •    25 mm shell',32,True)
label(956,109,'Power dock    •    4 mm deck',32,True)
label(57,887,'Top-load receiver with two orange clamps.',27)
label(57,933,'Six floor openings clear the dock connectors.',27)
label(957,887,'Spring contacts face up. Power enters at either end.',27)
label(957,933,'The printed rim locates the tile before it seats.',27)
out.save(root.parent/'V8 assembly.png')
out.resize((900,510)).save(root.parent.parent/'preview.png')
