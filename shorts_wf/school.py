"""Vertical open-water blocking and shared contact point for a cleaning encounter."""
from math import pi, sin, cos
from tracking import color as C, smooth, ring
from staging import bust


def fish(F,d,x,y,k,t,shark=False,flip=False):
    # Head at +155, tail hinge at -171. Keep the nose and hinge
    # available to the director as contact points in the same coordinate space.
    f=-1 if flip else 1
    ink=C("0e2943")
    top=C("526c8c" if shark else "1b7199")
    mid=C("7798af" if shark else "4fb8dc")
    fin=C("435f83" if shark else "ffbb25")
    pale=C("d8f0ea")
    beat=sin(t*(3.1 if shark else 7.4))*(14 if shark else 22)
    def at(a,b):
        return x+f*a*k,y+b*k
    def patch(points,col,w=0):
        pts=[at(a,b) for a,b in points]
        F.poly(d,pts,col)
        if w:
            F.line(d,pts+pts[:1],ink,k*w)
    if shark:
        patch([(-73,-34),(-34,-114),(-15,-76),(23,-42)],fin,5)
        patch([(-154,0),(-247,-116+beat),(-219,-33+beat),(-201,beat),(-218,62+beat),(-156,13)],fin,5)
    else:
        patch([(-71,-34),(-24,-92),(-11,-43)],fin,5)
        patch([(-148,0),(-211,-67+beat),(-178,beat),(-211,67+beat)],fin,4)
    sil=[(-176,-10),(-97,-34),(-22,-53),(45,-50),(98,-38),(141,-17),(155,-4),
         (151,7),(102,33),(25,49),(-49,42),(-121,20),(-176,10)]
    patch(sil,mid,6)
    patch([(-157,-7),(-97,-31),(-22,-49),(45,-46),(97,-34),(129,-18),(48,-27),(-32,-20)],top)
    patch([(-130,12),(-58,17),(51,14),(147,0),(101,30),(25,45),(-47,38)],pale)
    patch([(-2,6),(-78,69 if shark else 49),(-46,5)],fin,4)
    for j in range(5 if shark else 2):
        a=41+j*7
        F.line(d,[at(a,-17),at(a-4,1),at(a,16)],ink,2.6*k)
    if not shark:
        for j in range(6):
            a=-68-14*j
            for r in (-1,1):
                h=r*(35-j*3)
                patch([(a,h-r*4),(a-12,h+r*7),(a-12,h-r*6)],fin,2)
        F.line(d,[at(-133,0),at(20,-6)],C("ffe45c"),4*k)
    for r,col in [(13,ink),(10,C("fff6cf")),(7,ink)]:
        F.circle(d,*at(105,-13),r*k,col)
    F.circle(d,*at(108,-16),2.6*k,C("ffffff"))
    F.line(d,[at(109,10),at(128,9),at(152,-1)],ink,3*k)


def sea(F,d,img,t,pan,depth):
    F.vgrad(img,C("32afc2" if not depth else "187891"),C("0c284d"))
    for j in range(7):
        x=(j*401-pan*.24)%(F.W+700)-230
        F.poly(d,[(x,0),(x+91,0),(x-280,1070),(x-294,1070)],C("298aaa" if not depth else "186587"))
    for j in range(32):
        x=(j*157-pan*.79+12*sin(j+t))%(F.W+20)-8
        y=1900-(j*361+t*64)%1860
        if not j%6:
            ring(F,d,x,y,9+j%6,"76c4d0",3)
        else:
            F.circle(d,x,y,3+j%3,C("6dbbc9"))
    for j in range(4):
        x=(j*313-pan*.38)%1480-230
        y=1850+41*sin(t+j)
        F.ellipse(d,x,y,355,141,C("102747"))


