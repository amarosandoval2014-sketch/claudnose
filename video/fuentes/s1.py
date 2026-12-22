from hero import *
s,b,c=scene(18,drops=4200)
k=cam(60,2.8)
A,B=Vector((.95,-1.35,1.75)),Vector((-.25,-3.75,1.32)); TA,TB=Vector((.02,0,1.52)),Vector((0,0,1.16))
def f(i):
    t=i/47; e=t*t*(3-2*t)*.75+.25*t
    p=A.lerp(B,e); a=(1-e)*.0; tg=TA.lerp(TB,e); look(k,p,tg,(Vector((0,0,tg.z))-p).length-.33)
fr=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(48)
go('fr/s1/%04d.png',fr,f)
