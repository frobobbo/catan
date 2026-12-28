# Alpine Mine · Electronic ore tile

A 3D-printable terrain tile with an ESP32-C3 SuperMini, round LCD and a two-contact powered dock.

**Start with the [V7.1 reinforced catches](OreTileV7_1/Readme.txt).** The original V7 tabs broke in use. The revised parts passed digital clearance checks. Their strength and service life still need physical testing.

![Four-color Summit lid on a compact base](OreTileV7/Summit.png)

## Build or repair one tile

1. **Test first.** Print the [25 mm clip](OreTileV7_1/V7.1%20Clip%20sample%2025%20mm.stl) or [30 mm clip](OreTileV7_1/V7.1%20Clip%20sample%2030%20mm.stl) with the [rim sample](OreTileV7_1/Rim%20sample.stl). Use PETG for the clip. Check ten release cycles before a full print.
2. **Choose a base.** Use the [25 mm compact base](OreTileV7_1/V7.1%20Base%2025%20mm.stl) for low-profile connections or the [30 mm standard base](OreTileV7_1/V7.1%20Base%2030%20mm.stl) for extra wiring room. For a broken V7 shell with intact ledges, try the side-printed repair tabs instead.
3. **Print one lid.** Use the [four-color A1 project](OreTileV7/Summit-A1.3mf) with your own machine settings, or use the [single-material STL](OreTileV7/Summit%20-%20single%20material.stl). For other multicolor slicers, import Meadow, Slate, Ochre and Snow from OreTileV7 as one multipart object.
4. **Assemble.** Follow the [illustrated V7.1 guide](OreTileV7/Ore-Tile-V7-Guide.pdf). Pages 3-5 cover base selection, reinforced clip testing and broken-tab repair. See the [LCD and ESP32 mounts](OreTileV6_1), [dock, probe plate, gauge and Gerbers](OreTileV6), and [wiring diagram](OreTileV6/Wiring.png).

![Clip section and repair foot](OreTileV7_1/Tab%20comparison.png)

## Display test

Open [TileSix.ino](TileSix/TileSix.ino) in Arduino IDE with the ESP32-C3 board selected, USB CDC on boot enabled, and the Adafruit GC9A01A and GFX libraries installed. With the tile off the dock, send 6 in Serial Monitor at 115200 baud to highlight the screen or 8 to reset it. GPIO20 also accepts digits at 9600 baud.

The dock supplies power only. Disconnect USB before docking. With the controller disconnected, verify +5 V at the center contact relative to the outer ring. Switch off before moving the tile.

## Regenerate and check the meshes

The print files are ready to use. To regenerate them, run these commands from the repository root in a Python environment.

```sh
python -m pip install -r requirements.txt
python OreTileV7/build.py
python OreTileV7_1/build.py
```

The scripts overwrite their generated STLs. The V7 bases are retained for the repair fit checks. Use V7.1 for new prints. The 3MF project is supplied separately from mesh generation. Optional illustration scripts also use Pillow, SciPy, Numba and Windows fonts.
