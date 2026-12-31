"""Build the V8.1 manual from the repository illustrations and V8 board drawings."""
from pathlib import Path
import csv, io
import pymupdf as pdf
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.lib.colors import HexColor

root=Path(__file__).resolve().parents[1]
v8=root.parent/'OreTileV8/Release'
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
    txt(31,28,'ALPINE MINE     /     V8.1                                     '+tag.upper(),11,'B',gold)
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
def detail(title,tag,im,items,note):
    start(title,tag)
    box(0,77,407,502,paper)
    pic(root.parent/('OreTileV6_1/'+im+'-closeup.png'),10,87,385,480,(23,215,888,1090))
    for i,(heading,body) in enumerate(items):
        y=115+161*i
        section(429,y,378,heading,body,y+139)
    end(note)

start('Summit   /   Assembly guide','Single powered tile     •     prototype')
box(0,77,840,502,paper)
pic(root/'Assembled.png',0,90,548,472)
for i,(a,b) in enumerate([
('02 – 05    Prepare','Exploded view, parts list, fit tests and print settings.'),
('06 – 09    Assemble','Fit the Harwin dock, receiver, controller and display. Close the shell with four replaceable clips.'),
('10 – 11    Test and play','Check power, then fit roads, buildings and the optional shore.'),
('12 – 14    Electrical drawings','Wiring and two V8 Rev A placement sheets. Both boards carry over unchanged.')]):
    y=127+i*117
    section(562,y,249,a,b,y+106)
end('Use the 20 mm V8.1 shell and Summit 8.1 lid together. All dimensions are nominal millimetres. Print and test one station before making a batch.')

toc.append([1,'Exploded assembly',2])
c.setPageSize((840,866))
c.drawImage(str(root/'Exploded.png'),0,0,840,866)
c.showPage()
c.setPageSize((840,630))
start('Parts for one station','Inventory     /     See Parts list.csv for supplier links')
rows=list(csv.reader((root/'Parts list.csv').read_text('utf-8-sig').splitlines()))
for i,row in enumerate(rows):
    y=92+i*28
    box(29,y,782,28,green if not i else (paper if i%2 else pale))
    for j,(x,w,s) in enumerate(zip([36,91,222,501],[50,126,273,304],row)):
        f='B' if j<2 or not i else 'R'
        size=min(11.6,w/fm.stringWidth(s,f,1))
        assert size>9,(s,size)
        txt(x,y+18,s,size,f,'#FFFFFF' if not i else ink)
        if j==1 and row[4].startswith('https'):
            c.linkURL(row[4],(x,630-y-25,x+w,630-y-4),relative=0)
txt(32,542,'Bench tools',14,'B',green)
txt(132,542,'Multimeter, depth gauge, M2 tap with stop, driver, plastic pick and soft supports for the lid.',12)
end('Order two separate top-side assemblies. Read Boards/ORDER.txt first. Use a 1.00 mm dock board and a 1.60 mm receiver. Keep the receiver contact face free of solder and coating.')

grid('Print the small tests first','Calibration     /     100% scale',[
('01    Match the magnet bores','The confirmed bore for this build is 6.00 mm (D600) for 6 × 2 discs. If printer settings change, test the gauge in both orientations. Use firm thumb pressure and check the skin for cracks.'),
('02    Test the plugs and PCB seats','Start with the 6.72 plug. Try 6.64 or 6.80 independently if necessary. Use both PCB fit gauges from the V8 STL folder. Remove burrs, then ease only a binding rib. Reject loose fits.'),
('03    Pair the two edge strips','Print Base edge sample and Lid edge sample. Hold their outer faces flush and align the sockets. Insert a standard clip from the side, long jaw below. The spine should sit just inside the face.'),
('04    Cycle the clip ten times','Release with a plastic pick at the lower relief. Push outward without prying on the ledge. Try Light if tight or Firm if loose. Change the detent variant without scaling. Replace any split or whitened clip.'),
('05    Check a shared road','Print a second edge pair. Bring the outside faces together and align their centres. Drop in the road and lift it out. Both lid edges must stay flat and the paving must clear the clips.'),
('06    Check the two buildings','Print three junction samples. Place their tips at one centre, 120° apart. Test the lodge and tower hall in turn. Each should rest flat inside the complete rim and lift out easily.')],
'Use the same PETG, hole compensation and settings as the final print. Keep supports out of the latch sockets. Inspect the bridges before inserting a clip.')

