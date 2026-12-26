import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cover.py'),encoding='utf-8').read())
rng=random.Random(7)
for k,c in dict(green_wool='546d1b',gray_wool='3f4448',brown_wool='724728',white_wool='e9ecec',black_wool='1d1c21',blue_wool='35399d',gray_terracotta='3a2a24',blue_terracotta='4a3c5b',purple_terracotta='764656',cyan_terracotta='575b5b',orange_terracotta='a25426',red_terracotta='8f3d2f',green_terracotta='4c532a',brown_terracotta='4d3324',white_terracotta='d1b2a1',packed_mud='8e6a4f').items(): C.setdefault(k,c)
X0,X1,Z0,Z1=-23,23,-13,12
def tint(c,k): C['_']='%02x%02x%02x'%tuple(np.clip(hexc(c)*k,0,255).astype(int)); return '_'
STRATA=['a5583a','a5583a','b8744c','c9a184','a5583a','9a5038','b8744c','d3b79d','a5583a','8a4a38','b8744c','c39a5c','a5583a','9a5038']
def wob(x,z): return .55*math.sin(x*1.3+z*.7)+.45*math.sin(z*1.7-x*.6)
def lz(x): return 8.3+.8*math.sin(x*.28)      # 前面那條，商隊從左邊走進來
def rx(z): return -6.2+(0 if z<-7 else (z+7)*.42+1.0*math.sin((z+7)*.33))      # 從拱門走出來的路
def rock(x,z):
    h=0
    d=math.hypot((x+17.5)/8.6,(z+10.5)/6.4)+.10*wob(x,z)
    if d<1: h=max(h,11 if d<.50 else 8 if d<.74 else 4)
    d=math.hypot((x-1.6)/4.6,(z+10.8)/4.4)+.09*wob(x,z)
    if d<1: h=max(h,8 if d<.66 else 4)
    for cx,cz,r,t in((-22,-1.6,2.0,3),):
        d=math.hypot(x-cx,z-cz)/r+.12*wob(x,z)
        if d<1: h=max(h,t if d<.6 else t-1)
    return h
POND=(-14.2,1.6,4.6,2.6)
def pond(x,z): return math.hypot((x-POND[0])/POND[2],(z-POND[1])/POND[3])+.07*wob(x,z)
def road(x,z): return abs(x-rx(z))<1.35 and z<8 or abs(z-lz(x))<1.35 and x<1.5
def green(x,z): return x-z*.12>-2.6+1.3*math.sin(z*.8)
def dune(x,z): return max(0,2.6*(1-math.hypot((x-11.5)/8.5,(z+10.5)/4.2)))
def hgt(x,z):
    r=rock(x,z)
    if r and not road(x,z): return r
    if road(x,z): return 0
    return int(round(dune(x,z)-.15))
def on(x,z): return hgt(math.floor(x)+.5,math.floor(z)+.5)-(.08 if road(math.floor(x)+.5,math.floor(z)+.5) else 0)
for x in range(X0,X1):
    for z in range(Z0,Z1):
        X,Z=x+.5,z+.5; h=hgt(X,Z); r=rock(X,Z) and not road(X,Z); edge=x in(X0,X1-1) or z in(Z0,Z1-1); k=1+.03*((x*7+z*13)%5-2); p=pond(X,Z)
        if r:
            low=min(hgt(a+.5,b+.5) for a,b in((x+1,z),(x-1,z),(x,z+1),(x,z-1)))
            for y in range(-2 if edge else max(-1,low-1),h): box(tint('8f5a3f' if y<0 else STRATA[y%14],k),(X,y+.5,Z),(1,1,1))
            if edge: continue
            box(tint('8f5a3f',k),(X,-1.5,Z),(1,1,1)); continue
        c='b28a5c' if road(X,Z) else 'd9c697'
        if green(X,Z): c='path' if road(X,Z) else 'grass'
        if 1<=p<1.22: c='8a9a55'
        if p<1:
            deep=1.05 if p<.7 else .6; box(tint('bfa97c',k),(X,-deep-.5,Z),(1,1,1)); box('4f8d96',(X,-.3,Z),(1,.02,1),alpha=.55,cast=False,only=(3,2)) ; continue
        y=h-(.08 if road(X,Z) else 0); box(tint(c,k),(X,y-.5,Z),(1,1,1))
        if edge or h>0: box(tint(('dirt' if green(X,Z) else 'b98f5e') if edge else c,1+.03*((x*5+z*11)%5-2)),(X,(y-1-2)/2,Z),(1,y-1+2,1))
