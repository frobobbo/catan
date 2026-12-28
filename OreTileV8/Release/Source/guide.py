from drawings import *
import drawings as dr
import pymupdf as fitz
from pathlib import Path
import csv
def link(x,y,s,url):
    text(x,y,s,10,True,green)
    c.linkURL(url,(x,H-y-2,x+pdfmetrics.stringWidth(s,'b',10),H-y+10),relative=0)
def group(x,y,title,body,width=360):
    text(x,y,title,14,True,green)
    return label(x,y+22,width,body,11.1,15)+15
def callout(y,t):
    box(28,y,782,60,mint);end=label(42,y+23,750,t,11.5,16);assert end<y+71
parts=[
 ('1','Tile PCB','48 mm round, FR-4, 1.6 mm, ENIG','Order from Tile Gerbers, top assembly',''),
 ('1','Dock PCB','24 × 74 mm, FR-4, 1.0 mm','Order from Dock Gerbers, top assembly',''),
 ('2','Dock S1, S2','Harwin S1761-42R','Assembled on dock','https://www.digikey.com/en/products/detail/harwin-inc/S1761-42R/2264565'),
 ('2','Dock J1, J2','JST S2B-PH-SM4-TB(LF)(SN)','Assembled on dock','https://www.digikey.com/en/products/detail/jst-sales-america-inc/S2B-PH-SM4-TB/926655'),
 ('1','Tile J1','Samtec TSM-102-01-T-SH','Assembled on tile receiver','https://www.digikey.com/en/products/detail/samtec-inc/TSM-102-01-T-SH/2685533'),
 ('1','Supply cable','JST PH 2 pin, 100 mm, Adafruit 261','Check polarity before connecting','https://www.adafruit.com/product/261'),
 ('2','Receiver leads','2.54 mm F–F, 26 AWG, low profile','Use red and black, e.g. Pololu 4563','https://www.pololu.com/product/4563'),
 ('12','Disc magnets','6 × 2 mm, axially magnetized','6 per half, check actual thickness',''),
 ('2','Receiver clamps','M2 × 5 mm pan heads','One per printed clamp',''),
 ('1','Controller','ESP32-C3 SuperMini with headers','Reuse board and V6.1 cradle',''),
 ('1','Display','1.28 inch GC9A01 SPI and cable','Reuse LCD and V6.1 keeper',''),
 ('2 + 3','Existing screws','M2 × 6 cradle and M2 × 14 LCD','Reuse V7 internal hardware',''),
 ('1','Bench supply','Regulated, current-limited 5 V DC','Insulated connection to PH lead',''),
 ('1 set','Printed parts','One V8 base, dock, 2 clamps, 12 plugs','Reuse Summit lid, cradle and keeper','')]
with (root/'Parts list.csv').open('w',encoding='utf-8-sig',newline='') as f:
 csv.writer(f).writerows([['Quantity','Item','Specification','Use','Example link']]+parts)
c=dr.c=Canvas(str(root.parent/'pages.pdf'),pagesize=(W,H))
start('Alpine Mine    /    Harwin power dock','V8    •    REV A')
c.drawImage(str(root/'V8 assembly.png'),25,112,width=790,height=448)
callout(504,'One removable tile and one dock. The shell keeps the V7.1 lid clips and V6.1 mounts. The new contacts replace the probes, sleeves and plate. Print the small gauges first. This is a digitally checked prototype awaiting a physical fit and power test.')
foot('01    /    Order the two V8 boards separately. Do not use the old Contact48 Gerbers. All dimensions in this guide are millimeters.')
c.showPage()
start('Parts for one station','V8    •    PARTS')
for i,row in enumerate([('Qty','Item','Specification','Use','')]+parts):
 y=86+29*i;box(28,y,782,28,navy if i==0 else (gray if i%2 else mint))
 for j,(x,s) in enumerate(zip((37,88,248,526),row[:4])):
    if i and j==1 and row[4]:link(x,y+18,s,row[4])
    else:text(x,y+18,s,10.4,j==0 or i==0,white if i==0 else navy)
