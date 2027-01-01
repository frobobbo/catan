from pathlib import Path
import re,zipfile,numpy as np
root=Path(__file__).resolve().parents[1]
# Preserve the X2D machine, material and manual nozzle profiles.
template=root/'Summit 8.1 - four color X2D.3mf'
def mesh(name):
 data=np.fromfile(root/'Color'/(name+'.stl'),dtype=[('n','3f'),('tri','(3,3)f'),('a','u2')],offset=84)
 v,f=np.unique(data['tri'].reshape(-1,3),axis=0,return_inverse=True)
 return '<mesh><vertices>'+''.join(f'<vertex x="{x}" y="{y}" z="{z}"/>' for x,y,z in v)+'</vertices><triangles>'+''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in f.reshape(-1,3))+'</triangles></mesh>'
names=iter(['Meadow','Slate','Ochre','Snow'])
with zipfile.ZipFile(template) as t:
 files={f:t.read(f) for f in t.namelist()}
key='3D/3dmodel.model'
files[key]=re.sub('<mesh>.*?</mesh>',lambda m:mesh(next(names)),files[key].decode(),flags=re.S).encode()
temp=template.with_suffix('.tmp')
with zipfile.ZipFile(temp,'w',8) as z:
 for f,b in files.items():
    z.writestr(f,b)
temp.replace(template)
