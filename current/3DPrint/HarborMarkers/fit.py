from markers import *
from check import read,check
cases=[('Harbor',0,31),('East',-39.5,43),('West',39.5,43),('West-Reverse',39.5,43),('East-Reverse',-39.5,43)]
for n,x,y in cases:
    border=read(work.parent/'Coast'/(n+'.stl'))
    for gap in [.4,.6]:
        obj=place(up(slab(outline,0,2.2)+slab(foot(gap),-1.4,1.4),28.6),x,y)
        overlap=(border^obj)
        assert overlap.volume()<.0001,(n,gap,overlap.bounding_box())
        for dx,dy in [(.25,0),(-.25,0),(0,.25),(0,-.25)]:
            p=border^place(obj,dx,dy)
            assert p.volume()<.0001,(n,gap,dx,dy,p.bounding_box())

print('All five ship sections passed both marker fits.')