def render(F,K,img,d,i,t,u,offset):
    q=smooth(u)
    pan=t*146+offset*880
    sea(F,d,img,t,pan,i in (4,5,6,7))
    tail=64*sin(t*1.74)
    if i<=4:
        # Stage a loose school below and behind the shark.
        z=(1.04+.26*(1-q),.84+.15*q,1.12-.24*q,.82,.95+.26*q)[i]
        x=597+125*q+28*sin(t*.93)-offset*441
        y=863+tail*.33
        fish(F,d,x,y,1.34*z,t,True)
        for j,(a,b) in enumerate([(327,1090),(119,1218),(385,1337),(139,1476)]):
            fish(F,d,a+96*q+21*sin(t*2+j)-offset*431,b+31*sin(t+j),
                 .59*z*(1-.07*j),t+j)
        if i==3:
            for vx in (80,1000):
                for vy in (636,1560):
                    F.line(d,[(vx+(70 if vx<500 else -70),vy),(vx,vy),(vx,vy+(65 if vy<1000 else -65))],C("d9fffa"),9)
        if i in (0,1,2):
            K.DB.doug(d,773-53*q+27*sin(t),1690+58*sin(t*1.7),.72 if i==2 else .81,"swim",t,
                      facing=-1,face="shock" if i==0 else "worry",stage=((x,y),False,x))
        else:
            bust(F,d,757,1466,1.06+.18*q,t,u,-1,i==4,-.62)
    elif i in (5,8):
        # Both surfaces move together for the rub. Show actual separation afterwards.
        z=2.11+.53*(q if i==5 else 1-q)
        tip=641+41*sin(t)
        yy=1010+tail
        entry=smooth((u-.22)*2.5) if i==5 else 1-smooth(u*1.32)
        k=1.14+.45*entry
        centre=tip-375*(1-entry) if i==5 else tip-1060*(1-entry)
        fish(F,d,tip+171*z,yy,z,t,True)
        fish(F,d,centre,yy+72+17*sin(t*6)+129*(1-entry),k,t,flip=i==8)
        if entry>.87:
            for v in (-1,0,1):
                F.line(d,[(tip+v*36,yy-52),(tip+v*81,yy-96-14*sin(t*9))],C("ffde73"),10)
        bust(F,d,263,1560,1.05,t,u,1,False,-.71)
    elif i in (6,7):
        # A raking view across denticles. No parasite disappears on the hypothesis.
        z=1+.24*(q if i==6 else 1-q)
        F.rrect(d,-120,691,1190,1430,141,C("163855"))
        for r in range(4):
            for j in range(8):
                x=(j*210+103*(r%2)-t*135)%(1680)-345
                y=784+r*155
                for dh,c in [(13,"0e2a4a"),(0,"679eb8"),(-21,"a1ccda")]:
                    p=[(x+z*a,y+b+dh) for a,b in [(-88,-14),(-50,-51),(52,-54),(123,0),(53,56),(-48,51)]]
                    F.poly(d,p,C(c))
                for h in (-30,0,30):
                    F.line(d,[(x-32,y+h-21),(x+65*z,y-21+h*.54)],C("548298"),10)
        if i==7:
            F.ellipse(d,545,919,235,129,C("12334e"))
            F.ellipse(d,545,913,224,115,C("38677e"))
            for j in range(6):
                a=j*pi/3+t*.24
                F.line(d,[(545+34*cos(a),913+34*sin(a)),(545+76*cos(a),913+76*sin(a))],C("ffad54"),12)
            F.ellipse(d,545,913,59,39,C("ffdb80"),t*.24)
        bust(F,d,227 if i==6 else 797,1599,1.09,t,u,1 if i==6 else -1,False,-.82)
    else:
        x=467+277*q
        y=1288-229*q
        K.DB.doug(d,x,y+423,.76,"swim",t,facing=1,face="shock",stage=((x-460,y),False,x))
        for j in range(3):
            v=smooth((u-j*.11)*1.34)
            fish(F,d,x-348-121*j-165*(1-v),y+75+j*178+34*sin(t*2+j),.67,t+j)