# 天然石拱
for x in range(-11,1):
    for z in range(-12,-8):
        t=(x+5.5)/5.5; top=7+(1 if abs(t)<.75 and z in(-11,-10) else 0); bot=2.6+3.6*(1-t*t)
        for y in range(int(round(bot)),top): box(tint(STRATA[y%14],1+.03*((x*7+z*13)%5-2)),(x+.5,y+.5,z+.5),(1,1,1))
def P(n,x,z,yaw,s=1.2,var=None,dy=0): part(n,(x,on(x,z)+dy,z),yaw,var,s)
S0=dict(legR=0,legL=0,bob=2); sit=dict(legR=-85,legL=-85,bob=0)
def man(x,z,yaw,cloth,cape,skin='white_terracotta',pose=S0,s=1.25,dy=0,kind='walker',t=0): model(kind,(x,on(x,z)+dy,z),yaw,s,t=t,pick=dict(cloth=cloth,cape=cape,skin=skin,pants='brown_terracotta'),pose=pose)
def palm(x,z,s,lean,yaw=0):
    y=on(x,z); a=math.radians(yaw); px,pz=x,z
    for i in range(7):
        px=x+lean*(i/6)**2*math.cos(a); pz=z+lean*(i/6)**2*math.sin(a); box(tint('8d6b45',1+.06*(i%2)),(px,y+(i+.5)*.72*s,pz),(.5*s,.76*s,.5*s),(0,yaw,0))
    y+=5.05*s
    for i in range(7):
        b=yaw+i*51.4; c=math.radians(b); u=np.array([math.sin(c),0,math.cos(c)])
        for j,(d,dy,l,pt) in enumerate(((.75,.12,1.5,6),(2.0,-.22,1.3,30),(2.95,-.95,1.1,55))): box(tint('66803a',1.05-.07*j+.05*(i%2)),np.array([px,y+dy*s,pz])+u*d*s,(.62*s-.1*j,.16*s,l*s),(pt,b,0))
    for i in range(3): box('6d4a2c',(px+.3*math.cos(i*2.1),y-.35*s,pz+.3*math.sin(i*2.1)),(.34*s,)*3)
def acacia(x,z,s):
    y=on(x,z); box('6b625a',(x,y+1.4*s,z),(.6*s,2.8*s,.6*s)); box('6b625a',(x+.7*s,y+3.2*s,z),(.5*s,1.7*s,.5*s),(0,0,-38)); box('6b625a',(x-.6*s,y+3.0*s,z+.2),(.45*s,1.2*s,.45*s),(0,0,38))
    for dx,dy,dz,a,b,k in((1.3,4.1,0,4.6,4.0,1),(1.2,4.75,.1,2.8,2.5,1.1),(-1.6,3.7,.4,2.9,2.6,.93)): box(tint('7a8340',k),(x+dx*s,y+dy*s,z+dz*s),(a*s,.7*s,b*s))
def tree(x,z,s,leaf):
    y=on(x,z); H=3.0*s; box('oak_log',(x,y+H/2,z),(.62*s,H,.62*s))
    for dx,dy,dz,a,b,c,k in((0,0,0,4,1.6,3.6,1),(.6,1.2,-.3,3,1.4,2.8,1.07),(-1.1,.5,.7,2.2,1.4,2,.95),(1.5,-.3,.6,1.8,1.2,1.8,.93),(.2,2.2,0,1.6,.9,1.5,1.12)): box(tint(leaf,k),(x+dx*s,y+H+.5*s+dy*s,z+dz*s),(a*s,b*s,c*s))
