from pathlib import Path
import math, csv,zipfile
from collections import defaultdict
root=Path(__file__).resolve().parents[1]/'Boards'
# All board coordinates below are mm, origin at mechanical center, +Y up.
# One stroke lettering for polarity and component references.
font={'0':'016545012321034565','1':'137','2':'012543678','3':'01254345678','4':'0345258','5':'210345876','6':'2103678543','7':'01258','8':'012587630345','J':'258763','S':'210345876','V':'0367852','G':'210367854','T':'012147','D':'0612586','N':'6028','R':'60254348','X':'08 26','P':'602543','+':'17 35','-':'35','A':'6028 35','I':'01217 678','B':'0630125876345','F':'602 34','C':'2103678','K':'06 246 48','H':'06 28 35','W':'067852 47','E':'2103678 34','L':'0678','O':'012587630','U':'067852','M':'60428'}
font.update({'0':'012587630','1':'147','N':'6082','V':'072','D':'6015876','A':'6128 35','R':'60125438','P':'6012543','J':'25876','Y':'042 47'})
class Gerber:
 def __init__(self,w,h):
    self.ox=w/2;self.oy=h/2;self.ops=[];self.aps={}
 def xy(self,x,y):return f'X{round(1e6*(self.ox+x))}Y{round(1e6*(self.oy+y))}'
 def tool(self,w,h=None):
    a=f'C,{w:.5f}' if h is None else f'R,{w:.5f}X{h:.5f}'
    self.ops.append(f'D{self.aps.setdefault(a,10+len(self.aps))}*')
 def flash(self,x,y,w,h=None):self.tool(w,h);self.ops.append(self.xy(x,y)+'D03*')
 def path(self,w,*pts):
    self.tool(w)
    for i,pt in enumerate(pts):self.ops.append(self.xy(*pt)+('D01*' if i else 'D02*'))
 def label(self,x,y,msg,k=.52):
    for j,ch in enumerate(msg):
        if ch==' ':continue
        for path in font[ch].split():
            self.path(.16,*[(x+j*k*2.7+int(p)%3*k*.87,y+(2-int(p)//3)*k) for p in path])
 def save(self,p):
    lines=['G04 V8 mm 4.6 absolute top view*','%FSLAX46Y46*%','%MOMM*%','%LPD*%']+[f'%ADD{i}{a}*%' for a,i in self.aps.items()]+['G01*']+self.ops+['M02*']
    p.write_text('\n'.join(lines)+'\n',encoding='ascii')
def board(name,w,h):
    out=root/name;out.mkdir(exist_ok=True)
    lay={k:Gerber(w,h) for k in 'GTL GBL GTS GBS GTP GTO GKO'.split()}
    T,B,TM,BM,P,S,E=lay.values()
    holes=[];parts=[];bom=[]
    def via(x,y,net):
        holes.append((x,y,net))
        for g in [T,B]:g.flash(x,y,1.1)
    def smt(x,y,a,b):
        T.flash(x,y,a,b);TM.flash(x,y,a+.1,b+.1);P.flash(x,y,a-.09,b-.09)
    def place(ref,x,y,rot,mpn,desc):parts.append([ref,round(w/2+x,4),round(h/2+y,4),'Top',rot,mpn,desc])
    if name=='Dock':
        E.path(.1,(-12,-37),(12,-37),(12,37),(-12,37),(-12,-37))
        for i,s in enumerate([1,-1]):
            def xy(x,y):return x*s,y*s
            # For J1, pin 1 on left. J2 is rotated 180 degrees.
            for j in [-1,1]:
                smt(*xy(j,-28.8),1.05,3.6)
                smt(*xy(j*3.35,-34.6),1.5,3.4)
            S.flash(*xy(-1,-26.15),.65)
            S.label(-3.1*s-.45,-26.6*s-.58,'+')
            S.label(3*s-.45,-26.6*s-.58,'-')
            S.label(5.4,-33*s,'J'+str(i+1))
            for a in [-1,1]:S.path(.16,(4.6*a,-27*s),(4.6*a,-36.25*s))
            place('J'+str(i+1),0,-31.8*s,180*i,'S2B-PH-SM4-TB(LF)(SN)','Mouth faces '+('-Y' if s==1 else '+Y')+'; dot = 1 (+5V)')
        for i,y in enumerate((0,16)):
            smt(-1,y,4.5,3)
            S.path(.16,(-3.75,y-1.96),(-3.75,y+1.96))
            S.label(-2.15,y+2.45,'S'+str(i+1))
            S.label(-2.4,y-3.9,('5V','GND')[i])
            place('S'+str(i+1),-1,y,0,'S1761-42R','Fold -X; free end +X; '+('5V' if i==0 else 'GND'))
        T.path(1,(-1,-28.8),(-1,-24),(-7,-18),(-7,17),(-3,21),(1,21),(1,28.8))
        T.path(1.4,(-7,0),(-1,0))
        for x,y in [(1,-24),(-1,24),(4,16)]:via(x,y,'GND')
        for x,y,_ in holes:BM.flash(x,y,.85)
        T.path(1,(1,-28.8),(1,-24));T.path(1,(-1,28.8),(-1,24))
        T.path(1.3,(-1,16),(4,16))
        B.path(1.6,(1,-24),(7,-18),(7,16),(7,18),(1,24),(-1,24))
        B.path(1.6,(7,16),(4,16))
        S.label(-6.5,-12,'V8 DOCK',.65)
        S.label(-7,-16,'1 +5V 2 GND',.49)
        bom=[['Power input or link','J1,J2','JST','S2B-PH-SM4-TB(LF)(SN)','PH 2P side entry SMT',2],['Spring contact','S1,S2','Harwin','S1761-42R','3.0 x 4.5 mm land',2]]
    else:
        # Router centerline is a true 48 mm circle
        E.tool(.1);E.ops+=['G75*',E.xy(24,0)+'D02*','G03'+E.xy(-24,0)+'I-24000000J0D01*','G03'+E.xy(24,0)+'I24000000J0D01*','G01*']
        for g,outer,inner,center in [(B,40.5,23.5,12.5),(BM,40,24,12)]:
            g.flash(0,0,outer);g.ops.append('%LPC*%');g.flash(0,0,inner);g.ops.append('%LPD*%');g.flash(0,0,center)
        via(0,-8,'5V');via(0,21.45,'GND')
        B.path(1.2,(0,-8),(0,0));B.path(1.2,(0,21.45),(0,18))
        for y in [-1.27,1.27]:smt(-8,y,3.18,1.27)
        T.path(1,(-8,-1.27),(-4.5,-1.27),(0,-5.77),(0,-8))
        T.path(1,(-8,1.27),(-4.5,1.27),(0,5.77),(0,21.45))
        S.flash(-6,-2.8,.68);S.label(-10,-4.25,'+5V');S.label(-10,3,'GND')
        S.path(.16,(-14.85,3.2),(-11.45,3.2),(-11.45,-3.2),(-14.85,-3.2))
        S.label(-14.5,-5.3,'J1');S.label(3,1,'V8 TILE',.78);S.label(3,-3,'1 +5V',.62)
        S.label(3,-6,'2 GND',.62);S.path(.2,(-20,0),(-16,0));S.path(.2,(-18.5,1),(-20,0),(-18.5,-1))
        place('J1',-13.28,0,90,'TSM-102-01-T-SH','Pins -X; pin 1 lower (-Y); origin = insulator center')
        bom=[['Tile power','J1','Samtec','TSM-102-01-T-SH','2.54 mm 2P SMT horizontal',1]]
    drill=['M48',';TYPE=PLATED','METRIC,TZ','T01C0.400','%','T01']+[f'X{x+w/2:.4f}Y{y+h/2:.4f}' for x,y,_ in holes]+['M30']
    with zipfile.ZipFile(out/(name+'-Gerbers.zip'),'w',8) as z:
        for code,g in lay.items():
            if not g.ops:continue
            dest=out/(name+'.'+code);g.save(dest);z.write(dest,dest.name);dest.unlink()
        z.writestr(name+'-PTH.drl','\n'.join(drill)+'\n')
    for filename,rows in [('BOM',[['Comment','Designator','Manufacturer','MPN','Footprint','Quantity']]+bom),('CPL',[['Designator','Mid X','Mid Y','Layer','Rotation']]+[p[:5] for p in parts]),('Assembly',[['Reference','X mm','Y mm','Side','Rotation CCW','MPN','Orientation']]+parts)]:
        with (out/(name+'-'+filename+'.csv')).open('w',newline='') as f:csv.writer(f).writerows(rows)
board('Dock',24,74);board('Tile',48,48)
