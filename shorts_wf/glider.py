"""Flying fish. One rightward glide, two contact points and an underside insert."""
from math import sin, cos, pi
from tracking import color as C, smooth, neutral
from staging import bust


def direct(board):
    for i,b in enumerate(board):
        shot = ("intercept","shore","launch","unfold","descent","contact","anatomy","thrust","reaction","glide","duck")[i]
        b.update(action="glider",framing=shot,shot=shot,
                 set=("diagram" if i==6 else "shore" if i in (0,1,10) else "waterline" if i in (2,5,7) else "air"),
                 join="pass" if i in (2,6,7) else "cut")
    return board


def fish(F,d,x,y,k,a,wing,beat):
    ink=C("0c2944")
    def at(u,v):
        return x+k*(u*cos(a)-v*sin(a)),y+k*(u*sin(a)+v*cos(a))
    def shape(points,c):
        pts=[at(*p) for p in points]
        F.poly(d,pts,C(c))
        F.line(d,pts+[pts[0]],ink,4*k)
    def fin(s):
        p=(-163, s*(14+(99 if s<0 else 38)*wing))
        shape([(28,0),(-45,s*(21+(62 if s<0 else 20)*wing)),p,(-139,s*17),(-45,0)],"4abac9" if s<0 else "8feade")
        for j in range(1,5):
            F.line(d,[at(19,0),at(-145+19*j,s*(14+wing*((108-9*j) if s<0 else (40-4*j))))],C("207394"),2*k)
    fin(-1)
    # The long lower lobe trails the body. The tail oscillates while the extended fins glide.
    tail=-158+beat*15
    shape([(-89,0),(tail,-48),(-129,0),(tail-36,87),(-105,24)],"efa33a")
    F.line(d,[at(-116,9),at(tail-22,67)],C("ffdf70"),5*k)
    shape([(-115,0),(-46,-34),(44,-41),(92,-25),(125,-2),(96,20),(46,34),(-34,29)],"2275aa")
    shape([(-99,6),(25,-5),(117,0),(86,23),(30,34),(-32,28)],"e1ffef")
    F.line(d,[at(-73,-16),at(32,-29)],C("77dedb"),6*k)
    for r,c in [(17,"0b253c"),(12,"ffd16c"),(8,"10203b")]:
        F.circle(d,*at(76,-12),r*k,C(c))
    F.circle(d,*at(79,-15),3*k,C("ffffff"))
    F.line(d,[at(96,6),at(114,3)],ink,3*k)
    fin(1)
    return at(tail-36,87)


def draw(F,d,img,i,t,u,offset):
    neutral(F)
    q=smooth(u)
    water=[1330,1280,1190,1470,1410,1300,1480,1240,1310,1330,1430][i]
    travel=t*89+offset*290
    F.vgrad(img,C("1287b9" if i in (3,9,10) else "5fbdd7"),C("fff1bc"),0,water)
    F.circle(d,860-travel*.025,725,142,C("ffdf89"))
    for j in range(7):
        xx=(j*377-travel*.45)%1530-240
        yy=626+j%3*130
        for a,b,r in [(0,0,85),(94,-15,65),(-80,7,48)]:
            F.ellipse(d,xx+a,yy+b,r,31,C("e0f5ed"))
    for j in range(5):
        x=(j*481-travel*.67)%1880-440
        F.poly(d,[(x-310,water),(x-39,water-86-j*15),(x+91,water-69),(x+372,water)],C("498d98"))
    F.vgrad(img,C("24c4c6"),C("07416b"),water,1920)
    for j in range(65):
        a=(j*349-travel*(2+j%5))%1290-100
        b=water+(j*43)%(1900-water)
        F.line(d,[(a,b),(a+34+j%6*15,b)],C("94eee0" if j%3==0 else "31aabb"),3+j%6)
    if i in (0,1,10):
        F.poly(d,[(0,1640),(1080,1460),(1080,1920),(0,1920)],C("ffe2a0"))
        F.line(d,[(0,1640),(1080,1460)],C("fff7dc"),18)
        for j in range(12):
            F.ellipse(d,(j*347)%1080,1740+j%4*55,27,6,C("e7b778"))
    if i==6:
        F.vgrad(img,C("112946"),C("226377"))
        for j in range(20):
            F.line(d,[(0,80+j*100),(1080,80+j*100)],C("245169"),3)
        tip=fish(F,d,950+q*90,1030,4.1,0,0,0)
        for yy in (1030-48*4.1,1030,tip[1]):
            F.line(d,[(97,yy),(510,yy)],C("ffe483"),5)
        F.line(d,[(127,1030),(127,tip[1])],C("ffc14e"),14)
        bust(F,d,883,1610,.86,t,u,-1,False,-.63)
        return
    if i==1:
        F.ellipse(d,550,1650,398,53,C("d5a667"))
        F.rrect(d,245,1440,874,1636,70,C("e15c50"))
        F.line(d,[(283,1500),(835,1500)],C("ffe197"),35)
        bust(F,d,557,1280,1.42,t,u,-1,False,-.1,smile=True)
        return
    x,y,k,a,w,b=(
        (168+516*u,932+78*q,1.16+.42*q,-.11,1,0),
        (0,0,0,0,0,0),
        (274+518*u,water+30-444*q,1.62,-.48,smooth((u-.58)*3),sin(t*38)),
        (510+137*u,1040-64*sin(pi*u),2.15+.34*q,-.10,q,0),
        (250+432*u,810+366*q,1.5,.18,1,0),
        (467+230*u,water-264+126*q,1.85,-.025,1,0),
        (0,0,0,0,0,0),
        (545+133*u,water-166+7*sin(t*34),2.0,0,1,sin(t*38)),
        (182+528*q,1050-275*q,1.19,-.30,1,0),
        (393+306*u,water-203-271*q,1.72,-.16,1,0),
        (-140+1460*u,984-142*sin(pi*u),1.42,-.04,1,0))[i]
    if i in (0,4,8,10):
        dip=smooth((u-.16)*3.2) if i==10 else 0
        bust(F,d,772 if i!=8 else 280,(1620 if i in (4,8) else 1350)+240*dip,1.48 if i in (0,10) else 1.18,t,u,
             -1 if i!=8 else 1,i!=4,-.62,smile=i==4)
    tip=fish(F,d,x+offset*250,y,k,a,w,b)
    if i in (2,5,7,9) and tip[1]>=water-5:
        F.ellipse(d,tip[0],water+15,94,19,C("46d4ce"))
        for j in range(14):
            v=(j*.417+t*2.1)%1
            F.circle(d,tip[0]-v*(60+j*14),water-4-(40+7*j)*sin(pi*v),9-6*v,C("f4ffec"))
    if i in (2,3,5,7,9):
        bust(F,d,915,1725,.72,t,u,-1,False,-.5)