def cactus(x,z,h):
    y=on(x,z); box('56743a',(x,y+h/2,z),(.62,h,.62)); box('56743a',(x+.62,y+h*.55,z),(.7,.36,.36)); box('56743a',(x+.85,y+h*.55+.4,z),(.36,.9,.36))
def camel(x,z,yaw,rug='9a4a38',s=1.2):
    M=mat4(rot(0,yaw,0)*s,(x,on(x,z),z))
    for c,(ax,ay,az),(w,h,l) in(('c79a5e',(0,1.65,0),(.85,.8,1.75)),('c79a5e',(0,2.25,-.38),(.5,.5,.5)),('c79a5e',(0,2.25,.42),(.5,.5,.5)),(rug,(0,1.98,.02),(.95,.3,1.0)),('e0cfa8',(0,2.0,.02),(.97,.1,.7)),('8a5a36',(.62,1.65,0),(.4,.6,.75)),('8a5a36',(-.62,1.65,0),(.4,.6,.75)),
        ('c79a5e',(0,1.95,1.1),(.42,.5,.7)),('c79a5e',(0,2.5,1.4),(.38,1.0,.38)),('d1a86c',(0,3.0,1.62),(.44,.44,.85)),('7a5230',(.16,3.32,1.35),(.1,.2,.1)),('7a5230',(-.16,3.32,1.35),(.1,.2,.1)),('b08650',(.28,.62,.68),(.22,1.3,.22)),('b08650',(-.28,.62,.55),(.22,1.3,.22)),('b08650',(.28,.62,-.55),(.22,1.3,.22)),('b08650',(-.28,.62,-.7),(.22,1.3,.22)),('7a5230',(0,1.5,-.95),(.12,.7,.12))):
        q=(cube*np.array([w,h,l])+np.array([ax,ay,az]))@M[:3,:3].T+M[:3,3]; solid(q,c)
