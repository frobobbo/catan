from geometry import *
from scipy.ndimage import gaussian_filter
@njit(cache=True)
def raster(v,f,w,h):
    D=np.full((h,w),-2000.,np.float32);I=np.full((h,w),-1,np.int32)
    for index in range(len(f)):
        i,j,k=f[index];x,y,z=v[i];a,b,c=v[j];d,e,g=v[k]
        a-=x;b-=y;c-=z;d-=x;e-=y;g-=z;m=a*e-b*d
        if abs(m)<1e-7:continue
        for iy in range(max(0,math.ceil(y+min(0,b,e))),min(h,math.floor(y+max(0,b,e))+1)):
            for ix in range(max(0,math.ceil(x+min(0,a,d))),min(w,math.floor(x+max(0,a,d))+1)):
                s=((ix-x)*e-(iy-y)*d)/m;t=((iy-y)*a-(ix-x)*b)/m
                if s>=-1e-6 and t>=-1e-6 and t+s<=1.000001:
                    val=z+s*c+t*g
                    if val>D[iy,ix]:
                        I[iy,ix]=index;D[iy,ix]=val
    return D,I
@njit(cache=True)
def shadows(D,I,shade,R,S,zoom,offset):
    H,W=D.shape
    for y in range(H):
        for x in range(W):
            u=(x-W/2)/zoom;v=(y-H/2)/zoom;z=D[y,x]
            if I[y,x]==-1:
                z=-(R[0,2]*u+R[1,2]*v)/R[2,2]
                D[y,x]=z
            a=u*R[0,0]+v*R[1,0]+z*R[2,0]
            b=u*R[0,1]+v*R[1,1]+z*R[2,1]
            c=u*R[0,2]+v*R[1,2]+z*R[2,2]
            xx=round(4*(a+offset[0]*c)+1450)
            yy=round(4*(b+offset[1]*c)+1450)
            if 0<=xx<2900 and 0<=yy<2900 and S[yy,xx]>c+.52:shade[y,x]+=1
@njit(cache=True)
def finish(D,I,shade,A,C,F,zoom,b):
    H,W=D.shape
    rgb=np.empty((H,W,3),np.uint8)
    for y in range(H):
        for x in range(W):
            idx=I[y,x];sh=shade[y,x];ao=A[y,x]
            for j in range(3):
                if idx<0:
                    ao=0
                    q=(245-j*4)*(1-.20*sh-.1*ao-.035*((x/W)**2+(y/H)**2))
                elif C[idx,3]>0:q=C[idx,j]
                else:q=C[idx,j]*((.61+.48*F[idx])*(1-.21*ao)-.23*sh)+5
                rgb[y,x,j]=min(255,max(0,q))
    return rgb
g=np.load('geo.npz');V,F,C=g['v'],g['f'],g['c']
N=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
N/=np.maximum(1e-10,np.linalg.norm(N,axis=1))[:,None]
def render(name,theta,b,w,h,z,ss):
    w*=ss;h*=ss;z*=ss
    a=math.sqrt(1-b*b);p=math.sin(theta);q=math.cos(theta)
    R=np.array([[q,p,0],[b*p,-b*q,-a],[p*a,-q*a,b]],np.float32)
    v=V@R.T
    v[:,:2]*=z
    v[:,:2]+=[w/2,h/2+17*z*a]
    D,I=raster(v,F,w,h)
    shade=np.zeros_like(D)
    off=[(.65,-.48),(.5,-.36),(.75,-.3),(.48,-.64),(.61,-.79),(.86,-.54)]
    for o in off:
        proj=V.copy()
        proj[:,:2]=1450+4*(proj[:,:2]+V[:,2:3]*o)
        S,T=raster(proj,F,2900,2900)
        shadows(D,I,shade,R,S,z,o)
        del S,T
    shade=gaussian_filter(shade/len(off),1.28*z)
    A=np.zeros_like(D)
    for r in [1.4,4,11,23]:
        avg=uniform_filter(D,2*int(z*r)+1,mode="nearest")
        A+=np.clip((avg-D)/r,0,1)*.67
    light=N@np.float32([-.48,.42,.788])
    fac=np.clip(light,0,1)+.08*np.maximum(N[:,2],0)
    rgb=finish(D,I,shade,A,C,fac,z,b)
    im=Image.fromarray(rgb).resize((w//ss,h//ss),1)
    im.save(name+'.png')
    im.thumbnail((1000,990),1);im.save(name+'-preview.png')
if __name__=='__main__':
    ss=int(sys.argv[1])
    render('Table',-.39,.725,2280,1780,3.23,ss)
    render('Overhead',0,1.,2040,2310,3.22,ss)