grid('Choose the matching print files','Print plan     /     0.4 mm nozzle     •     0.16–0.20 mm layers',[
('01    One 20 mm base','Use Base 20mm - D600.stl in OreTileV8_1/STL for the confirmed 6.00 mm bore. Print floor down in PETG with four walls and 20% infill. Clear first-layer flare, strings, the USB bridge and all four clip slots.'),
('02    One V8 powered dock','Use the reference 4 mm seat for D600. Check that all six magnets sit behind intact skins. Print rim up. Inspect the six well bridges. Use 0.10 mm or adaptive layers at the 1.1 mm floor and fine plug lips.'),
('03    Clamps, plugs and mounts','Print two receiver clamps flat side down and twelve matching plugs. Reuse the V6.1 cradle. Print one 6.2 mm LCD keeper in PETG, flat as supplied, at 100% scale with 0.20 mm layers, four walls and no supports.'),
('04    One Summit 8.1 lid','Print peaks up. For X2D use Slate on the right spool. Load Meadow, Ochre and Snow on the left AMS. Verify both 0.4 mm nozzles and check the 7.4 mm bridges. For one colour, use the single-material STL.'),
('05    Alternative colour workflow','Load all four Color STLs together as one multipart object. Preserve their coordinates. Assign Meadow green, Slate grey, Ochre gold and Snow ivory. Slice once and check that the bodies stay aligned.'),
('06    Four matched side clips','Print the broad C-shaped face flat on the bed in PETG at 100% infill. Check for an 8 mm sliced height. Print a few spares. Dry-fit all four with the empty shell before installing the electronics.')],
'Reinforced trees: print the Fir strength sample with four walls. To repair a broken tree, level the stump, dry-fit a Fir repair piece and bond it to the flat spot with a compatible adhesive.')

grid('Fit the magnets and both boards','Power off     /     USB disconnected',[
('01    Match six pairs','Mark the two attracting faces of each pair. Insert marked faces toward the 0.6 mm skins from inside the tile and underneath the dock. Keep all six dock poles oriented alike. Check attraction in every rotation before plugging.'),
('02    Retain all twelve discs','Push each plug taper first until flush or slightly recessed. Check both parts sit flat. No glue is specified. Stop if a plug moves, a skin cracks or a magnet can escape.'),
('03    Seat the dock board','Press the 24 × 74 board into its recess by the edges with springs up. Point both JST PH mouths into the cable channels. The board must rest flat on the floor. Use the finger reliefs to remove it.'),
('04    Lower the round receiver','With USB away from you, connect the leads first. Lower the 48 mm disc from inside, contact rings down and header left. Route the leads up in the relief before the nearby magnet. Keep the board level.'),
('05    Turn both clamp toes inward','Tap M2 pilots to a maximum depth of 4 mm in the base. Fit each toe down over the board edge with one M2 × 5 screw. Snug lightly. The rear clamp has moved 5° to clear the cradle. Check for lift.'),
('06    Measure at both contacts','The dock board top is 1.10 + 1.00 = 2.10 above the table. The receiver face is at 4.00 + 0.60 = 4.60. Aim for a 2.50 gap. Stay above the 1.75 minimum. Confirm spring return and flat seating in all six rotations.')],
'Keep loose magnets and small parts away from children and pets. Never use a tile with loose retainers. Switch off before placing, turning or lifting the tile.')

detail('Seat the ESP32-C3 SuperMini','Controller     /     V6.1 cradle     •     two M2 × 6','ESP32',[
('01    Start at the USB end','Bench-fit the controller with both pin rows up. Tilt the USB end under the two short corner lips. Keep the headers aligned over the long slots.'),
('02    Engage the tongue','Ease the single flexible tongue outward and lower the antenna end onto all four pads. Release the tongue. Confirm it catches the board edge and no underside component bears on a pad.'),
('03    Fit the lower posts','Mount the cradle on the 5.4 mm posts with USB at the rear. Start both screws by hand. Check cable access off the dock. The 19 mm opening begins 5.9 mm above the outside bottom.')],
'Stop if the controller bends. Check receiver polarity before connecting the 5V and GND leads. See pages 10 and 12. Leave USB unplugged during dock tests.')

start('Fit the 6.2 mm LCD keeper','Display     /     Four seats     •     three M2 × 14 screws')
box(0,77,840,303,paper)
pic(root/'LCD-closeup.png',18,82,804,292,(0,176,1720,823))
for i,(a,b) in enumerate([
    ('01    Seat the display','Support the inverted lid. Centre the screen face down with the white plug away from USB. Lower the keeper with its open end around the plug.'),
    ('02    Align the four pads','The orange pads are integral. Look through the four inner holes to check alignment with the brass fittings. Leave these holes empty. Clear the flex cable.'),
    ('03    Fasten the outer ears','All three ears must sit flat first. Limit pilot tapping to 5 mm. Start three M2 × 14 screws by hand and snug evenly. Stop if the board rocks or the glass is under pressure.')]):
    section(28+i*264,411,245,a,b,575)
