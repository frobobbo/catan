from build import *
from PIL import Image,ImageDraw,ImageFont
def sec(obj,a=0):
    return spin(obj,-a).rotate((-90,0,0)).slice(0).to_polygons()
def profile(o):return sec(o,30)
out=Image.new('RGB',(1650,1020),'#f5f7f6')
d=ImageDraw.Draw(out)
def text(x,y,t,s=26,b=False,c='#153b49'):
 d.text((x,y),t,font=ImageFont.truetype('segoeui'+('b' if b else '')+'.ttf',s),fill=c)
text(48,26,'Ore tile    /    Reinforced side catches',43,True)
text(49,98,'25 mm base in section     â€¢     Inside of the tile is to the left in each view.',27)
def plot(obj,color,rot=30):
    for poly in sec(obj,rot):
        d.polygon([(offset+22*(x-38),848-22*z) for x,z in poly],color)
old=read_mesh('OreTileV7/Base 25 mm')
new=buildbase(25)
cut=spin(block(53,0,7.8,9,11.79,25),30)
for i,(title,base,desc) in enumerate([('Original V7',old,'Square shoulder'),('V7.1 replacement',new,'Rounded shoulder and tapered arm'),('Repair for V7',old-cut,'Bond the orange foot to the old base')]):
    offset=60+530*i
    text(offset,158,title,32,True)
    rect=(offset+68,204,offset+435,860)
    temp=out.copy()
    plot(base,'#546e85')
    plot(up(full,25),'#438568')
    if i==2:plot(orient(section(25,True)),'#e39139',0)
    crop=out.crop(rect)
    out.paste(temp)
    out.paste(crop,rect)
    text(offset,882,desc,23,True)
    if i<2:d.line((offset+464,170,offset+464,932),'#c6d4d5',2)
text(48,955,'Green = existing lid       Blue = base       Orange = separate side-printed repair tab',25)
out.save(root/'Tab comparison.png')
out.resize((825,510)).save(root/'small.png')
