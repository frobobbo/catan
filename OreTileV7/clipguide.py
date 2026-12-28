from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
im=Image.new('RGB',(1540,760),'#f4f6f5')
d=ImageDraw.Draw(im)
def label(x,y,t,n=28,b=False,c='#223d52'):
 d.text((x,y),t,font=ImageFont.truetype('segoeui'+('b' if b else '')+'.ttf',n),fill=c)
def panel(x,offset):
 def project(a,z):return x+int(46*(a-47)),int(483-46*z)
 def poly(v,col):d.polygon([project(*p) for p in v],col)
 poly([(47,offset),(52.55,offset),(52.55,offset+1.65),(51.2,offset+1.65),(51.2,offset+3),(47,offset+3)],'#438668')
 poly([(52.9,-1.8),(54.4,-1.8),(54.4,3.8),(53.35,3.8),(51.8,2.25),(51.8,1.95),(52.9,1.8)],'#536981')
 if offset:
  d.line((x+115,320,x+115,443),'#b06d24',7)
  d.polygon([(x+99,430),(x+131,430),(x+115,455)],'#b06d24')
  label(x+16,208,'Lid',26,True,'white')
  label(x+425,333,'Sloped tip',25,True)
  label(x+425,368,'flexes out',25)
 else:
  label(x+16,390,'Lid',26,True,'white')
  d.line((x+297,342,x+504,342),'#df9637',7)
  d.polygon([(x+493,327),(x+493,357),(x+518,342)],'#df9637')
  label(x+413,265,'Release',26,True)
  label(x+425,413,'Base clip',25,True)
label(50,24,'V7   /   Clip fit at the lid edge',43,True)
label(51,91,'Section through one of the four catches. The outside of the tile is on the right in each view.',26)
panel(70,4);panel(827,0)
d.line((765,156,765,710),'#bccacd',2)
label(70,615,'01    Press straight down',32,True)
label(70,668,'Align all four slots. Press near the edges.',25)
label(827,615,'02    Check the hook overlaps the ledge',30,True)
label(827,668,'To open, ease the clip outward and lift the edge.',25)
im.save('Clip guide.png')
