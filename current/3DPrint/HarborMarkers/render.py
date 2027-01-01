from markers import *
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
rgb=[ImageColor.getrgb(c) for c in colors]
out=Image.new('RGB',(1800,1430),bg)
d=ImageDraw.Draw(out)
def tx(x,y,t,size,b=True):
    f=ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if b else '')+'.ttf',size)
    assert x+d.textlength(t,font=f)<1785,t
    d.text((x,y),t,font=f,fill=dark)
def badge(name):
    return [(p,c) for p,c in zip(build_marker(name)[0],rgb)]
def shift(parts,x=0,y=0,z=0):
    return [(o.translate((x,y,z)),c) for o,c in parts]
port=shift(list(zip(model('Harbor'),rgb)),y=-31)
tx(52,30,'Tidewater     /     Lift-off harbor markers',51)
tx(54,108,'One of each resource and four general ports     •     Same fit on Harbor, East and West',30,False)
for i,n in enumerate(types):view(badge(n),(15+295*i,173,292,218),7.65,(0,6,0),0,.95)
d.line((54,421,1744,421),fill=stone,width=3)
# Show the underside with the mast gap and two side guides.
under=[(o.rotate((0,180,0)),c) for o,c in badge('Wood')]
view(under,(20,460,550,300),13.9,(0,6,0),-.04,.82)
view(port,(24,775,550,320),8.9,(0,0,28),0,.94)
tx(55,1113,'01    Match the gap',32)
tx(55,1180,'The two short ribs fit between the',25,False)
tx(55,1219,'sails and the hull. The longer guides',25,False)
tx(55,1258,'sit outside the sails.',25,False)
view(port+shift(badge('Wood'),z=57),(600,454,569,620),9.4,(0,0,37),.15,.55)
tx(618,1113,'02    Lower straight down',32)
tx(618,1180,'Face the name toward land.',25,False)
tx(618,1219,'Rest the marker on the sail tops.',25,False)
tx(618,1258,'There is no snap or glue.',25,False)
view(port+shift(badge('Wood'),z=28.6),(1192,454,579,620),10.8,(0,0,25),.08,.83)
tx(1215,1113,'03    Lift to swap',32)
tx(1215,1180,'Keep both bridges visible.',25,False)
tx(1215,1219,'Lift the marker by its sides.',25,False)
tx(1215,1258,'Remove it before moving the board.',25,False)
tx(55,1360,'Start with one 3:1 marker. If it binds, check the ribs for strings before trying the loose fit.',29)
out.save('Attachment.png')
out.resize((990,787)).save('Preview.png')
