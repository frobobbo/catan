import numpy as np,struct,json,base64,gzip
from pathlib import Path
g=np.load('geo.npz');v,f,c=g['v'],g['f'],g['c']
# Increase LCD layer separation for browser depth precision.
v[np.unique(f[np.isin(c[:,3],[2,3])]),2]+=.10
v[np.unique(f[(c[:,3]==1) & (c[:,0]==24)]),2]+=.10
v[np.unique(f[c[:,3]==3]),2]+=.14
# glTF Y up, in meters
points=np.ascontiguousarray(v[:,[0,2,1]]*np.float32([.001,.001,-.001]))
raw=bytearray()
doc={'asset':{'version':'2.0','generator':'Tidewater assembly preview'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'Tidewater | roll 6'}],'meshes':[{'primitives':[]}],'materials':[],'accessors':[],'bufferViews':[]}
def put(arr,target):
    idx=len(doc['accessors'])
    doc['bufferViews'].append(dict(buffer=0,byteOffset=len(raw),byteLength=arr.nbytes,target=target))
    if target==34962:
        acc=dict(componentType=5126,count=len(arr),type='VEC3',min=arr.min(0).tolist(),max=arr.max(0).tolist())
    else:acc=dict(componentType=5125,count=arr.size,type='SCALAR')
    doc['accessors'].append(dict(bufferView=idx,**acc))
    raw.extend(arr.tobytes())
    return idx
def linear(rgb):return np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
for i,col in enumerate(np.unique(c,axis=0)):
    ids,idx=np.unique(f[np.all(c==col,axis=1)].ravel(),return_inverse=True)
    pos=put(points[ids],34962);fx=put(idx.astype(np.uint32),34963)
    color=linear(col[:3].astype(float)/255)
    glow=.84 if col[3] in [2,3] else 0
    doc['materials'].append(dict(name=('LCD ' if col[3] else 'PLA ')+bytes(col[:3]).hex(),pbrMetallicRoughness=dict(baseColorFactor=(color*(1-glow)).tolist()+[1],metallicFactor=0,roughnessFactor=.8),emissiveFactor=(color*glow).tolist()))
    doc['meshes'][0]['primitives'].append(dict(attributes=dict(POSITION=pos),indices=fx,material=i))
doc['buffers']=[{'byteLength':len(raw)}]
h=json.dumps(doc,separators=(',',':')).encode()
h+=b' '*(-len(h)%4)
glb=struct.pack('<4s4I',b'glTF',2,28+len(h)+len(raw),len(h),0x4e4f534a)+h+struct.pack('<I4s',len(raw),b'BIN\0')+raw
Path('Tidewater.glb').write_bytes(glb)
print(len(glb),len(doc['materials']))
# Bake simple lighting per triangle for the browser preview
p=v[f];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);n/=np.maximum(1e-9,np.linalg.norm(n,axis=1))[:,None]
light=.53+.54*np.maximum(0,n@np.float32([-.5,.41,.76]))+.13*np.maximum(n[:,2],0)
light[c[:,3]!=0]=1
packed=np.zeros((len(f),3,5),np.int16)
packed[:,:,:3]=np.rint(p*[90,90,500]).astype('i2')
packed.view('uint8')[:,:,6:9]=np.clip(c[:,:3]*light[:,None],0,255).astype('uint8')[:,None,:]
payload=base64.b64encode(gzip.compress(packed.tobytes(),compresslevel=3)).decode()
Path('Board.html').write_text(Path('viewer.template').read_text('utf8').replace('PAYLOAD',payload),'utf8')
