"""Package the five designs with Summit and check the slicer project mesh order."""
from pathlib import Path
import zipfile,struct,xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1]
ore=root.parent/'OreTileV8_1'
out=root.parent/'Downloads/Ridge-Country.zip'
with zipfile.ZipFile(out,'w',8) as pack:
    for p in [root/'Preview.png',root/'README.md']:
        pack.write(p,p.name)
    for p in [*sorted(root.glob('*/*.3mf')),next(ore.glob('*.3mf'))]:
        src=p.parent
        name='Summit' if src==ore else src.name
        stl=next((ore/'STL' if src==ore else src).glob('*single material.stl'))
        pack.write(p,name+'/'+p.name)
        pack.write(stl,name+'/'+stl.name)
        with zipfile.ZipFile(p) as z:
            assert z.testzip() is None
            nodes=ET.fromstring(z.read('Metadata/model_settings.config')).findall('.//part')
            meshes=ET.fromstring(z.read('3D/3dmodel.model')).findall('.//{*}mesh')
            assert len(nodes)==len(meshes)==4
            labels=[e.find("metadata[@key='name']").attrib['value'] for e in nodes]
            assert len(set(labels))==4
            for key,m in zip(labels,meshes):
                f=src/'Color'/(key+'.stl')
                assert len(m.findall('.//{*}triangle'))==struct.unpack_from('<I',f.read_bytes(),80)[0]
                pack.write(f,name+'/Color/'+f.name)
            print(name,labels)
    pack.write(ore/'Reference/LCD - 6.2 mm pocket.stl','Hardware/LCD - 6.2 mm pocket.stl')
    pack.write(ore/'LCD-closeup.png','Hardware/LCD-closeup.png')
    pack.write(ore/'Ore-Tile-V8.1-Guide.pdf','Assembly guide.pdf')
with zipfile.ZipFile(out) as z:
    assert len(z.namelist())==41 and z.testzip() is None
