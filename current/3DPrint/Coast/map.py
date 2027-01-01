from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import zipfile
p=Path('.')
im=Image.open('Coast.png').crop((0,0,1050,1160))
bg=im.getpixel((0,0)); out=Image.new('RGB',(1490,1510),bg)
out.paste(im,(220,165))
d=ImageDraw.Draw(out)
def label(x,y,t,n=29,b=True,col='#19364A',align='mm'):
    d.text((x,y),t,fill=col,font=ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if b else '')+'.ttf',n),anchor=align)
label(745,51,'FRAME PLACEMENT     /     TOP VIEW',38)
for x,y,name in [(745,150,'Harbor'),(1055,245,'West-Reverse'),(1290,452,'Islets'),(1320,755,'East'),(1290,1049,'Harbor'),(1055,1266,'West'),(745,1363,'Islets'),(435,1266,'East'),(200,1049,'Harbor'),(170,755,'West'),(200,452,'Islets'),(435,245,'East-Reverse')]:
    label(x,y,name,30 if "-" in name else 36)
d.rectangle((476,610,1010,890),fill=bg)
label(745,658,'Align the cable paths',39)
label(745,725,'Run all five dock channels vertically.',28,False)
label(745,785,'Face the notches toward land.',28,False)
label(745,845,'Fit the butterfly keys underneath.',28,False)
label(745,1448,'Reverse changes the cable tunnels underneath. Keep these two pieces beside the top Harbor.',25,False)
out.save('Placement.png')
out.resize((596,604)).save('map-check.png')
