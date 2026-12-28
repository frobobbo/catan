from pathlib import Path
import re,zipfile,numpy as np
root=Path(__file__).resolve().parents[1]
template=root.parent/'OreTileV7/Summit-A1.3mf'
def mesh(name):
 data=np.fromfile(root/'Color'/(name+'.stl'),dtype=[('n','3f'),('tri','(3,3)f'),('a','u2')],offset=84)
 v,f=np.unique(data['tri'].reshape(-1,3),axis=0,return_inverse=True)
 return '<mesh><vertices>'+''.join(f'<vertex x="{x}" y="{y}" z="{z}"/>' for x,y,z in v)+'</vertices><triangles>'+''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in f.reshape(-1,3))+'</triangles></mesh>'
names=iter(['Meadow','Slate','Ochre','Snow'])
with zipfile.ZipFile(template) as t,zipfile.ZipFile(root/'Summit 8.1 - four color A1.3mf','w',8) as z:
 for f in t.namelist():
    b=t.read(f)
    if f=='3D/3dmodel.model':b=re.sub('<mesh>.*?</mesh>',lambda m:mesh(next(names)),b.decode(),flags=re.S).replace('Ore V7','Ore V8.1').encode()
    if f=='Metadata/model_settings.config':b=b.replace(b'Ore V7',b'Ore V8.1')
    z.writestr(f,b)