label(30,548,766,'Green part links open example listings. Assembled boards already include S1, S2 and the three headers. For fit checks, have calipers, an M2 bottoming tap, a multimeter, a straightedge and a plastic pick ready.',11.1)
foot('02    /    See Parts list.csv for purchasing links. Choose the actual controller and display pinout before applying power.')
c.showPage()
start('Print and fit the magnets','V8    •    PRINT')
a=group(30,106,'1    Select the shell height','Print one Tile base only. Choose 25 mm if the ESP32 leads stay below 24 mm above the outside bottom. Otherwise choose 30 mm and check for 29 mm clearance. The original LCD and cradle stay in place. Use the 30 mm option if the jumper housings touch the lid.')
a=group(30,a,'2    Print the small gauge first','Use PETG, 100% scale and the same hole compensation as the final print. Start at 0.20 mm layers with 4 walls and 20% infill. For the 1.1 mm dock floor and fine plug lips, use 0.10 mm layers or adaptive layers at the seating surfaces. Avoid a flared first layer.')
a=group(30,a,'3    Match the gauge to the STL','Dots mark the bores. One dot = 5.90, two = 6.00, three = 6.10 and four = 6.20. Choose a firm thumb fit on a cooled sample. Do not hammer a magnet or crack the thin roof. Try the gauge upside down as well for the dock print direction.')
a=group(30,a,'4    Select a matching pair','STL contains the 6.00 mm default. Fits/D590, D610 and D620 contain other base and dock sizes. Print the dock with rim up, the base floor down and the two clamps flat side down. Keep support out of the clips and PCB seats. Inspect the short bridges over the six dock magnet wells.')
b=group(433,106,'5    Set polarity before installing','Place a matched magnet pair together. Mark the faces that attract. Insert one marked face toward the skin from inside the tile and its mate toward the skin from underneath the dock. Repeat with identical upward polarity at every dock location. Dry-check all six rotations before plugging the holes.')
b=group(433,b,'6    Press in the retaining plugs','Both magnet arrays sit behind 0.6 mm skins. Fit 12 plugs with the taper first, broad face flush or slightly below the surface. Start with 6.72 mm. The 6.64 and 6.80 alternatives adjust plug fit only. Check each plug and magnet for movement. The tile and dock must sit flat.')
b=group(433,b,'7    Check hold-down force','The two contacts together exert at least 3 N at the specified 2.5 mm working height. Check the fully weighted tile on every rotation. Any lifted edge or intermittent connection is a failed test. Magnet grade, actual thickness and the printed gap affect attraction.')
assert max(a,b)<531,(a,b)
callout(513,'Loose magnets are a serious ingestion hazard. Keep this prototype and all parts away from children and pets. Friction fits need physical verification. Stop using the assembly if a plug can loosen or a magnet can escape.')
foot('03    /    The fit gauge consumes little filament. Print spare plugs in the chosen size. Do not leave a proud plug under the dock.')
c.showPage()
start('Fit both boards without glue','V8    •    ASSEMBLY')
a=group(30,105,'1    Check the printed seats','Use Receiver fit gauge and Dock fit gauge to test the board edges. Check for burrs and remove panel tabs. Clear any strings without cutting away the small ribs. The seats have clearance between ribs. Sand only the rib that binds. Never force a board or flex a solder joint.')
a=group(30,a,'2    Fit the powered dock','Place the 24 × 74 mm PCB spring side up in the long recess. Press on the board edges, away from the contacts. Both PH mouths face the cable channels. Use the two finger reliefs for removal. Seat the PCB fully against the 1.1 mm floor. Reject a loose, bowed or rocking board.')
a=group(30,a,'3    Install the receiver','Hold the base with USB away from you. Fit the jumper wires first. Lower the disc into the circular seat from inside with the gold rings facing down and the header pointing left into the wire relief. Route the leads up before the nearby magnet. The board rests on the 0.6 mm ledge.')
a=group(30,a,'4    Secure both printed clamps','Tap the two small bosses M2 to about 4 mm depth from the top. Turn each clamp over with the toe down and inward on the PCB edge. Use one M2 × 5 screw per clamp. Tighten lightly. Check the board stays flat and cannot lift.')
b=group(433,105,'5    Confirm the stack with a depth gauge','Dock floor 1.10 + PCB 1.00 = 2.10 mm. Tile seat 4.00 + receiver recess 0.60 = 4.60 mm. The nominal mating gap is 4.60 less 2.10 = 2.50 mm. The 6.4 mm dock includes a 2.4 mm locating rim. The previous 11 mm dock had an 8 mm seating height.')
b=group(433,b,'6    Protect the springs','Harwin free height is 3.5 mm and minimum working height is 1.75 mm. Verify the actual gap near both springs. Aim for 2.50 mm. A 1.6 mm dock PCB would reduce it to 1.90 mm before tolerances. Do not substitute it. Lower and lift vertically with power off.')
b=group(433,b,'7    Refit the electronics','Fit the V6.1 cradle and screen keeper to the original V7 lid and V8 shell as appropriate. The controller sits in the shell, USB toward the rear. Check the receiver jumper and LCD lead paths. Keep all six relief windows clear. Press near each lid latch. Handle the base when lifting.')
assert max(a,b)<535,(a,b)
callout(516,'Before ordering a batch, verify spring return, 5 V polarity, voltage under load and contact stability in all six orientations. Neither production tolerances nor clip and magnet retention have been tested on a physical print.')
foot('04    /    See the next page for wiring and the final two pages for board orientation.')
c.showPage()
c.save()
doc=fitz.open(root.parent/'pages.pdf')
for path in [root/'V8 wiring.pdf',root/'Boards/Dock/Dock-Placement.pdf',root/'Boards/Tile/Tile-Placement.pdf']:
 with fitz.open(path) as pdf:doc.insert_pdf(pdf)
doc.set_toc([[1,s,i] for i,s in enumerate(['V8 assembly','Parts list','Print and magnets','Fit both PCBs','Wiring','Dock placement','Tile placement'],1)])
doc.set_metadata({'title':'Alpine Mine V8 | Build and PCBA guide'})
doc.save(root/'V8 build guide.pdf',deflate=True,garbage=4)
