# Maintaining the build

All production inputs, current prototypes, source files, drawings and print outputs live under current. Update them together. Git history holds superseded builds. There is no directory sync or separate archive to refresh.

## Regeneration

Use Python 3.11 on Windows with Segoe UI fonts and the packages in requirements.txt. Install with python -m pip install -r requirements.txt inside a virtual environment. Work on a clean branch. Run scripts from their own folders. Some scripts replace outputs in place. The Summit X2D project is the machine and material template. Keep the file in place.

1. In 3DPrint/Lid/Source, build.py regenerates the relief, four color meshes, clip tests and playing pieces. keeper.py writes the tested LCD keeper. project.py updates the Summit X2D template from its color meshes.
2. In 3DPrint/Terrain/Source, build_terrain.py regenerates the five other lids. preview.py renders the terrain grid. In 3DPrint/ESP32-integral run mount.py then view.py. This adds the controller foundation to the shared 20 mm shell.
3. In 3DPrint/LinkedDock run build.py, batches.py and layout.py. In 3DPrint/Coast run coast.py, check.py, preview.py and map.py. Then run LinkedDock/validate.py and LinkedDock/view.py. Keep reversed cable tunnels on the two specified sides.
4. In 3DPrint/HarborMarkers run markers.py, fit.py, verify.py and render.py. In BoardView run geometry.py, export.py, render.py 2 and detail.py. The geometry cache is local. The HTML viewer and GLB are presentation models, not manufacturing files.
5. For PCB changes only, use PCB/Source/pcb.py to generate fabrication data, verify.py for Gerber readback and drawings.py for the placements and wiring sheet. Keep the approved Gerber archives unless the design changes. Validate the fabricator preview independently.
6. Run Instructions/guide.py after updating the illustrations. Review the rendered document and check page references. Slice changed plates in Bambu Studio with the X2D profile, inspect nozzle mapping, then run python current/check_release.py from the repository root.

Standalone STLs for the receiver clamp, plug and some gauges are manufacturing inputs. The remaining generators reuse them where applicable. There is no generator for every individual mesh.
