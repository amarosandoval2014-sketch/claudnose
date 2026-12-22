from hero import *
s,b,c=scene(48,drops=4200,w=1920,h=1080);s.cycles.adaptive_threshold=.02
k=cam(50,2.6)

for o in [o for o in bpy.data.objects if not o.parent]:
    if o.name.startswith('pine') and o.location.x>0: o.location.x-=.75;o.location.y-=.1;o.scale=(.62,)*3
    if o.name.startswith('orn') and abs(o.location.x-1.05)<.01: o.location=(.74,.42,.2);o.scale=(.62,)*3
    if o.name.startswith('orn') and abs(o.location.x-.72)<.01: o.location=(.56,-.14,.13);o.scale=(.87,)*3
look(k,(1.5,-6.3,1.42),(1.27,0,1.26),6.0)
go('fr/end2.png')
