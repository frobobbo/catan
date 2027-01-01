"""Build the current illustrated manual."""
from pathlib import Path
import csv, io
import pymupdf as pdf
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.lib.colors import HexColor

root=Path(__file__).resolve().parent
pr=root.parent/'3DPrint'
board=root.parent/'BoardView'
pcb=root.parent/'PCB'
for key,name in [('R','segoeui'),('B','segoeuib')]:
    fm.registerFont(TTFont(key,'C:/Windows/Fonts/'+name+'.ttf'))
buf=io.BytesIO()
c=Canvas(buf,pagesize=(840,630))
ink='#173648'
green='#126751'
gold='#FFBD5E'
pale='#EAF3F0'
paper='#F4F6F5'
toc=[]
def box(x,y,w,h,color):
    c.setFillColor(HexColor(color))
    c.rect(x,630-y-h,w,h,fill=1,stroke=0)
def txt(x,y,s,size=13,font='R',color=ink):
    c.setFont(font,size)
    c.setFillColor(HexColor(color))
    assert x+fm.stringWidth(s,font,size)<837,s
    c.drawString(x,630-y,s)
def pic(file,x,y,w,h,crop=None):
    im=Image.open(file)
    if crop: im=im.crop(crop)
    k=min(w/im.width,h/im.height)
    a,b=im.width*k,im.height*k
    c.drawImage(ImageReader(im),x+(w-a)/2,630-y-(h+b)/2,a,b,mask='auto')
def start(title,tag):
    toc.append([1,title,len(toc)+1])
    box(0,0,840,77,ink)
    txt(31,28,'TIDEWATER     /     BUILD GUIDE                                     '+tag.upper(),11,'B',gold)
    txt(30,60,title,25,'B','#FFFFFF')
    txt(770,55,'%02d'%len(toc),22,'B',gold)
def end(s):
    box(0,579,840,51,pale)
    lines=simpleSplit(s,'B',12,775)
    assert len(lines)<=2
    for i,line in enumerate(lines): txt(31,609-(len(lines)-1)*8+i*16,line,12,'B',green)
    c.showPage()
def section(x,y,w,title,body,limit):
    txt(x,y,title,16,'B',green)
    for i,line in enumerate(simpleSplit(body,'R',13,w)):
        assert y+24+i*18<limit,(title,line)
        txt(x,y+24+i*18,line)