end('Use one keeper for Summit, Forest, Fields, Pasture or Clay Hills. The 6.2 mm pocket allows 0.2 mm nominal clearance over the measured 6.0 mm fittings. Desert needs no display or keeper.')

def inset(title,tag,figures,items,note):
    start(title,tag)
    for rect,x,y,w,h in figures:
        pic(root/'Exploded.png',x,y,w,h,rect)
    for i,(a,b) in enumerate(items):
        y=114+i*160
        section(422,y,379,a,b,y+139)
    if tag.startswith('Playing'):
        pic(root/'Assembled.png',30,320,355,245)
    end(note)
inset('Route the leads and close the shell','Final fit     /     complete the electrical checks on page 10 before closing',[
((1120,1426,1922,1854),24,95,366,196),((1178,812,1788,1257),24,305,366,250)],[
('01    Use both header pockets','Each recess is 7.4 wide × 25 long × 12 deep. The model allows a 5.6 × 22 bundle per row reaching 31 above the outside base bottom. Check actual connectors and wire bends.'),
('02    Lower the lid level','Leave a little slack and route wires sideways below the lid or into the two pockets. Keep all sockets clear. Align the rear ridge with USB. If the lid rocks, reopen and reroute the wires.'),
('03    Slide in the four clips','Work from outside before placing adjacent tiles. Insert the long lower jaw into the base and the short upper jaw into the lid. Verify all four detents engage below the road seats. Lift by the base.')],
'For service, switch off and lift the tile clear of the layout. Push each clip outward with a plastic pick in the lower relief. Never pry against the road ledge. Replace damaged clips individually.')

grid('Commission one dock','Electrical test     /     wiring on page 12',[
('01    Check the harness','With all power removed, leave receiver leads off the ESP32. Check continuity from dock pin 1 to S1 and pin 2 to S2. Check isolation between rails. Confirm cable polarity with a meter regardless of wire colour.'),
('02    Measure the receiver','Seat the tile vertically. Use one regulated, current-limited 5 V input at J1. Leave J2 empty. With the header pointing left, measure +5 V on the lower pin relative to the upper. Switch off before each of six orientation changes.'),
('03    Connect the controller','Switch off and lift clear. Connect receiver pin 1 to 5V and pin 2 to GND. Follow page 12 for the LCD. The tested module shares 3V3 between VCC and BL. Secure the shared ground and insulate connections.'),
('04    Test USB off the dock','Open TileSix.ino in Arduino IDE. Select ESP32-C3, enable USB CDC on boot and install Adafruit GC9A01A and GFX. Upload. At 115200 baud send 6 for green and 8 to reset. Unplug USB.'),
('05    Close and test under load','Follow page 9. With power off, lower the tile onto the dock. Switch on and check for stable voltage and display in all six positions, powering off between moves. Stop for lifted edges, resets or intermittent contact.'),
('06    Check the finished height','The shell alone is 20 high. The playing surface is 23 above its bottom and 27 above the table on the 4 mm seat. The locating rim reaches 6.4. The summit should reach about 60.6 on the dock.')],
'The dock carries power only. J2 is live when powered. There is no fuse, polarity protection or power interlock. Never combine USB and dock power. A full-board supply has not been validated.')

inset('Complete the roads and junctions','Playing surface     /     six edges and six corners per lid',[
((1120,206,1920,637),23,110,371,200)],[
('01    Bridge two edges','Print pieces flat in player colours. Centre the 40.8 × 6.4 × 4.4 road in the 42.2 × 7.4 shared recess, 1.2 deep. Match the 27 mm playing height on both sides.'),
('02    Meet at a corner','Three 120° sectors make an 18 mm circular seat. Use one 16.4 mm foot at a time. Swap the settlement lodge for the city tower hall in the same spot. A single sector cannot support a building.'),
('03    Fill exposed edges','Stand outside looking inward. Count land tiles at the left endpoint, then the right. Choose Shore 1-1, 1-2, 2-1 or 2-2 accordingly. One isolated hex needs six 1-1 strips.')],
'Shore strips stand freely on the table. Print arch down and notches up. Butt the mitres together, slide each notched edge against the docked tile and keep leads clear under the arches.')
c.save()
doc=pdf.open(stream=buf.getvalue(),filetype='pdf')
with pdf.open(v8/'V8 build guide.pdf') as original:
    doc.insert_pdf(original,from_page=4,to_page=6)
for n in range(11,14):
    title=doc[n].get_text().splitlines()[0]
    toc.append([1,title,n+1])
assert len(doc)==len(toc)==14
doc.set_toc(toc)
doc.set_metadata(dict(title='Alpine Mine V8.1 | Assembly guide',subject='20 mm shell, Summit 8.1 and V8 Harwin dock'))
doc.save(root/'Ore-Tile-V8.1-Guide.pdf',garbage=4,deflate=True)
