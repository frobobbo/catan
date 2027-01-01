# Integrated ESP32-C3 support | fit prototype

For the 20 mm V8.1 powered tile, 6.00 mm magnet pockets and HW-466AB SuperMini with outward-bent headers. Use the receiver clamps, magnet plugs, linked docks, four removable side clips, terrain lid and 6.2 mm LCD bracket. The orange keeper secures only the ESP32. The side clips still secure the terrain lid.

## Print first

Print 01-Fit-section and 02-Keeper at 100% in mm. Use the supplied orientation with the keeper's flat outer face on the bed. Use a 0.4 mm nozzle, 0.20 mm layers, 4 walls, 5 top and bottom layers and 30% gyroid in PETG. Use the same material and settings for the finished base. No supports intended. Inspect the 10.8 mm bridge above the dock clearance slot for droop. The two colors in Assembly.png distinguish separate parts. Each prints in one color.

## Fit test

1. Work off the dock with USB disconnected. Clear stringing from the holes and channels. Start four M2 x 12 mm pan-head machine screws through the empty keeper into the four 1.66 mm plastic pilots by hand to form threads. Use heads up to 4 mm wide and 1.7 mm high. Length is measured under the head. Stop if plastic whitens or the screw binds. Remove the keeper.
2. With leads disconnected, lower the board vertically, socket down and facing the wall cutout. The solder tails drop into the long channels. Check that the four ledges support bare PCB and the socket, components and pin ends do not bottom out. The board should sit level without pressure.
3. Place the wider crossbar over the USB opening. The keeper must sit flat on all four stops by itself. Never pull it down with screws. Check both ends clear the black header strips. Engage the existing threads and snug diagonally with a hand driver. The 7 mm crossbars leave about 5 mm of thread engagement. No inserts or nuts.
4. Check the board stays captured when gently inverted over a soft surface. Small running clearance is intentional. Verify an unpowered USB cable seats fully without flexing the board. Fit insulated jumpers on both sides and check the first and last pins. Insulate any bare crimp terminals separately. Check the cable path below the lid.
5. If the fit passes, print 03-Integrated-base. The sample is a cutaway, never an insert. Install the receiver and magnets before the ESP. Reuse the keeper and screws. Verify the lid closes without wire pressure and the base seats fully on the unpowered dock before powering up.

If the fit fails, report where it rocks or binds and include a straight-on USB photo and an overhead photo with the keeper off. Do not force the board or rebend the pins.

## Design limits

Nominal PCB 18 x 22.5 x 1.6 mm. Pocket 18.76 x 23.10 mm. Support level 8.6 mm from the bottom of the base. Keeper stops at 10.6 mm for 0.4 mm nominal vertical play. The center spine clears the label side by 3.8 mm. The bent pin and connector shapes are estimates. Mechanical fit and thread strength still need physical confirmation.

The STL files passed single-solid mesh checks and Bambu Studio X2D slicing at 0.20 mm. CAD checks used simplified electronics, the Ore assembly, four additional powered terrain lids and six dock rotations. No physical print or electrical test performed. For regeneration, run mount.py with the included Lid source and Hardware files. See the source notes in current.
