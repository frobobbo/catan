from markers import *
from check import read
import xml.etree.ElementTree as ET
for f in work.glob('*.3mf'):
    z=zipfile.ZipFile(f)
    tree=ET.fromstring(z.read('3D/3dmodel.model'))
    items=[]
    for mesh in tree.findall('.//{*}mesh'):
        v=np.array([[float(p.get(a)) for a in 'xyz'] for p in mesh.find('{*}vertices')],dtype=np.float32)
        t=np.array([[int(p.get(a)) for a in ('v1','v2','v3')] for p in mesh.find('{*}triangles')],dtype=np.uint32)
        o=M(Mesh(v,t))
        print(f.name,len(t),o.status())
        assert o.status().name=='NoError'
        items.append(o)
    assert abs(sum(p.volume() for p in items)-sum(items,M()).volume())<.001
    assert len(sum(items,M()).decompose())==(9 if f.name.startswith('Nine') else 1)
