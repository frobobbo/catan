# Current build · Alpine Mine V8.1

Start with the [illustrated assembly guide](Instructions/Ore-Tile-V8.1-Guide.pdf), [parts list](Instructions/Parts%20list.csv) and [exploded view](Instructions/Exploded.png). This folder contains the working specification for one prototype. Fit and electrical testing still matter before a batch.

![Assembled tile](Instructions/Assembled.png)

## Additional terrain lids

[Five alternate terrain lids](3DPrint/Terrain/) share this base. Forest, Fields, Pasture and Clay Hills use the existing round display. Desert uses an empty shell. The [terrain print guide](3DPrint/Terrain/README.md) includes filament order and sliced estimates.

## Print one tile and dock

1. Read [Print and fit](Instructions/Print%20and%20fit.txt). Start with the [test pieces](3DPrint/Tests). The confirmed magnet bore is **6.00 mm (D600)** for 6 × 2 mm discs. The two optional plug sizes change retainer fit only.
2. From [Tile and dock](3DPrint/Hardware), print one 20 mm base, one 4 mm seat dock, one controller cradle, one LCD keeper, two receiver clamps, twelve plugs and four standard side clips. Use Light or Firm in Tests only if needed. Keep the V6.1 ESP32 cradle. Use the [6.2 mm four-seat keeper](3DPrint/Hardware/LCD%20-%206.2%20mm%20pocket.stl) for every LCD lid. Page 8 shows how the four pads line up with the brass fittings. Only the three outer ears take screws. Skip this hardware for Desert.
3. Choose one [Summit lid](3DPrint/Lid). Use the X2D project with Slate on the right spool and Meadow, Ochre and Snow on the left AMS, the single-material STL, or the four Color meshes imported together as one multipart object.
4. Print [roads, settlements, cities and optional shore strips](3DPrint/Playing%20pieces) as needed. See page 11 of the guide for shared seats and shore orientation.

### Reinforced trees

The updated lid has broad, tapered green trees. Try the [three-tree sample](3DPrint/Tests/Fir%20strength%20sample.stl) before printing the lid. Use all four updated meshes together for multicolor. To keep an earlier print, use the [standalone repair trees](3DPrint/Lid/Repairs/) and follow the repair steps in [Print and fit](Instructions/Print%20and%20fit.txt).

## Order and wire the boards

Read [ORDER.txt](PCB/ORDER.txt). Submit the [dock](PCB/Dock) and [tile receiver](PCB/Tile) as separate jobs. Each includes its own Gerber ZIP, BOM, CPL, assembly list and placement drawing. Use **1.00 mm** for the dock and **1.60 mm** for the round receiver.

Follow the [wiring diagram](Instructions/V8%20wiring.pdf) and the [controller](Instructions/ESP32-closeup.png) and [LCD](Instructions/LCD-closeup.png) close-ups. The tested controller is an ESP32-C3 SuperMini HW-466AB. Check the 18 × 22.5 mm footprint, USB position and header orientation on replacement boards.

## Run the display test

Open [TileSix.ino](Firmware/TileSix/TileSix.ino) in Arduino IDE. Install Adafruit GFX and GC9A01A, select ESP32C3 Dev Module and enable USB CDC On Boot. Off the dock, send 6 at 115200 baud to turn the background green or 8 to reset. GPIO20 also accepts digits at 9600 baud.

Disconnect USB before docking. Test one station with a current-limited 5 V supply. The dock delivers power only. Wireless dice control and a board-wide power harness are outside this build.

## Maintain this folder

The [tile source](../OreTileV8_1/Source) and [PCB source](../OreTileV8/Release/Source) live beside this folder. Update the source releases first, then run the [sync tool](../tools/sync_current.py). See [repository instructions](../AGENTS.md) for future revisions.
