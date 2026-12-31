# Alpine Mine · Electronic ore tile

A 3D-printable terrain tile with an ESP32-C3 SuperMini, round LCD and a two-contact powered dock.

**[Current build folder](current/)** · [3D print files](current/3DPrint/) · [PCB orders](current/PCB/) · [Instructions](current/Instructions/) · [Firmware](current/Firmware/)

**[Open the V8.1 illustrated assembly guide](OreTileV8_1/Ore-Tile-V8.1-Guide.pdf)** · [Parts list](OreTileV8_1/Parts%20list.csv) · [Exploded view](OreTileV8_1/Exploded.png)

![V8.1 with shared playing spaces and optional shore](OreTileV8_1/Assembled.png)

## Ridge Country terrain

[Preview and printing instructions](current/3DPrint/Terrain/) · [Download all six lids](Downloads/Ridge-Country.zip) · [Generators](Terrain/Source)

## Build one V8.1 prototype

The latest Summit lid includes reinforced trees. Try the [tree test strip](current/3DPrint/Tests/Fir%20strength%20sample.stl) or use [individual repair trees](current/3DPrint/Lid/Repairs/) to salvage an older print.

**Confirmed magnet bore for this build — 6.00 mm (D600).** Pair the [20 mm D600 base](OreTileV8_1/STL/Base%2020mm%20-%20D600.stl) with the [reference dock](OreTileV8_1/Reference/Dock%20-%204mm%20seat.stl) for 6 × 2 mm discs. Check the retaining plugs separately.

1. [Print the fit tests](Downloads/V8.1-fit-tests.zip) and follow the [fit instructions](OreTileV8_1/Print%20and%20fit.txt). Verify the clips, magnet retention, road and building seats before printing a batch.
2. [Download the build kit](Downloads/V8.1-build.zip) or choose one [20 mm base and matching lid](OreTileV8_1/STL). Use the [X2D project](OreTileV8_1/Summit%208.1%20-%20four%20color%20X2D.3mf) or [four aligned meshes](OreTileV8_1/Color) for multicolor. [Playing pieces and shore strips](Downloads/V8.1-playing-pieces.zip) are available separately.
3. Reuse the [V8 dock and gauges](OreTileV8/Release/STL). Skip the older 25 and 30 mm bases and V7 lid. Use the [6.2 mm LCD keeper](current/3DPrint/Hardware/LCD%20-%206.2%20mm%20pocket.stl) on all five LCD lids with the [V6.1 controller cradle and V8 hardware](OreTileV8_1/Reference). See the [alignment diagram](current/Instructions/LCD-closeup.png) on page 8 of the guide. Desert skips the LCD hardware.
4. Read the [board order notes](OreTileV8/Release/Boards/ORDER.txt) before submitting the [two PCB jobs](OreTileV8/Release/Boards). The dock is 1.00 mm thick and the round receiver is 1.60 mm. Follow the [wiring sheet](OreTileV8_1/Reference/V8%20wiring.pdf) with USB disconnected. Test one station first. Physical retention and multi-tile power distribution remain unverified.

[Mechanical source](OreTileV8_1/Source) · [Board source and checks](OreTileV8/Release/Source). To rebuild the guide, run python OreTileV8_1/Source/guide.py with ReportLab, Pillow, PyMuPDF and Windows Segoe UI fonts in a full checkout.

## Display test

Open [TileSix.ino](TileSix/TileSix.ino) in Arduino IDE with the ESP32-C3 board selected, USB CDC on boot enabled, and the Adafruit GC9A01A and GFX libraries installed. With the tile off the dock, send 6 in Serial Monitor at 115200 baud to highlight the screen or 8 to reset it. GPIO20 also accepts digits at 9600 baud.

The dock supplies power only. Disconnect USB before docking. With the controller disconnected, verify +5 V at the center contact relative to the outer ring. Switch off before moving the tile.

## Earlier builds and repairs

[V8 original assembly](OreTileV8/Release/V8%20build%20guide.pdf) · [V7.1 reinforced catches](OreTileV7_1/Readme.txt)

1. **Test first.** Print the [25 mm clip](OreTileV7_1/V7.1%20Clip%20sample%2025%20mm.stl) or [30 mm clip](OreTileV7_1/V7.1%20Clip%20sample%2030%20mm.stl) with the [rim sample](OreTileV7_1/Rim%20sample.stl). Use PETG for the clip. Check ten release cycles before a full print.
2. **Choose a base.** Use the [25 mm compact base](OreTileV7_1/V7.1%20Base%2025%20mm.stl) for low-profile connections or the [30 mm standard base](OreTileV7_1/V7.1%20Base%2030%20mm.stl) for extra wiring room. For a broken V7 shell with intact ledges, try the side-printed repair tabs instead.
3. **Print one lid.** Use the [four-color A1 project](OreTileV7/Summit-A1.3mf) with your own machine settings, or use the [single-material STL](OreTileV7/Summit%20-%20single%20material.stl). For other multicolor slicers, import Meadow, Slate, Ochre and Snow from OreTileV7 as one multipart object.
4. **Assemble.** Follow the [illustrated V7.1 guide](OreTileV7/Ore-Tile-V7-Guide.pdf). Pages 3-5 cover base selection, reinforced clip testing and broken-tab repair. See the [LCD and ESP32 mounts](OreTileV6_1), [dock, probe plate, gauge and Gerbers](OreTileV6), and [wiring diagram](OreTileV6/Wiring.png).

![Clip section and repair foot](OreTileV7_1/Tab%20comparison.png)

## Regenerate the older meshes

The print files are ready to use. To regenerate them, run these commands from the repository root in a Python environment.

```sh
python -m pip install -r requirements.txt
python OreTileV7/build.py
python OreTileV7_1/build.py
```

The scripts overwrite their generated STLs. The V7 bases are retained for the repair fit checks. The 3MF project is supplied separately from mesh generation. Optional illustration scripts also use Pillow, SciPy, Numba and Windows fonts.
