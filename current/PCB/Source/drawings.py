from verify import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as C
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import sys
for fn,file in [('r','segoeui'),('b','segoeuib')]:pdfmetrics.registerFont(TTFont(fn,'C:/Windows/Fonts/'+file+'.ttf'))
navy='#163946';mint='#e6f2ec';green='#17634f';gold='#f5b654';red='#bc4032';white='#ffffff';gray='#eef2f4';blue='#476579'
W,H=840,630
def text(x,y,s,n=12,b=False,k=navy):
    c.setFillColor(C(k));c.setFont('b' if b else 'r',n);c.drawString(x,H-y,s)
    assert x+pdfmetrics.stringWidth(s,'b' if b else 'r',n)<W-8,s
def box(x,y,w,h,k):
    c.setFillColor(C(k));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def line(x,y,u,v,k=navy,w=1.5):
    c.setStrokeColor(C(k));c.setLineWidth(w);c.line(x,H-y,u,H-v)
def label(x,y,w,t,n=11,sp=15):
    for s in simpleSplit(t,'r',n,w):text(x,y,s,n);y+=sp
    return y
def start(title,tag):
    box(0,0,W,67,navy);text(28,43,title,22,True,white);text(685,41,tag,12,True,gold)
def render(data,x,y,s,back=False):
    ol,t,b,tm,bm,pa,si,holes=data
    a=ol.bounds[2]
    def pos(u,v):return x+(a-u if back else u)*s,H-y+v*s
    def poly(o,k):
        p=c.beginPath()
        for sh in components(o):
            for ring in [sh.exterior,*sh.interiors]:
                for i,pt in enumerate(ring.coords):(p.moveTo if i==0 else p.lineTo)(*pos(*pt))
                p.close()
        c.setFillColor(C(k));c.drawPath(p,stroke=0,fill=1,fillMode=0)
    poly(ol,'#105644');poly(b if back else t,'#267960');poly(bm if back else tm,gold)
    if not back:poly(si,white)
    for u,v in holes:
        c.setFillColor(C(navy));c.circle(*pos(u,v),.2*s,fill=1,stroke=0)
def foot(s):
    line(28,588,810,588,gray,2);text(28,610,s,10,True,blue)
dk=read('Dock',24,74);tl=read('Tile',48,48)
for name in ['Dock','Tile']:
    c=Canvas(str(root/name/(name+'-Placement.pdf')),pagesize=(W,H))
    c.setTitle('V8 '+name+' PCB | Fabrication and component placement')
    start(name+' board   /   Top-side assembly','V8    •    '+name.upper())
    if name=='Dock':
        render(dk,58,562,6.25)
        text(40,87,'TOP    /    pads before assembly',11,True)
        for x,y,tag in [(225,127,'J2'),(225,229,'S2'),(225,330,'S1'),(225,528,'J1')]:
            text(x,y,tag,13,True,green);line(209,y-4,220,y-4,green)
        details=[('24 × 74 mm   /   1.0 mm FR-4','Two copper layers, 1 oz outer copper. Lead-free HASL or ENIG. The 1.0 mm thickness controls spring compression. All parts mount on top.'),
        ('J1 and J2   /   JST PH horizontal','Use S2B-PH-SM4-TB(LF)(SN). Face both mouths OUT toward the short ends. J1 at the bottom has pin 1 on the left. J2 at the top has pin 1 on the right. Pin 1 is +5 V. Pin 2 is ground. The four large anchor pads are isolated.'),
        ('S1 center and S2 outer   /   Harwin S1761-42R','Place each solder foot on its 4.50 × 3.00 mm gold rectangle. Fold on the LEFT at the silk bar, free spring pointing RIGHT. S1 is +5 V. S2 is GND. Keep the upper contact area clear of solder, coating and residue.'),
        ('Position check   /   millimeters','J1 (12, 5.2) and J2 (12, 68.8) use nominal body centers. S1 (11, 37) and S2 (11, 53) use solder land centers. The offset from the 12 mm centerline accommodates the asymmetric spring. Verify pick offsets against the tape.')]
        x,w=275,525
    else:
        render(tl,40,322,4.65);render(tl,40,570,4.65,True)
        text(41,89,'TOP    /    header lands',11,True);text(41,340,'BOTTOM    /    mating face',11,True)
        details=[('48 mm diameter   /   1.6 mm FR-4','Two copper layers, 1 oz outer copper. Order ENIG on the flat contact face for this prototype. Keep solder, paste and silk off the contact face. No bottom assembly.'),
        ('J1   /   Samtec TSM-102-01-T-SH','Place the header on TOP with both pins pointing LEFT along the arrow. Pin 1 is the lower pad (+5 V) by the dot. The upper pad is GND. No locating pegs. The insulator is offset left of the lands.'),
        ('Position check   /   millimeters','Use (10.72, 24.00) for the center of the plastic insulator. The solder pads are centered at (16, 22.73) and (16, 25.27). Confirm the 5.28 mm offset before approving placement. Check housing clearance with the actual jumper.'),
        ('Bottom contact check','The 12 mm center disc connects to J1 pin 1. The ring has a 24 mm inner diameter and 40 mm outer diameter and connects to J1 pin 2. Two masked vias sit outside the exposed tracks. Inspect both for tenting.')]
        x,w=289,503
    for i,(title,body) in enumerate(details):
        y=108+108*i;text(x,y,title,15,True,green);assert label(x,y+22,w,body,11.4,16)<y+109
    box(x,518,w,55,mint);label(x+12,539,w-24,'CPL origin is the lower-left of the bounding box, viewed from above. +X right, +Y up. Rotation is library-dependent. Match this drawing in the assembly preview.',11)
    foot('Readback of exported Gerbers   /   Enlarged view   •   Confirm part orientation, stack thickness and fabrication review before production.')
    c.save()
