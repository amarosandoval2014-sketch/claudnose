from lib import *
def scene(spp=40,capped=True,w=1280,h=720,drops=2600):
    s=reset(w,h,spp);world((.05,.02,.02),.5)
    b,c=bottle(capped=capped,drops=drops,rotz=math.radians(-90-90))
    snowground();backdrop()
    red=mat('or',(.6,.008,.015),.12,.5,coat=1);go_=mat('og',(1,.6,.2),.16,1);wh=mat('ow',(.9,.88,.85),.25,.0,coat=1)
    ornament((-.95,.55,.27),.27,red);ornament((1.05,.75,.32),.32,go_);ornament((.72,-.1,.15),.15,red);ornament((-.66,-.02,.12),.12,go_);ornament((-1.55,1.1,.3),.3,wh)
    pine((-2.0,.75,.12),(0,-.1,-.25),1.5,1);pine((2.1,.9,.15),(0,-.1,math.pi+.3),1.5,2);pine((-1.7,.1,.05),(0,-.05,.1),1.0,3);pine((1.75,.15,.05),(0,-.05,math.pi-.1),.95,4)
    light('rimL',(-2.2,1.6,2.4),(0,0,1.3),.8,150,(1,.55,.22),2.4)
    light('rimR',(2.2,1.5,2.2),(0,0,1.3),.8,140,(1,.62,.3),2.4)
    light('key',(-1.6,-2.8,2.6),(0,0,1.1),1.0,75,(1,.9,.78),1.8)
    light('back',(0,1.7,1.1),(0,0,1.1),1.1,38,(1,.5,.2),1.8)
    light('fill',(2.4,-2.6,1.2),(0,0,1),.5,26,(.8,.88,1),2.4)
    return s,b,c
if __name__=='__main__':
    s,b,c=scene(int(sys.argv[2]))
    k=cam(60,2.8)
    if sys.argv[1]=='w':look(k,(0,-5.2,1.35),(0,0,1.2))
    if sys.argv[1]=='m':look(k,(.5,-2.2,1.5),(.05,0,1.35),1.95)
    go('t_%s.png'%sys.argv[1])
