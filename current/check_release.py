"""Validate release files and links using the standard library, from any directory."""
from pathlib import Path
from urllib.parse import unquote
import json, re, struct, zipfile, xml.etree.ElementTree as ET

root=Path(__file__).resolve().parent
pr=root/'3DPrint'
def require(path):
    assert path.is_file() and path.stat().st_size>0, path
for name in ['Instructions/Assembly.pdf','Instructions/Parts list.csv','Firmware/TileSix/TileSix.ino',
             'BoardView/Board.html','BoardView/Tidewater.glb','3DPrint/Hardware/LCD - 6.2 mm pocket.stl',
             '3DPrint/ESP32-integral/03-Integrated-base.stl','3DPrint/ESP32-integral/02-Keeper.stl']:
    require(root/name)
for n in ['Dock','Tile']:
    for ext in ['BOM.csv','CPL.csv','Assembly.csv','Gerbers.zip','Placement.pdf']:
        require(root/'PCB'/n/(n+'-'+ext))
for n in ['Center','Triple-A','Triple-B','Triple-C','Batch-Try-first','Batch-Covers-38','Batch-Standard-36','Batch-Easy-36','Batch-Close-36']:
    require(pr/'LinkedDock'/(n+'.stl'))
for n in ['Harbor','East','West','Islets','East-Reverse','West-Reverse']:
    for ext in ['.3mf','.stl']:require(pr/'Coast'/(n+ext))
for n in ['Any','Brick','Grain','Ore','Wood','Wool']:require(pr/'HarborMarkers'/(n+'.stl'))
for n in ['Nine-trades','Nine-trades-Loose','Trial-Standard','Trial-Loose']:require(pr/'HarborMarkers'/(n+'.3mf'))
for d in [pr/'Lid']+[pr/'Terrain'/n for n in ['Forest','Fields','Pasture','Clay Hills','Desert']]:
    assert len(list(d.glob('*.3mf')))==len(list(d.glob('*single material.stl')))==1,d
    assert len(list((d/'Color').glob('*.stl')))==4,d
for pat in ['Shore *.stl','Water-?-?.stl','Batch-Water-*.stl','Controller cradle*.stl','Dock - 4mm seat.stl','Base 20mm - D600.stl']:
    assert not list(pr.rglob(pat)),pat
for p in root.rglob('*.md'):
    for url in re.findall(r'\]\(([^)]+)\)',p.read_text('utf8')):
        if not url.startswith(('https://','http://','#')):
            assert (p.parent/unquote(url.split('#')[0])).exists(),(p,url)
for p in pr.rglob('*.stl'):
    with p.open('rb') as f:n=struct.unpack_from('<I',f.read(84),80)[0]
    assert n and p.stat().st_size==84+n*50,p
for p in [*root.rglob('*.zip'),*pr.rglob('*.3mf')]:
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None,p
        if p.suffix=='.3mf':
            cfg=json.loads(z.read('Metadata/project_settings.config'))
            assert cfg['filament_map_mode']=='Manual' and sorted(cfg['filament_map'])==['1','1','1','2'],p
            assert 'X2D' in str(cfg.get('printer_model','')),p
            meshes=ET.fromstring(z.read('3D/3dmodel.model')).findall('.//{*}mesh')
            assert len(meshes)==4 and all(len(m.find('{*}triangles')) for m in meshes),p
print('Current build checks passed:',len(list(pr.rglob('*.stl'))),'STLs,',len(list(pr.rglob('*.3mf'))),'X2D projects')