def grid(title,tag,items,note):
    start(title,tag)
    for i,(heading,body) in enumerate(items):
        y=115+(i%3)*161
        section(32+401*(i//3),y,370,heading,body,y+139)
    end(note)

def panel(title,tag,image,items,note):
    start(title,tag)
    box(0,77,518,502,paper)
    pic(image,11,83,496,488)
    for i,(heading,body) in enumerate(items):
        y=112+i*158
        section(533,y,282,heading,body,y+145)
    end(note)
def full(title,tag,image,note):
    start(title,tag)
    pic(image,18,83,804,489)
    end(note)
panel('Build the 19-tile board','Assembly and fit checks',board/'Table.png',[
('01    Print a trial first','Start with the joint samples and one electronic tile. Confirm your key fit, wire clearance and controller mount before printing the full set.'),
('02    Build the foundation','Pages 2–5 cover the print list and seven linked dock sections. Pages 6–11 cover magnets, electronics, the lid and testing.'),
('03    Finish the coastline','Pages 12–15 show the frame, two bridges per ship and removable markers. Find hardware on page 16 and wiring on pages 17–19.')],
'The picture simulates a roll of 6. The supplied sketch tests one display. The docks carry power only. A full-board power system and automatic dice control are unverified.')
grid('Print list for one board','Paths start in current / 3DPrint',[
('01    Six terrain designs','Print 4 each of Forest, Fields and Pasture, 3 each of Summit and Clay Hills, and 1 Desert. Summit is in Lid. The other five are in Terrain. Use one X2D project or one single-material STL per lid.'),
('02    Shells and electronics','Use 19 integrated bases and 76 side clips. For 18 powered tiles, add 18 controller keepers, 18 LCD keepers and 36 receiver clamps. Leave the Desert shell empty and its dock position unpowered.'),
('03    Dock modules','In LinkedDock print Triple-A, Triple-B and Triple-C twice each, plus Center once. Print three batches of 36 keys in one tested fit. A batch of 38 covers provides one per channel end.'),
('04    Tidewater coast','Print three Harbor and three Islets corners. Add two East and two West sides, plus one East-Reverse and one West-Reverse. See page 12 before loading the plates.'),
('05    Lift-off markers','Print the nine-piece HarborMarkers project once. It includes five resource markers and four general markers. Pick standard or loose after the test.'),
('06    Printer setup','Use the X2D with two 0.4 mm nozzles. Open 3MF files as projects and check the manual mapping. Use the left AMS and right single spool. The Terrain README lists nozzle colors for each lid.')],
'Print all parts at 100% scale. Use the provided orientations. The table footprint is about 580 × 670 mm plus room for cables. Use a flat, rigid surface.')
grid('Print the small tests first','Calibration     /     100% scale',[
('01    Match the magnet bores','The confirmed bore for this build is 6.00 mm (D600) for 6 × 2 discs. If printer settings change, test the gauge in both orientations. Use firm thumb pressure and check the skin for cracks.'),
('02    Test the plugs and PCB seats','Start with the 6.72 plug. Try 6.64 or 6.80 independently if necessary. Use both PCB fit gauges in Tests. Remove burrs, then ease only a binding rib. Reject loose fits.'),
('03    Pair the two edge strips','Print Base edge sample and Lid edge sample. Hold their outer faces flush and align the sockets. Insert a standard clip from the side, long jaw below. The spine should sit just inside the face.'),
('04    Cycle the clip ten times','Release with a plastic pick at the lower relief. Push outward without prying on the ledge. Try Light if tight or Firm if loose. Change the detent variant without scaling. Replace any split or whitened clip.'),
('05    Check a shared road','Print a second edge pair. Bring the outside faces together and align their centres. Drop in the road and lift it out. Both lid edges must stay flat and the paving must clear the clips.'),
('06    Check the two buildings','Print three junction samples. Place their tips at one centre, 120° apart. Test the lodge and tower hall in turn. Each should rest flat inside the complete rim and lift out easily.')],
'Use the same PETG, hole compensation and settings as the final print. Keep supports out of the latch sockets. Inspect the bridges before inserting a clip.')


full('Arrange the seven dock sections','LinkedDock    /    Layout.png',pr/'LinkedDock/Layout.png',
'Start with Center. Rotate B1 by 60° and C1 by 120° counterclockwise from their printed orientation. Turn each second copy another 180°. Match the five straight channels before seating the keys.')
panel('Fit the butterfly keys and cable covers','LinkedDock    /    Batch-Try-first.stl',pr/'LinkedDock/Assembly.png',[
('01    Choose a fit','Start with the middle pair on the test plate. The pair nearest the covers is Easy. The farthest is Close. Both keys must sit below the underside without bowing the joint.'),
('02    Join on the table','Place two keys per seam. Leave half of each key exposed and lower the next module. Use 48 inside and 60 at the water edge. The table retains them.'),
('03    Dress the leads','Lay insulated leads side by side. Only 1.9 mm fits under a cover. Drop it on the ledges. Check the plug and bend before fitting a tile. Stop if insulation gets pinched.')],
'The five paths are mechanical routing channels. Test with power disconnected. Plan cable exits before adding the border. Lift tiles and disconnect leads before separating modules.')
start('Set the magnet polarity','Six pairs     /     6 × 2 mm discs     /     Power off')
section(31,109,778,'01    Mark the same pole on all 12 magnets',
        'Let the discs form one stack. Dot the top face with a permanent marker, let it dry and slide that disc sideways off the stack. Keep the stack upright and repeat on each newly exposed face. Either pole can be the marked one.',180)
def disc(x,y,r,fill):
    c.setFillColor(HexColor(fill))
    c.circle(x,630-y,r,fill=1,stroke=0)
def face(x,marked):
    import math
    y=275
    path=c.beginPath()
    for j in range(6):
        t=math.radians(60*j)
        (path.lineTo if j else path.moveTo)(x+57*math.cos(t),630-y-57*math.sin(t))
    path.close()
    c.setFillColor(HexColor(green if marked else ink))
    c.drawPath(path,fill=1,stroke=0)
    for j in range(6):
        t=math.radians(60*j)
        u,v=x+36*math.cos(t),y+36*math.sin(t)
        disc(u,v,10,'#FFFFFF')
        if marked: disc(u,v,5,ink)
    txt(x-12,y+5,'×6',14,'B','#FFFFFF')
for x,marked in [(31,True),(427,False)]:
    box(x,175,382,178,pale if marked else paper)
    txt(x+16,201,'02    Tile base   /   Inside view' if marked else '03    Dock   /   Underside view',16,'B',green)
    face(x+75,marked)
    txt(x+148,247,'Dots visible' if marked else 'Dots hidden',17,'B')
    for j,line in enumerate(['Look into the open tile.','Insert each disc with its','dot facing you.'] if marked else ['Turn the dock upside down.','Insert each disc with its dot','facing into the pocket.']):
        txt(x+148,272+18*j,line,13)
txt(31,385,'04    Check one pair in working position',16,'B',green)
box(31,399,376,162,paper)
for y,label,clr in [(429,'TILE',green),(492,'DOCK',ink)]:
    box(142,y,120,40,clr)
    box(142,y,120,5,gold)
    disc(202,y+3,5,ink)
    txt(52,y+24,label,13,'B',clr)
    txt(175,y+26,'Magnet',13,'B','#FFFFFF')
    txt(286,y+6,'Marked face',12,'B')
    txt(286,y+38,'Plain face',12)
for y in [409,534]:
    box(142,y,120,17,'#D6DFE1')
    txt(168,y+13,'Retaining plug',10,'B')
for y in [470,482]:
    box(120,y,149,9,'#A1B9B3')
txt(44,480,'Skins',11,'B')
section(429,419,377,'Both dots point up',
        'With the tile above the upright dock, the plain tile face attracts the marked dock face through the two printed skins. The plugs sit on the outside of the pair.',510)
txt(429,525,'Keep one verified dock as your reference for',13,'B',green)
txt(429,544,'every additional tile.',13,'B',green)
end('Before fitting the plugs, test all six rotations as shown on page 7. Keep loose magnets away from children and pets.')
grid('Fit the magnets and both boards','Power off     /     USB disconnected',[
('01    Verify all six positions','Tape over the open pockets to secure the discs. With power off, lift and reseat the tile at each 60° turn. If an edge lifts, check for a reversed disc using page 6. Remove the tape one pocket at a time to fit the plugs.'),
('02    Retain all twelve discs','Push each plug taper first until flush or slightly recessed. Check both parts sit flat. No glue is specified. Stop if a plug moves, a skin cracks or a magnet can escape.'),
('03    Seat the dock board','Press the 24 × 74 board into its recess by the edges with springs up. Point both JST PH mouths into the cable channels. The board must rest flat on the floor. Use the finger reliefs to remove it.'),
('04    Lower the round receiver','With USB away from you, connect the leads first. Lower the 48 mm disc from inside, contact rings down and header left. Route the leads up in the relief before the nearby magnet. Keep the board level.'),
('05    Turn both clamp toes inward','Tap M2 pilots to a maximum depth of 4 mm in the base. Fit each toe down over the board edge with one M2 × 5 screw. Snug lightly. Check for lift.'),
('06    Measure at both contacts','The dock board top is 1.10 + 1.00 = 2.10 above the table. The receiver face is at 4.00 + 0.60 = 4.60. Aim for a 2.50 gap. Stay above the 1.75 minimum. Confirm spring return and flat seating in all six rotations.')],
'Keep loose magnets and small parts away from children and pets. Never use a tile with loose retainers. Switch off before placing, turning or lifting the tile.')


panel('Seat the ESP32-C3 SuperMini','ESP32-integral    /    Outward-bent headers',pr/'ESP32-integral/Assembly.png',[
('01    Print the sample','Use 01-Fit-section and 02-Keeper first. Print PETG at 0.20 mm with four walls and 30% gyroid. The keeper prints flat face down.'),
('02    Check the board','Unplug USB and remove the leads. Lower the board vertically, socket down at the rear opening. The solder tails enter the long grooves. Check that all four pads support bare PCB.'),
('03    Fit the wider end','Place the wide bar over USB. The keeper must rest on all four stops. Snug four M2 × 12 pan heads diagonally by hand. Never use the screws to force it down.')],
'When the fit passes, use 03-Integrated-base. The sample is a cutaway. Check USB access and insulated jumper housings on both sides. The two screw sizes for the receiver and LCD are different.')
start('Fit the 6.2 mm LCD keeper','Display     /     Four seats     •     three M2 × 14 screws')
box(0,77,840,303,paper)
pic(root/'LCD-closeup.png',18,82,804,292,(0,176,1720,823))
for i,(a,b) in enumerate([
    ('01    Seat the display','Support the inverted lid. Centre the screen face down with the white plug away from USB. Lower the keeper with its open end around the plug.'),
    ('02    Align the four pads','The orange pads are integral. Look through the four inner holes to check alignment with the brass fittings. Leave these holes empty. Clear the flex cable.'),
    ('03    Fasten the outer ears','All three ears must sit flat first. Limit pilot tapping to 5 mm. Start three M2 × 14 screws by hand and snug evenly. Stop if the board rocks or the glass is under pressure.')]):
    section(28+i*264,411,245,a,b,575)
end('Use one keeper for Summit, Forest, Fields, Pasture or Clay Hills. The 6.2 mm pocket allows 0.2 mm nominal clearance over the measured 6.0 mm fittings. Desert needs no display or keeper.')


grid('Wire the tile and close the lid','With power off    /    See pages 11 and 17',[
('01    Align the controller','The board should sit level on its supports. Seat the female housings on the outward-facing pins. Insulate exposed metal. Confirm the wires can bend below the lid.'),
('02    Route the display harness','Use page 17 for the GC9A01 wiring. Keep the harness clear of the clips, pins and receiver. Leave slack to lift the lid. Finish the checks on page 11 before closing.'),
('03    Lower the lid','Face the building or rear ridge toward USB. Lower the lid level. Reopen it if it rocks or traps any lead. Desert uses an empty shell.'),
('04    Seat four side clips','Print PETG, broad C face down, 100% infill. Slide the long lower jaw into the base and the short upper jaw into the lid from outside. Check every detent before placing adjacent tiles.'),
('05    Test the edge seats','Each matching pair of notches forms a 42.2 × 7.4 mm road seat. Three 120° sectors make a building seat. Try the printed road and the 16.4 mm foot of either building.'),
('06    Remove for service','Power off, lift the tile by its base and push each clip out at the lower relief with a plastic pick. Do not pry against the road ledge. Replace whitened or split clips.')],
'Keep loose magnets, plugs, keys and markers away from children and pets. Remove the trade markers before lifting the board sections.')
grid('Commission one dock','Electrical test     /     wiring on page 17',[
('01    Check the harness','With all power removed, leave receiver leads off the ESP32. Check continuity from dock pin 1 to S1 and pin 2 to S2. Check isolation between rails. Confirm cable polarity with a meter regardless of wire colour.'),
('02    Measure the receiver','Seat the tile vertically. Use one regulated, current-limited 5 V input at J1. Leave J2 empty. With the header pointing left, measure +5 V on the lower pin relative to the upper. Switch off before each of six orientation changes.'),
('03    Connect the controller','Switch off and lift clear. Connect receiver pin 1 to 5V and pin 2 to GND. Follow page 17 for the LCD. The tested module shares 3V3 between VCC and BL. Secure the shared ground and insulate connections.'),
('04    Test USB off the dock','Open TileSix.ino in Arduino IDE. Select ESP32-C3, enable USB CDC on boot and install Adafruit GC9A01A and GFX. Upload. At 115200 baud send 6 for green and 8 to reset. Unplug USB.'),
('05    Close and test under load','Follow page 10. With power off, lower the tile onto the dock. Switch on and check for stable voltage and display in all six positions, powering off between moves. Stop for lifted edges, resets or intermittent contact.'),
('06    Check the finished height','The shell alone is 20 high. The playing surface is 23 above its bottom and 27 above the table on the 4 mm seat. The locating rim reaches 6.4. The summit should reach about 60.6 on the dock.')],
'The dock carries power only. J2 is live when powered. There is no fuse, polarity protection or power interlock. Never combine USB and dock power. A full-board supply has not been validated.')

panel('Fit the twelve water sections','Coast    /    Placement.png',pr/'Coast/Placement.png',[
('01    Identify the sides','With the straight water edge at the top, East has the boat on the left and West on the right. Mark the two Reverse pieces underneath. Their cable arches differ.'),
('02    Begin at the top','Place Harbor at the top point. East-Reverse goes to its left and West-Reverse to its right. Follow the map clockwise. Alternate Harbor and Islets corners.'),
('03    Fit the keys','Use two keys under each corner and eight per long side. Align all halves first. Lower the section vertically, with the road notches toward land. Guide the lead under its arch.')],
'The 12 sections use 60 keys at 30 land edges. The table supports the joints. Print one Harbor and West-Reverse first to check the corner and side together.')
panel('Check both bridges at each port','Nine ships    /    Eighteen building positions',board/'Harbor-detail.png',[
('01    Trace the bridges','Each ship serves the circular seats at both ends of the adjacent coastal road. Follow the two raised bridges to identify them. Keep the road groove clear.'),
('02    Check the fit','Test a settlement or city at both ends. The player piece should sit flat and lift out freely. Check the road before loading the remaining terrain.'),
('03    Map the colors','The right spool is Ocean blue. Use Lagoon, Sand and Foam on the left AMS. Keep the supplied lengthwise orientation for long pieces.')],
'Both bridges print with the coastline. Only the trade markers lift off. The arches below carry cables independently of the decorative bridges above.')
panel('Install the nine trade markers','HarborMarkers    /    Face down for printing',pr/'HarborMarkers/Attachment.png',[
('01    Test one marker','Try Trial-Standard on an existing ship or Ship-sample.stl. Print the ship upright and marker face down. Clear strings. Try Trial-Loose only if it binds.'),
('02    Print one set','Choose Nine-trades or Nine-trades-Loose. Each has 2:1 markers for wood, brick, grain, ore and wool plus four 3:1 Any markers. Use the same colors as the water.'),
('03    Lower onto the sails','Face the label toward land. Fit the two short ribs between the sails and hull, with one on each side of the mast. Keep the longer guides outside the sails.')],
'The same lift-off fit works on both mirrored side shapes and the Harbor corners. Islets has no ship. Lift markers by their sides before transporting the board.')
panel('Check the complete assembly','One possible layout    /    Top view',board/'Overhead.png',[
('01    Check the layout','Count 19 shells, 18 displays and one empty Desert shell. The sample keeps Desert at the center. Keep its station unpowered.'),
('02    Walk the perimeter','Check nine markers, both bridges at each ship and all cable exits. No cover, plug or key should make a module rock. Never lift a joined board as one unit.'),
('03    Inspect the model','Open BoardView/Board.html locally to orbit and zoom. The displayed numbers and green highlights are an illustration. The included firmware is a single-display test.')],
'Before commissioning a larger system, verify the power distribution, cable ratings and protection separately. No full-board electrical harness is specified here.')
grid('Hardware for the full layout','Inventory    /    See Parts list.csv for links',[
('01    Boards','For each powered seat, use one 24 × 74 mm dock PCB and one 48 mm tile receiver. Order a single pair first. Review PCB/ORDER.txt. The two jobs use different thicknesses.'),
('02    Power contacts','Each dock board takes two Harwin S1761-42R contacts and two JST PH side-entry headers. Each tile receiver takes one Samtec right-angle header. See the placement sheets.'),
('03    Controller and LCD','For 18 powered tiles use 18 ESP32-C3 SuperMinis with outward-bent headers, 18 round GC9A01 displays and their harnesses. Provide two insulated receiver leads per powered tile.'),
('04    Fasteners','For 18 powered tiles use 36 M2 × 5 mm receiver screws, 72 M2 × 12 mm pan heads for controller keepers and 54 M2 × 14 mm screws for the LCD keepers.'),
('05    Retention','Six 6 × 2 mm magnets and plugs per shell and six per dock seat give 228 of each for 19 matched pairs, including Desert. All magnets require secure retainers.'),
('06    Bench setup','Have a multimeter, current-limited 5 V supply, matching lead, M2 driver, depth stop, plastic pick and soft supports ready. Use the single-station test on page 11.')],
'The following three reference sheets cover single-station wiring and the two PCB assemblies. The printed cable paths alone do not establish electrical capacity.')
c.save()
doc=pdf.open(stream=buf.getvalue(),filetype='pdf')
for src,title in [(root/'V8 wiring.pdf','One-station wiring'),(pcb/'Dock/Dock-Placement.pdf','Dock PCB placement'),(pcb/'Tile/Tile-Placement.pdf','Tile PCB placement')]:
    with pdf.open(src) as original:
        doc.insert_pdf(original)
    toc.append([1,title,len(doc)])
assert len(doc)==len(toc)==19
doc.set_toc(toc)
doc.set_metadata(dict(title='Tidewater | Assembly guide',subject='Linked docks, 19 terrain tiles, twin-bridge coast and trade markers'))
doc.save(root/'Assembly.pdf',garbage=4,deflate=True)
