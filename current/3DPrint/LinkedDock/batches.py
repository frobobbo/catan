from build import *
# Keep bed orientation and part spacing, with separate shells for each part.
def plate(name,items):
    dtype=[('n','3f'),('t','(3,3)f'),('x','u2')]
    shells=[]
    for part,x,y in items:
        t=np.fromfile(root/(part+'.stl'),dtype=dtype,offset=84)
        t['t']+=np.float32([x,y,0])
        shells.append(t)
    t=np.concatenate(shells)
    assert max(np.ptp(t['t'].reshape(-1,3),axis=0))<230
    with (root/('Batch-'+name+'.stl')).open('wb') as stream:
        stream.write(name.encode().ljust(80,b' ')+struct.pack('<I',len(t)))
        t.tofile(stream)
plate('Covers-38',[('Cable-cover',21*(i%6),10*(i//6)) for i in range(38)])
for n in ['Standard','Close','Easy']:
    plate(n+'-36',[('Key-'+n,19*(i%6),15*(i//6)) for i in range(36)])
plate('Try-first',[('Dock-test-print-two',-25,y) for y in (-11,11)]+[('Water-test',7,0)]+[('Cable-cover',42,-28),('Cable-cover',62,-28)]+[('Key-'+n,x,15*(1-i)) for i,n in enumerate(['Close','Standard','Easy']) for x in [42,62]])
