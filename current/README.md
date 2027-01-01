# Tidewater assembly

[Illustrated assembly guide](Instructions/Assembly.pdf) · [Parts per powered station](Instructions/Parts%20list.csv) · [Full board overhead](BoardView/Overhead.png) · [Placement map](3DPrint/Coast/Placement.png)

![A simulated roll of six on the assembled board](BoardView/Table-preview.png)

The 19-position board measures about 580 × 670 mm. The picture shows a sample layout with a simulated roll. The 6.00 mm magnet bore and 6.2 mm display keeper have been fit-tested. Check the integrated controller base, linked docks, twin bridges and marker fits on your printer before batching.

## Start with the samples

1. Print [the dock test plate](3DPrint/LinkedDock/Batch-Try-first.stl) and fit your actual cable. Start with the middle pair of keys. Try Easy if tight or Close if loose.
2. Print [the controller fit section](3DPrint/ESP32-integral/01-Fit-section.stl) and [the keeper](3DPrint/ESP32-integral/02-Keeper.stl). Check USB access and outward-bent header clearance. Use the [edge and magnet gauges](3DPrint/Tests/) for the final material.
3. Try [one ship](3DPrint/HarborMarkers/Ship-sample.stl) and [one trade marker](3DPrint/HarborMarkers/Trial-Standard.3mf). The underside ribs straddle the mast. Lift off the marker before transport.

## Print list

Choose the X2D 3MF or its STL alternative. Use 100% scale with two 0.4 mm nozzles. Keep manual mapping with the AMS on the left and a single spool on the right. The coast and markers use Ocean blue on the right.

| Component | Full set | Guide |
| --- | --- | --- |
| [Summit](3DPrint/Lid/) and [other lids](3DPrint/Terrain/README.md) | 3 Summit, 3 Clay Hills, 4 each Forest, Fields and Pasture, 1 Desert | 2–3 |
| [Linked docks](3DPrint/LinkedDock/Readme.txt) | 2 each A, B, C and 1 center. Choose three batches of 36 keys and one batch of 38 covers | 4–5 |
| [Hardware](3DPrint/Hardware/) | 76 side clips, 36 receiver clamps, 18 LCD keepers, 228 plugs and 228 magnets with Desert retained | 6–10 |
| [Integrated base](3DPrint/ESP32-integral/README.md) | 19 bases, 18 controller keepers. Leave Desert empty and its position unpowered | 8 |
| [Water border](3DPrint/Coast/Readme.txt) | 3 Harbor, 3 Islets, 2 East, 2 West, 1 East-Reverse and 1 West-Reverse | 12–13 |
| [Trade markers](3DPrint/HarborMarkers/Readme.txt) | One nine-piece plate in your tested fit. Five 2:1 resource trades and four 3:1 general trades | 14 |
| [Roads, settlements and cities](3DPrint/Playing%20pieces/) | Print in player colors as needed | 10, 13 |

The two Reverse sides flank the upper Harbor. Use the [dock layout](3DPrint/LinkedDock/Layout.png) and [water map](3DPrint/Coast/Placement.png) together. See [print and fit notes](Instructions/Print%20and%20fit.txt) for clip and tree repairs.

## Test one electronic station

Read [PCB order notes](PCB/ORDER.txt) before submitting separate [dock](PCB/Dock/) and [receiver](PCB/Tile/) jobs. Each includes Gerbers, BOM, placement coordinates and drawings. Follow the [wiring sheet](Instructions/V8%20wiring.pdf) with power disconnected. Disconnect USB before docking. Do not connect the entire board to one supply using the routing diagram.

Open [TileSix.ino](Firmware/TileSix/TileSix.ino) with Arduino IDE, Adafruit GFX and Adafruit GC9A01A. Select ESP32C3 Dev Module and enable USB CDC On Boot. Bench test off the dock at 115200 baud. Send 6 to highlight and 8 to reset. GPIO20 also accepts digits at 9600 baud. This sketch displays six only. Docks deliver power only. Full-board power distribution and automatic dice signaling require separate development and validation.

## Inspect or rebuild

Download [the offline viewer](BoardView/Board.html) and open it locally to orbit, zoom or pan. [GLB model](BoardView/Tidewater.glb) · [Source and checks](Build.md).