def v(cl,**k): return dict(R.VAR,cloth=cl,**k)
# 商隊：從石拱走出來，一路走到營地
def lane(x): return x,lz(x),90-math.degrees(math.atan2(lz(x+.4)-lz(x-.4),.8))
def walk(x,f): f(*lane(x))
walk(-1.6,lambda x,z,a:man(x,z,a,'red_terracotta','brown_wool',kind='walker_lamp',pose=None,t=6))
walk(-4.6,lambda x,z,a:camel(x,z,a))
walk(-8.2,lambda x,z,a:camel(x,z,a,'5c6a45',1.1))
walk(-11.0,lambda x,z,a:man(x,z,a,'blue_terracotta','gray_wool','packed_mud',kind='walker_pack',pose=None,t=11))
walk(-13.6,lambda x,z,a:model('llama_pack',(x,on(x,z),z),a,1.3,t=5,pick=dict(fur='smooth_sandstone',rug='green_terracotta')))
walk(-16.4,lambda x,z,a:model('llama_pack',(x,on(x,z),z),a,1.2,t=9,pick=dict(fur='brown_wool',rug='blue_terracotta')))
walk(-19.2,lambda x,z,a:man(x,z,a,'gray_terracotta','gray_wool','gray_concrete',pose=None,t=3))
P('wagon_cover',-5.7,-7.2,8,1.25,v('white_terracotta')); man(-4.0,-3.6,20,'gray_terracotta','gray_wool','gray_concrete',pose=None,t=4)
# 營地
P('tea_stall',2.4,-1.2,-6,1.4,v('red_terracotta')); man(2.2,-2.0,0,'cyan_terracotta','white_wool'); man(3.3,1.6,190,'purple_terracotta','brown_wool','packed_mud')
P('tent_a',7.6,-5.0,-24,1.5,v('brown_terracotta')); P('tent_a',13.0,-5.4,22,1.6,v('green_terracotta')); P('tent_cone',18.6,-3.4,30,1.45,v('light_blue_terracotta'))
P('wagon_vardo',18.6,4.2,-52,1.5,v('purple_terracotta')); P('supplies',21.2,.9,40,1.25)
P('fire_spit',10.6,3.0,14,1.5)
box(tint('6d4a2c',1),(10.4,.22,5.6),(2.8,.44,.55),(0,-6,0)); box(tint('6d4a2c',1),(13.6,.22,2.8),(.55,.44,2.6),(0,8,0)); box(tint('6d4a2c',1),(7.6,.22,2.4),(.55,.44,2.4),(0,-14,0))
man(9.8,5.6,178,'cyan_terracotta','brown_wool','packed_mud',sit,dy=-.42); man(11.1,5.5,185,'red_terracotta','white_wool',pose=sit,dy=-.42); man(13.5,2.6,270,'green_terracotta','gray_wool',pose=sit,dy=-.42)
man(9.0,.2,40,'blue_terracotta','brown_wool'); model('musician',(7.4,0,3.9),110,1.25,pick=dict(cloth='green_terracotta',skin='white_terracotta',pants='brown_terracotta')); model('dog',(7.4,0,6.6),75,1.35,t=3,pick=dict(fur='smooth_sandstone'))
P('rug',14.6,8.6,12,1.7,v('cyan_terracotta'))
for i,(n,x,z) in enumerate((('cargo_melon',13.6,8.2),('cargo_pots',15.6,8.0),('cargo_books',14.2,9.6),('cargo_sack',16.1,9.3))): P(n,x,z,20+i*35,1.0,None,.1)
man(16.9,7.4,235,'purple_terracotta','green_wool'); man(12.2,9.4,80,'brown_terracotta','brown_wool')
P('cage_small',19.6,8.8,20,1.15); P('loot_nest',5.0,9.4,10,1.3); P('lamp_post',2.6,5.6,20,1.35); P('lamp_post',16.2,2.0,-30,1.35)
for x,z,a in((21.4,7.2,60),(5.6,-1.2,170)): man(x,z,a,'gray_terracotta','gray_wool','gray_concrete')
# 崖上有人在看
for x,z,a in((-13.4,-8.4,60),(-14.9,-7.9,50)): man(x,z,a,'black_wool','brown_wool','black_wool')
# 綠洲
palm(-19.2,.6,1.15,1.4,30); palm(-9.4,1.2,.95,-1.1,20); palm(-17.6,-2.0,.85,1.0,-40)
for i in range(11):
    a=i*.571+.2; x,z=POND[0]+POND[2]*1.02*math.cos(a),POND[1]+POND[3]*1.04*math.sin(a)
    for j in range(3): box(tint('7f9a4a',1+.08*j),(x+.22*j-.2,on(x,z)+.4+.12*j,z+.15*((j*7)%3-1)),(.12,.9+.2*j,.12))
tree(20.6,-9.6,1.05,'5b7a3c'); tree(13.6,-11.2,.95,'4f7038'); tree(8.0,-10.8,.75,'5b7a3c')
cactus(-20.9,5.4,1.7); cactus(-10.4,-3.0,1.9); cactus(-20.6,11.0,1.2)
for i in range(46):
    x,z=rng.uniform(X0+1,X1-1),rng.uniform(Z0+1,Z1-1)
    if road(x,z) or rock(x,z) or pond(x,z)<1.25: continue
    y=on(x,z)
    if green(x,z): box(tint('5f8a3e',rng.uniform(.9,1.15)),(x,y+.25,z),(.14,.5,.14)); box(rng.choice(['d9d6c6','c9b24a','5f8a3e','a7503f']),(x,y+.5,z),(.26,.2,.26))
    elif i%3==0: box(tint('8a6a45',1),(x,y+.22,z),(.1,.44,.1),(0,0,14)); box(tint('8a6a45',1),(x+.14,y+.3,z),(.3,.08,.08),(0,20,30))
    elif i%3==1: box(tint('b7a57c',1),(x,y+.12,z),(.5,.24,.4),(0,i*17,0))
draw(sys.argv[1],1600,960,(-.2,3.3,0),54,yaw=-24,pitch=22,ss=int(sys.argv[2]),sun=(-.45,1,.3))
