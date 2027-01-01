from PIL import Image,ImageDraw,ImageFont
from math import cos,sin,pi,sqrt
from pathlib import Path
r=Path(__file__).parent
im=Image.new('RGB',(2200,1620),'#F6F6F0')
d=ImageDraw.Draw(im)
ink='#153747'
def text(x,y,t,size,b=True,c=ink,anchor='lm'):
    d.text((2*x,2*y),t,font=ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if b else '')+'.ttf',size*2),fill=c,anchor=anchor)
colors=['#106F71','#9A4F25','#485584','#374852']
h=63*sqrt(3)/2
def rot(x,y,i):
    a=i*pi/3
    return x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)
cells={}
for i in range(6):
    for x,y in [(94.5,-h),(189,0),(189,-2*h)]:
        a,b=rot(x,y,i)
        k=round(a/94.5),round(b/h)
        assert k not in cells
        cells[k]=i
cells[0,0]=6
assert len(cells)==19 and [sum(x==a for x,y in cells) for a in range(-2,3)]==[3,4,5,4,3]
from build import layout
pos,seams,coast=layout()
text(40,42,'Linked docks   /   Water border',32)
text(42,83,'Top view     •     The gold pairs mark butterfly keys underneath the board.',17,False)
def pt(x,y):return (round(2*(335+1.07*x)),round(2*(439-1.07*y)))
def local(x,y,a,u,v):
    z,w=rot(u,v,a/60)
    return pt(x+z,y+w)
for (x,y),i in pos.items():
    col=colors[i%3 if i!=6 else 3]
    d.polygon([local(x,y,a,63,0) for a in range(0,360,60)],col,outline='#F6F6F0',width=2)
    d.line([pt(x,y-h),pt(x,y+h)],fill='#DBECE4',width=9)
    X,Y=pt(x,y)
    d.ellipse([X-39,Y-39,X+39,Y+39],fill=col,outline='#FFFFFF',width=2)
    text(X/2,Y/2-1,'ABC'[i%3]+str(1+i//3) if i<6 else 'S',19,True,'white','mm')
for x,y,a,*_ in seams+coast:
    for off in (-15,15):
        d.polygon([local(x,y,a,u,v+off) for u,v in [(-7,-4),(0,-2),(7,-4),(7,4),(0,2),(-7,4)]],'#FFC162',outline='#60370D',width=1)
text(672,151,'Seven modules',24)
for i,s in enumerate(['A1 + A2     Vertical slots as printed','B1 + B2     Rotate 60° counterclockwise','C1 + C2     Rotate 120° counterclockwise','S                 New center dock']):
    text(672,194+33*i,s,16,True,colors[i])
text(672,348,'Turn the second copy another 180°.',17,False)
text(672,376,'All five cable paths should run vertically.',17,False)
text(672,447,'Join from the center out',23)
for j,s in enumerate(['48 keys link the seven modules.','60 more secure the twelve frame pieces.','Each straight land edge takes two keys.','','Fit the open side of each dock upward.','The table holds the keys underneath.','Use Coast / Placement.png for the border.']):
    text(672,503+j*31,s,17,False)
text(45,783,'24 dock seams + 30 water edges   /   2 keys per joint   /   108 keys total',18)
im.resize((1100,810),Image.Resampling.LANCZOS).save(r/'Layout.png')