c=Canvas(str(root.parent/'Instructions/V8 wiring.pdf'),pagesize=(W,H));c.setTitle('V8 | Single station wiring')
start('One dock and one removable tile','V8    •    WIRING')
text(32,98,'POWER PATH    /    Check pin numbers with a meter before applying power.',12,True)
for x,w,title in [(30,147,'5 V supply'),(213,163,'Dock PCB'),(463,156,'Tile receiver'),(664,146,'ESP32-C3')]:
    box(x,119,w,137,gray);box(x,119,w,33,green);text(x+10,141,title,13,True,white)
for y,col,labels in [(185,red,['+5 V','1     to     S1','Disc     to     1','5V']),(231,navy,['Return','2     to     S2','Ring     to     2','GND'])]:
    for x,t in zip([44,227,477,680],labels):text(x,y,t,13,True,col)
    for a,b in [(177,213),(376,463),(619,664)]:line(a,y-5,b,y-5,col,3)
text(387,164,'Springs',10,True);text(396,213,'16 mm',10,True);text(217,273,'J1 or J2',10,True);text(485,273,'Header J1',10,True)
text(32,309,'LCD harness    /    Existing TileSix sketch',15,True,green)
for i,(a,b) in enumerate([('ESP32-C3','Round LCD'),('3V3','VCC and BL on tested module'),('GND','GND shared with receiver'),('GPIO4','CLK'),('GPIO6','DIN / MOSI'),('GPIO7','CS'),('GPIO3','DC'),('GPIO1','RST')]):
    y=326+i*29;box(32,y,372,27,navy if not i else gray);text(43,y+18,a,11,True,white if not i else navy);text(157,y+18,b,11,not i,white if not i else navy)
text(434,309,'Connection order',15,True,green)
y=340
for n,s in enumerate(['Disconnect USB and switch off dock power. Use a regulated 5 V current-limited supply. Use one JST PH input only. Both ports share one bus.','Leave the receiver leads off the ESP32. With power off, check continuity and isolation. Seat the tile before energizing. Verify +5 V at the lower header pin relative to the upper pin when the header points left.','Switch off before connecting 5V and GND, lifting or rotating. Repeat the polarity test at all six angles. Power through USB only when off the dock.']):
    text(434,y,str(n+1),13,True,green);y=label(456,y,347,s,11.1,15)+20
foot('The second dock socket is live when powered. Leave it empty for this test. No onboard fuse, reverse-polarity protection or power interlock.')
c.save()
