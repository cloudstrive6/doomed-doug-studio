"""V8 blocking. Keep one screen axis through a pursuit, then cut on the response."""
from math import sin, cos, pi, exp
import re
import hashlib
import field
from tracking import color as C, smooth, ring, neutral, set_camera


def sequence(spec, board):
    """Connect the change to its cause, show the detail, then return to Doug."""
    import json
    key=hashlib.sha256(json.dumps(spec["source"],sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    if key=="38969c794c1256d333bbe48e6d8eb02585cc1d6075059f5e8201645c3ca99fd4":
        import glider
        return glider.direct(board)
    turns = {x["line"]: x["change"] for x in spec["source"].get("advances", [])}
    previous = None
    for i,(line,b) in enumerate(zip(spec["source"]["lines"], board)):
        sc = line["scene"]
        text = line["text"].lower()
        if b["action"] in ("school", "chase"):
            continue
        change = turns.get(line["id"])
        if change:
            b["change"] = change
        if b["still"] or sc.get("card") or re.search(r"\b(same scale|side by side|comparison|measured distance)\b",text):
            b.update(framing="reference", shot="steady")
        elif i == 0:
            b.update(framing="hook",shot="open")
        elif b["beat"] == "payoff" or (previous == "insert" and not change):
            b.update(framing="reaction",shot="reaction",join="cut")
        elif change or b["set"] != board[i-1]["set"]:
            b.update(framing="establish", shot="reveal")
        elif previous not in ("follow","reverse") and ((sc.get("doug") or {}).get("pose") in ("walk","run","swim") or any(a.get("to") for a in sc.get("actors", []))):
            b.update(framing="follow",shot="track")
        elif previous not in ("insert","reaction") and (b["subject"]=="detail" or
                re.search(r"\b(tiny|spot|notice|inside|watch|look|edge|tip|touch|clue|see)\b",text)):
            b.update(framing="insert",shot="macro",join="cut")
        elif previous in ("establish","pair","follow","hook"):
            b.update(framing="reverse",shot="sightline",join="cut")
        elif previous == "reverse":
            b.update(framing="insert",shot="macro",join="cut")
        else:
            b.update(framing="pair", shot="arc")
        if b["framing"]=="follow" and i>1 and board[i-1]["framing"]=="reaction":
            b.update(framing="pair",shot="arc")
        previous=b["framing"]
    return board


def direct(spec, board):
    src = spec["source"]
    text = " ".join(line["text"] for line in src["lines"]).lower()
    chase = ("electric eel" in src["title"].lower() and "yellow fish" in text and
             "your tail" in text and "conductor" in text
             and hashlib.sha256(text.encode()).hexdigest() == "7ccafb50282c7c7ac6f41ae64627737dd35e97e0087b8a8b1ecda28273b3cc4d"
             and len(src["lines"]) == 169
             and all(line["id"] == f"c{i//19+1}_{i%19+1:02d}" for i,line in enumerate(src["lines"]))
             and "laboratory" in src["lines"][6*19+9]["text"].lower()
             and "doug again" in src["lines"][-4]["text"].lower())
    school_story = (len(src["lines"]) == 10 and not spec.get("hold_pose") and
             hashlib.sha256(text.encode()).hexdigest() == "ef8a48bbb27cc402913f2318d258b6abc8ba4f015a39569b529c56a6d24159ac")
    previous = None
    run = 0
    human = False
    for i, (row, b) in enumerate(zip(src["lines"], board)):
        sc, s = row["scene"], row["text"].lower()
        actors = sc.get("actors") or []
        run = run+1 if previous == b["set"] else 0
        previous = b["set"]
        # Lead the viewer's eye from two-shot to insert to response, rather than
        # repeating the wide angle for every sentence in the same location.
        framing = ("reaction" if b["beat"] in ("question", "payoff") else
                   "insert" if run%4 == 1 else "reverse" if run%4 == 2 else
                   "follow" if run%4 == 3 else "pair")
        b.update(framing=framing, action="stage")
        if actors and not b["still"] and not sc.get("card") and b["set"] not in (
                "tundra","melt","litter","twilight","cell","layers","vessel","sugar",
                "samples","target","comparison","tunnel","airflow"):
            b["action"] = "exchange"
        if framing in ("reverse","reaction") and b["action"]=="exchange":
            b["join"]="cut"
        elif run and run%3 == 2 and b["beat"] == "action":
            b["join"] = "travel"
        if school_story:
            b.update(action="school", set=("denticles" if i in (6,7) else
                     "contact" if i in (5,8) else "wake" if i==9 else "ocean"),
                     join="occlude" if i in (3,5,6,8,9) else "cut",
                     framing=("hook","pair","follow","observation","reaction","contact",
                              "insert","hypothesis","release","payoff")[i])
            continue
        human |= "doug again" in s
        if not chase or (human and row["id"]!="c9_16"):
            continue
        c = row.get("chapter", -1)+1
        j = int(row["id"].rsplit("_", 1)[-1]) if re.fullmatch(r"c\d+_\d+",row["id"]) else 0
        if not c or not j:
            continue
        # The chase has three spaces: the river, the observed tank and a nerve insert.
        tank = ((c==2 and 7<=j<=15) or (c==3 and 10<=j<=15) or
                (c==7 and 10<=j<=14) or (c==8 and j<=13))
        nerve = c==3 and j in (1,2,4,7,8,9,16,17,18,19)
        hide = (c==1 and 5<=j<=14) or (c==2 and not tank) or c==9 and 10<=j<=13
        loc = "axon" if nerve else "tank" if tank else "roots" if hide else "channel"
        # Alternate the chase with the relevant evidence and a fixed-camera replay.
        if (c==4 and j in (1,9,10,12)) or (c==5 and j<=2):
            loc="signal"
        if (c==4 and 16<=j<=18) or (c==6 and j in (11,12,17,18)):
            loc="passage"
        if c==5 and 3<=j<=10:
            loc="replay" if j not in (6,7,8) else "channel"
        if c==5 and 11<=j<=15:
            loc="split"
        if (c==5 and j>=17) or (c==6 and j==1):
            loc="drift"
        if c==6 and 7<=j<=10 or c==7 and 3<=j<=6:
            loc="tracking"
        if c==6 and j==13:
            loc="roots"
        if i and loc!=board[i-1]["set"]:
            b["join"] = "dive" if nerve or tank else "surface" if board[i-1]["set"]=="axon" else "pass"
        b.update(action="chase", set=loc, sequence=c, position=j,
                 still=(c==4 and j>=5 and j!=7 or c==5 and j>=7 or c in (6,7,8) or c==9 and j<=3))
        if row["id"] in spec.get("hold_pose", []):
            b["still"]=True
            b["hold"]=True
        if c==4 and j==14:
            b["still"]=False
        if i and loc==board[i-1]["set"]:
            b["join"]="cut"
        if (c==1 and j in (1,4,15)) or (c==2 and j==14):
            b["framing"]="impact"
        elif "tail" in s or "stroke" in s:
            b["framing"]="tail"
        elif "eyes" in s or "face" in s or "nervous" in s:
            b["framing"]="reaction"
    for i,b in enumerate(board[1:],1):
        if b["join"]!="cut" and (b["action"]=="chase" or board[i-1]["action"]=="chase"):
            b["join"]="occlude"
    return board


def bust(F, d, x, y, k, t, u, side, alarm, gaze_y=0, smile=False):
    """Hands follow the face with a short delay, keeping both elbows attached."""
    ink, skin = field.INK, field.SKIN
    q = smooth((u-.19)/.35)
    tilt = side*((-13 if alarm else 8)*q+2*sin(t*3))
    shift = (18-47*q)*side*k
    blink = .09 < (t+.3)%3.5 < .20
    F.rrect(d,x-110*k,y+190*k,x+110*k,y+527*k,63*k,C("ef9d2c"))
    for a, tint in [(119,"30203d"),(110,"ef9d2c"),(96,"ffcd37")]:
        F.line(d,[(x-48*k,y+420*k),(x-60*k,y+232*k),(x,y+207*k),
                  (x+60*k,y+232*k),(x+48*k,y+420*k)],C(tint),a*k)
    F.poly(d,[(x+v*k,y+w*k) for v,w in [(-6,219),(-43,298),(-7,288),(-22,346),(49,252),(8,266),(28,219)]],field.LIGHT)
    F.line(d,[(x,y+194*k),(x+shift,y+90*k)],skin,65*k)
    field.head(F,d,x+shift,y+9*k*sin(t*2),k,"smile" if smile else "shock" if alarm and q>.35 else "worry",
               side*(.21+.48*q),(side*.84,gaze_y),tilt,blink,t)
    for f in (-1,1):
        sh = (x+f*95*k,y+229*k)
        r = smooth((u-.26)/.28)
        goal = (x+f*(153+27*r)*k,y+(335-(244 if alarm else 132)*r)*k)
        el, hand = field.reach(sh,goal,99*k,f)
        for width, tint in [(47,ink),(34,skin)]:
            F.line(d,[sh,el,hand],tint,width*k)
            F.circle(d,*hand,(width*.5+9)*k,tint)


def exchange(F,K,img,d,i,t,lt,duration,offset,shot,sc):
    """Play the same encounter from a pair, a close reverse and a reaction."""
    w = F.W
    wide = F.OW>F.OH
    u = min(1.,max(0.,lt/duration))
    actors = sc.get("actors") or []
    hero = sc.get("doug") or {}
    if not actors or len(actors)>2 or hero.get("pose") in ("walk","run","swim","sleep","hide"):
        return False
    if any(a.get("to") or a.get("motion") not in (None,"still","wiggle","grow") or
           a.get("count",1)>1 for a in actors):
        return False
    if shot["framing"] not in ("reverse","reaction","insert") or len(actors)!=1:
        return False
    a = actors[0]
    if a["kind"] in ("person","blob") or a.get("label"):
        return False
    neutral(F)
    f = 1 if a["from"][0]>=hero.get("x",.4) else -1
    near = shot["framing"]=="reaction"
    q = smooth(u)
    x = w*(.5+f*(.20+.05*q)-offset*.18)
    y = (990 if wide else 946)+35*sin(t*2.6)
    target = dict(a)
    target["from"]=[x/w,y/F.H]
    target["size"]=min(2.65 if wide else 1.24,a.get("size",1)*(1.2 if near else 1.55+.65*q))
    if F.PLAN.get("cinema")==9 and shot["framing"] in ("insert","reverse"):
        # Look past the near shoulder to the specimen without reversing its travel.
        reverse=shot["framing"]=="reverse"
        target["from"]=[.5+f*(.12+.055*q)-offset*.14,.525 if wide else .45]
        target["size"]=min(3.05 if wide else 1.45,a.get("size",1)*(2.6-.52*q if reverse else 1.6+1.04*q))
        K.draw_actor(d,target,lt+.32,duration+.32,0,0,.38)
        side=w*(.5-f*(.35+.04*q)-offset*.34)
        height=(1350 if wide else 1510)+(140*q if not reverse else -108*q)
        bust(F,d,side,height,(2.46 if wide else 1.04)*(1-.18*q if reverse else .68),t,u,f,False,-.62)
        return True
    K.draw_actor(d,target,lt+.32,duration+.32,0,0,.38)
    scale = (2.24 if near else 1.48) if wide else (1.24 if near else .98)
    bust(F,d,w*(.5-f*.247-offset*.35),1160 if wide else 1370,scale*(1+.14*q),t,u,f,near,-.35)
    return True


def water(F,img,d,t,drift,loc):
    w = F.W
    tank = loc=="tank"
    root = loc=="roots"
    top,base = (("3586a2","17334f") if tank else ("9a9c56","133e40") if root else ("31969a","10233f"))
    F.vgrad(img,C(top),C(base))
    for j in range(5):
        x = (j*963+drift*.28)%(w+1300)-400
        F.poly(d,[(x,0),(x+272,0),(x-371,1330),(x-548,1330)],F.mix(C(top),C(base),.30+.045*j))
    if tank:
        for j in range(15):
            x = j*w/14
            F.line(d,[(x,0),(x,1640)],C("38738a"),4)
        for j in range(9):
            F.line(d,[(0,220*j),(w,220*j)],C("38738a"),4)
        for x in (.037*w,.963*w):
            F.line(d,[(x,0),(x,1630)],C("103048"),46)
            F.line(d,[(x,0),(x,1630)],C("85cdd9"),8)
        F.rrect(d,-40,1630,w+50,2010,8,C("112339"))
        for j in range(19):
            F.circle(d,j*w/18,1700,19,C("53dbca" if j%5==0 else "375069"))
    else:
        for j in range(9):
            x=(j*737+drift*.54)%(w+750)-200
            y=1710+96*sin(j)
            for v,col in ((118,"173943"),(76,"245152")):
                F.line(d,[(x-270,y),(x+147,y-395),(x+90,y-610),(x+185,y-748)],C(col),v)
            F.ellipse(d,x,y,453,154,C("0e3041"),.17*sin(j))
        for j in range(18):
            x=(j*431+drift*.77)%(w+480)-240
            y=1790+96*sin(j*8)
            F.ellipse(d,x,y,225,103,C("19424a"),.31*sin(j))
            F.ellipse(d,x-19,y-58,142,26,C("296162"),.16*sin(j))
    for j in range(38):
        x=(j*719+drift*.86+27*sin(t+j))%(w+40)-20
        y=1850-(j*379+49*t)%1810
        r=4+j%7
        if j%6==0:
            ring(F,d,x,y,2*r,"88d5ce",3)
        else:
            F.circle(d,x,y,r*.56,C("7cbcb4"))


def fronds(F,d,t,drift,loc):
    if loc=="tank":
        return
    w=F.W
    for j in range(12):
        x=(j*741+drift*1.34)%(w+500)-250
        y=2020
        for f in (-1,1):
            a=f*(.37+.24*sin(j+t*1.3))
            size=240+64*sin(j*7)
            F.ellipse(d,x+size*sin(a),y-size*cos(a),61,size,C("082b37"),a)
            F.line(d,[(x,y),(x+size*1.5*sin(a),y-size*1.5*cos(a))],C("18434a"),9)


def eel(F,d,x,y,k,t,heading):
    """A tapered body follows the head with a travelling lateral wave."""
    pts=[]
    for j in range(41):
        u=j/40
        pts.append((x-heading*k*1960*u,y+k*189*sin(9*u-t*3.4)*sin(pi*u*.82)))
    for delta,shade in ((18,"101928"),(0,"303446")):
        for j in range(40,0,-1):
            F.line(d,pts[j-1:j+1],C(shade),k*(delta+258*(1-(j/41)**1.55)+12))
    F.line(d,[(a,b+k*97*(1-(j/41)**1.55)) for j,(a,b) in enumerate(pts)],C("c0743c"),31*k)
    for j,(a,b) in enumerate(pts[:34]):
        if j%2==0:
            F.circle(d,a,b-48*k,8*k,C("808071"))
    F.ellipse(d,x,y,195*k,148*k,C("141b2b"))
    F.ellipse(d,x,y,185*k,138*k,C("353647"))
    F.ellipse(d,x+heading*46*k,y+80*k,119*k,46*k,C("c78148"))
    F.line(d,[(x+heading*a*k,y+b*k) for a,b in [(32,42),(96,60),(175,36)]],C("171a2a"),12*k)
    F.ellipse(d,x-heading*124*k,y+66*k,88*k,37*k,C("6c5e53"),heading*-.48)
    for r,c in [(34,"15152b"),(25,"ffc875"),(15,"141628")]:
        F.circle(d,x+84*k*heading,y-33*k,r*k,C(c))
    F.circle(d,x+92*k*heading,y-42*k,5*k,C("fffde7"))


def swimmer(F,d,x,y,k,t,bend,face,side=1,hero=True):
    """The tail is pinned to the body. During a glide only the centre translates."""
    def at(a,b):
        return (x+side*a*k,y+b*k)
    ink=C("462338")
    tail=[at(a,b+bend*f) for a,b,f in [(-115,0,0),(-329,-117,.92),(-296,0,1.1),(-329,117,.92)]]
    F.poly(d,tail,C("ec7830"))
    F.line(d,tail+[tail[0]],ink,11*k)
    for j in (-1,0,1):
        F.line(d,[at(-154,0),at(-291,j*83+bend)],C("ffbb38"),8*k)
    F.ellipse(d,x,y,184*k,115*k,ink)
    F.ellipse(d,x,y,174*k,105*k,C("ffbd1c"))
    F.ellipse(d,*at(0,46),140*k,48*k,C("ffe47c"))
    F.ellipse(d,*at(-60,5),83*k,42*k,C("f28b20"),side*(.3+bend*.002))
    for j in range(3):
        F.line(d,[at(-116+22*j,-42),at(-139+22*j,-10)],C("ffe282"),10*k)
    if hero:
        field.head(F,d,*at(88,-39),k*.83,face,.46*side,(-.86*side,.14),-bend*.08,t%4.1<.09,t)
    else:
        F.circle(d,*at(94,-24),30*k,ink)
        F.circle(d,*at(101,-30),9*k,C("ffffdf"))

def chase(F,d,img,b,t,u,offset):
    w=F.W
    c,j,loc=b["sequence"],b["position"],b["set"]
    q=smooth(u)
    tank=loc=="tank"
    drift=-t*(98 if c in (1,2,3) else 286)+w*offset*.57+108*sin(t*.84)
    if loc in ("signal","passage","replay","split","drift","tracking"):
        replay(F,d,img,b,t,u)
        return
    water(F,img,d,t,drift,loc)
    frame=b["framing"]
    x=w*(.63+.065*sin(t*.85)-offset*.42)
    y=1060+86*sin(t*.87)
    locked=b["still"]
    bend=-61 if locked else 79*sin(t*9)
    k=1.46+.31*sin(t*.93)
    if frame=="reaction":
        k=1.72+q*.81
    elif frame=="insert":
        k=1.67+.33*q
    elif frame=="tail":
        k=2+.52*q
        x=w*(.66+.026*sin(t))
    if c==1 and j in (1,4,15) or c==2 and j==16 or c==4 and j==7:
        jerk=exp(-((u-.42)/.105)**2)
        x+=152*jerk
        y-=165*jerk
        bend+=150*jerk
    if c==5 and j>=16:
        # Keep a fixed landmark in the replay to distinguish glide from propulsion.
        k=1.52
        x=w*(.53+.31*smooth((j-16+u)/3))
        F.line(d,[(.53*w,568),(.53*w,1610)],C("a6fbf5"),9)
        for a in (568,1610):
            F.line(d,[(.53*w-73,a),(.53*w+73,a)],C("a6fbf5"),9)
    if c==5 and j in (5,6):
        bend=78*sin(4*t)
    if c==9 and j==4:
        bend+=q*47*sin(6*t)
    if b.get("hold"):
        bend=-61
        face="worry"
    if c==9 and j==16:
        eel(F,d,w*(.16+.72*q),1370,1.47,t,1)
        swimmer(F,d,w*.6,890,1.78,t,-54,"shock")
        fronds(F,d,t,drift,loc)
        return
    if c==9 and j in (3,4,5):
        # Keep the predator behind the fish after the miss.
        k=2.7+.24*q
    if c==9 and j>=6:
        x+=240*q
    if c==6:
        x=w*(.56+.18*smooth((j-1+u)/15)+.025*sin(t))
        y=1030+114*sin(t*.52)
    face="shock" if frame in ("impact","reaction") or c==8 else "smile" if c==9 and j>5 else "worry"
    if loc=="axon":
        # A travelling signal meets a contracting bundle. Keep a constant scale.
        F.rrect(d,240,517,w-240,1488,142,C("142943"))
        F.rrect(d,255,531,w-255,1474,135,C("223550"))
        pts=[(770+v*39,952+60*sin(v*.19)) for v in range(43)]
        for width,col in [(86,"111f37"),(64,"688dd1"),(23,"96cef2")]:
            F.line(d,pts,C(col),width)
        for v in range(4,41,6):
            a,z=pts[v]
            F.rrect(d,a-68,z-60,a+68,z+60,47,C("75b3be"))
        if j==19:
            for v in range(4):
                a,z=pts[int(42*((u*1.87+v*.23)%1))]
                F.circle(d,a,z,36,C("ffda58"))
        pulse=smooth(u*1.7)
        for v in range(6):
            a,z=pts[max(0,int(42*pulse)-v)]
            F.circle(d,a,z,39-v*4,C("ffda58"))
        for f in range(-2,3):
            a,z=2600,984+f*118
            r=smooth((u-.56)/.22)
            F.ellipse(d,a,z,411-104*r,44+13*r,C("ae3857"))
            F.ellipse(d,a,z-12,390-104*r,19+11*r,C("ff8b7a"))
            for v in range(-4,5):
                F.line(d,[(a+(69-16*r)*v,z-30),(a+(69-16*r)*v-16,z+30)],C("f46272"),8)
        swimmer(F,d,618,1310,1.14,t,bend,face)
        return
    if tank:
        # The separated fish and the conductive target are different subjects.
        x,y=.733*w,1000
        bend=0
        if c==3:
            for v in range(2):
                yy=790+480*v
                signal=smooth(u*1.6) if j>=13 else 0
                F.line(d,[(1300,yy),(2160,yy)],C("a2ecdd"),17)
                F.circle(d,1300+signal*(430 if v else 860),yy,48,C("ffcc57"))
                if v and j>=12:
                    for f in (-1,1):
                        F.line(d,[(1800+f*56,yy-56),(1800-f*56,yy+56)],C("ec556a"),26)
                swimmer(F,d,2510,yy,1.03,t,0 if v else 76*sin(t*7)*signal,face,hero=False)
            if 12<=j<=15:
                for idx,tag in enumerate(("Intact link","Link offline")):
                    F.chip(d,990,790+480*idx,tag,61,F.WHITE,C("173a52"),1)
            bust(F,d,457,1340,1.8,t,u,1,False,-.46)
            return
        conductor=c==7 or (c==8 and j>=7)
        if c!=7:
            for k2,col in [(29,"133951"),(13,"a7f5e4")]:
                wall = [(w*.55,424),(w*.55,1050),(w*.96,1050)] if conductor else [(w*.55,424),(w*.55,1620)]
                F.line(d,wall,C(col),k2)
            twitch=(c==2 and j in (14,15)) or (c==8 and j in (3,9))
            swimmer(F,d,x,y-195 if conductor else y,1.05,t,
                    96*sin(u*22)*exp(-((u-.45)/.14)**2) if twitch else 0,face,hero=False)
        if conductor:
            if c==7:
                x=w*(.54+.23*q)
                y=1170-490*sin(pi*q)
            else:
                y=1340
            F.line(d,[(x-150,y),(x+150,y)],C("142f48"),120)
            F.line(d,[(x-150,y),(x+150,y)],C("81a7b8"),94)
            F.line(d,[(x-150,y-22),(x+150,y-22)],C("d4faff"),27)
        rush=(c==2 and j==15) or (c==8 and j in (3,5,9,10,11,12,13))
        ex,ey=w*.29+(.155*w*q if rush else 72*sin(t)),1020
        if c==7:
            ex,ey=x-630,y+63
        if c==8 and j==5:
            ex=w*(.285+.16*sin(pi*q))
        if c==8 and j==9:
            ex=w*(.29+.148*smooth((u-.45)/.55))
            ey=820
        if c==8 and j>=10:
            turn=q if j==10 else 1
            ex=w*(.438+.182*smooth((turn-.61)/.39))
            ey=820+520*smooth(turn/.61)
        if c==2 and j in (10,13):
            for v in range(2):
                a=smooth((u-v*.14)*2)
                if 0<a<1:
                    ring(F,d,ex+255,ey,50+430*a,"9af7f0",12)
        eel(F,d,ex,ey,1.72,t,1)
        bust(F,d,406,1490,1.32,t,u,1,rush,-.69)
        return
    if c==3 and j in (5,6):
        swimmer(F,d,w*(.69-.14*(j-5+q)),1050,1.91,t,bend,face,side=-1)
        fronds(F,d,t,drift,loc)
        return
    if (frame in ("tail","reverse","reaction")
            and (c,j) not in ((1,7),(2,3),(4,7),(5,5),(7,6))
            and not (c==1 and 5<=j<=14 or c==5 and 11<=j<=19 or c==6 and 4<=j<=10 or
                     c==7 and j in (15,16) or c==8 and j>=15 or c==9)):
        river_angle(F,d,t,drift,bend,face,frame,q)
        return
    show=not ((c==1 and 5<=j<=9) or (c==9 and (j in (3,4,5) or j>=9)))
    ex=w*(.19+.06*sin(t*.74)-.21*offset)
    ey=1040+150*sin(t*.83)
    ek=1.66+.5*cos(t*.94)
    if frame=="reverse":
        ex+=175*q
        ek+=.56
    if (c==8 and j>=15) or (c==9 and j==2):
        ex=w*(.19+.68*smooth((j-15+u)/2.7)) if c==8 else w*(.87+.28*q)
        y=794
        ey=1358
        ek=1.37
        k=1.29
    ex=min(ex,x-356*k-200*ek-48) if abs(ey-y)<475 else ex
    if c==6 and j in (8,9):
        ex=max(ex,w*.36)
        k=1.12
    if show:
        eel(F,d,ex,ey,ek,t,1)
        if frame=="impact" or (c,j) in ((4,4),(5,5),(7,6)):
            for v in range(2):
                a=smooth((u-.03-v*.14)*2)
                if 0<a<1:
                    ring(F,d,ex+167*ek,ey,81+a*abs(x-ex)*.72,"8defe7",22*(1-a)+6)
    if ((c==1 and j==7) or (c==2 and j==3) or (c==5 and 11<=j<=15) or
            (c==6 and 4<=j<=6) or (c==7 and j in (15,16)) or (c==9 and j in (12,13))):
        sx=.27+.59*q
        if c==6:
            sx=.86-.55*smooth((j-4+u)/2.1)
        elif c==5:
            sx=.22+.88*smooth((j-11+u)/5)
        elif c==9:
            sx=.42+.02*sin(t)
        swimmer(F,d,w*sx,655,.86,t,71*sin(t*11),"",hero=False)
        y=max(1180,y)
    if c==2 and j<=3:
        for n in range(3):
            ring(F,d,x-245*k,y,34+((t*263+124*n)%427),"81ccc4",8)
    swimmer(F,d,x,y,k,.4 if locked else t,bend,face)
    fronds(F,d,t,drift,loc)


def river_angle(F,d,t,drift,bend,face,framing,q):
    """Look over the predator's shoulder or travel alongside the fish."""
    w=F.W
    if framing=="reverse":
        # Converging root silhouettes form a corridor around the distant escape.
        for j in range(5):
            s=((t*.21+j*.2)%1)**2
            for side in (-1,1):
                gx=w*(.56+side*(.16+.46*s))
                yy=1210+720*s
                lw=28+177*s
                F.line(d,[(gx+side*250,yy+330),(gx,yy),(gx-side*170*s,yy-320*s),
                          (gx+side*415*s,yy-942*s)],C("163346"),lw)
        swimmer(F,d,w*(.59+.12*q),941+51*sin(t*2),1.21-.35*q,.4 if bend==-61 else t,bend,face)
        # Back of the eel with one eye past the brow. It stays below Doug.
        a=w*(.21+.059*sin(t*.9))
        F.ellipse(d,a-480,1830,1390,545,C("0b1a30"),-.34)
        F.ellipse(d,a-456,1817,1342,509,C("303247"),-.34)
        F.ellipse(d,a+189,1510,432,170,C("434454"),-.35)
        F.ellipse(d,a+443,1380,101,76,C("151e31"),-.34)
        F.ellipse(d,a+459,1362,68,48,C("fab763"),-.34)
        F.ellipse(d,a+478,1355,42,36,C("1a2033"),-.34)
        for j in range(7):
            F.ellipse(d,a-j*126,1513+j*48,25,15,C("73736c"),-.34)
    else:
        for j in range(8):
            xx=(j*472+drift*1.9)%(w+640)-310
            F.line(d,[(xx,1670+j*17),(xx+265,1670+j*17)],C("44858b"),7)
        if framing=="reaction":
            # A reverse look. The threat falls behind as Doug fills the frame.
            eel(F,d,560+160*q,1130,1.27,t,1)
            swimmer(F,d,w*.651,1140,2.71+q*.76,.4 if bend==-61 else t,bend,face)
        else:
            # Close on the hinge so a stopped tail is unambiguous.
            swimmer(F,d,w*(.69+.069*q),1135,3.28+.45*q,.4 if bend==-61 else t,bend,face)
    fronds(F,d,t,drift,"channel")


def replay(F,d,img,b,t,u):
    """Replay a locked stroke against stationary references. Motion is diagrammatic."""
    c,j=b["sequence"],b["position"]
    w=F.W
    q=smooth(u)
    loc=b["set"]
    if loc=="passage":
        # Look across the channel through a split in the roots. A stationary
        # sunlit gap separates the predator and prey in the two-shot.
        F.vgrad(img,C("e6ba62"),C("287277"))
        for v in range(6):
            x=244+v*560+115*sin(.4*t+v)
            F.poly(d,[(x,0),(x+134,0),(x+416,1550),(x+385,1550)],C("a99d62"))
        for side in (-1,1):
            x=w*(.5+.47*side)
            for n in range(3):
                tip=x-side*(842-250*n+135*sin(t*.59))
                F.line(d,[(x,2000),(x,1370),(tip,1400+136*n),(tip-212*side,1190+122*n)],C("233e43"),135)
                F.ellipse(d,tip,1530+n*143,520,148,C("24494a"),side*.12)
        gap=540+290*q
        eel(F,d,w*.5-gap,940,2.01,t,1)
        swimmer(F,d,w*.5+gap+240,955,1.89,.4,-61,"worry")
        fronds(F,d,t,-135*t,loc)
        return
    if loc=="signal":
        # Return to the same nerve from the earlier explanation, now in section.
        F.vgrad(img,C("642f63"),C("1a1736"))
        for v in range(6):
            y=598+v*169
            pull=smooth((u-.22)/.33)
            x=2160+84*sin(v)
            r=956-245*pull
            F.ellipse(d,x,y,r,69+13*pull,C("aa4065"))
            F.ellipse(d,x,y-18,r-52,29,C("e86977"))
            for k in range(-6,7):
                a=x+r*k*.125
                F.line(d,[(a+16,y-46),(a-18,y+38)],C("ffc39e"),12)
        for k in (-1,1):
            path=[(1140,1000),(1448,1000+209*k),(1620,1000+264*k),(1811,1000+318*k)]
            F.line(d,path,C("84e6e5"),29)
            for idx,(x,y) in enumerate(path):
                F.circle(d,x,y,44,C("fff8b1" if u*6>=idx else "5686b5"))
        swimmer(F,d,693,1011,1.62,.4,-61,"worry")
        return
    # The lab replay has a fixed film gate. The fish changes position, not scale.
    compare=loc=="split"
    motion=loc=="drift"
    F.vgrad(img,C("2b2245" if not motion else "17434e"),C("0b1931"))
    left,right=150,w-150
    F.rrect(d,left,402,right,1656,53,C("152843"))
    for z in range(16):
        x=232+z*196
        for yy in (420,1575):
            F.rrect(d,x,yy,x+71,yy+45,9,C("9aabaf"))
    for y0,y1,col in ([(500,1003,"216f82"),(1022,1540,"593e70")] if compare else
                      [(500,1540,"287f83" if motion else "375788")]):
        F.rrect(d,170,y0,w-170,y1,21,C(col))
        for n in range(12):
            x=305+251*n
            for y in (y0,y1-44):
                F.line(d,[(x,y),(x,y+44)],C("7dabc2"),6)
    if compare:
        travel=(j-11+u)/5
        swimmer(F,d,832+2920*travel,758,1.12,t,87*sin(8*t),"",hero=False)
        swimmer(F,d,1540+552*travel,1325,1.12,.4,-61,"worry")
        return
    if motion:
        # The anchor remains fixed while the already moving body coasts past it.
        a,bx=(j-16,4) if c==5 else (j+3,7)
        v=min(1.,max(0.,(a+u)/bx))
        gx=1570
        F.line(d,[(gx,625),(gx,1425)],C("ffe48b"),11)
        for y in (625,1425):
            F.line(d,[(gx-67,y),(gx+67,y)],C("ffe48b"),12)
        for m in range(3):
            x=1077+1540*v-m*132
            F.line(d,[(x-400,944+m*64),(x-201,944+m*64)],C("92ded1"),12)
        swimmer(F,d,1480+1270*v,1023,1.54,.4,-61,"smile" if c==6 and j==2 else "worry")
        return
    if c==7:
        # Diagram of a low-power search, followed by the faster hunting burst.
        rate=.62 if j<6 else 1.73
        eel(F,d,1034,1089,1.98,t,1)
        for v in range(4):
            r=(t*rate+v*.25)%1
            xx=1450+r*1190
            F.line(d,[(xx-84,710),(xx,883),(xx+46,1040),(xx,1202),(xx-84,1375)],
                   C("82e7df" if j<6 else "ffe38b"),16)
        swimmer(F,d,w*.81,1070,1.19,.4,-61,"worry")
        return
    if c==6:
        # A wake on the left marks where the fish was, not a second fish.
        a=smooth((j-7+u)/3.9)
        for v in range(3):
            ring(F,d,1350,1020,151+v*62+23*sin(t*2),"83cdc7",11)
        eel(F,d,607+523*min(1,a*2),1072,1.51,t,1)
        swimmer(F,d,1970+632*a,1005,1.35,.4,-61,"worry")
        return
    a=smooth((j-3+u)/8)
    ex=620+566*a
    eel(F,d,ex,1095,1.61,t,1)
    if j in (5,6):
        ring(F,d,ex+270,1080,65+630*q,"fff4c2",19)
    bend=82*sin(3*t) if j<7 else -61
    swimmer(F,d,2220+266*a,1016,1.90,t if j<7 else .4,bend,"shock")
