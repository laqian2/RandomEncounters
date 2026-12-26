import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cover.py'),encoding='utf-8').read())
rng=random.Random(9)
X0,X1,Z0,Z1=-21,21,-12,12; BED=-6.4
def shore(x,z): return x-(-9.5+2.2*math.sin(z*.28+1)+(-z*.22))   # <0 是岸
def land(x,z):
    d=-shore(x,z)
    return 0 if d<1.2 else min(3,int((d-1.2)/3.2)+1) if z<-3 else (0 if d<4 else 1)
def tint(c,k): C['_']='%02x%02x%02x'%tuple(np.clip(hexc(c)*k,0,255).astype(int)); return '_'
for x in range(X0,X1):
    for z in range(Z0,Z1):
        k=1+.03*((x*7+z*13)%5-2); s=shore(x+.5,z+.5)
        if s<0:
            h=land(x+.5,z+.5); c='sand' if s>-1.9 else 'grass'; box(tint(c,k),(x+.5,h-.5+.12,z+.5),(1,1,1)); top=h-.88
            box(tint('dirt' if c=='grass' else 'cbbf93',k),(x+.5,(top+BED-1)/2,z+.5),(1,top-BED+1,1))
        else:
            y=max(BED+.6*((math.sin(x*.5)+math.cos(z*.6+x*.2))>.7),-.6-s*.95); y=round(y*2)/2
            box(tint('cdbf90',k*.96),(x+.5,(y+BED-1)/2,z+.5),(1,y-BED+1,1),cast=False)
            if rng.random()<.075 and y<-3:
                hh=rng.uniform(1.2,3.4)
                for i in range(int(hh/.5)): box('4f7a42',(x+.5+.12*(i%2),y+.25+i*.5,z+.5),(.28,.5,.12),(0,40*i,0))
            elif rng.random()<.022 and y<-2.5: box(rng.choice(['b0605f','c08a55','8a6a9a']),(x+.5,y+.3,z+.5),(.7,.6,.7),(0,30,0))
# 水：上面和切開的兩面
W0=-14
def water():
    for x in range(X0,X1):
        for z in range(Z0,Z1):
            if shore(x+.5,z+.5)<0: continue
            k=1+.025*((x*5+z*11)%5-2); q=np.array([[x,-.12,z],[x+1,-.12,z],[x+1,-.12,z+1],[x,-.12,z+1]],float); F.append((q,np.array([0,1.,0]),hexc('5f86a3')*k,False,False,.5))
            if z==Z1-1: F.append((np.array([[x,BED,z+1.04],[x+1,BED,z+1.04],[x+1,-.12,z+1.04],[x,-.12,z+1.04]],float),np.array([0,0,1.]),hexc('6e97b2'),False,False,.34))
            if x==X1-1: F.append((np.array([[x+1.04,BED,z],[x+1.04,BED,z+1],[x+1.04,-.12,z+1],[x+1.04,-.12,z]],float),np.array([1.,0,0]),hexc('5a809b'),False,False,.42))
water()
# 棧橋
def pier(x0,x1,z,w):
    n=int((x1-x0)/.62)
    for i in range(n): box(rng.choice(['725430','6a4d2c','7a5b35']),(x0+.31+i*.62,1.0,z),(.56,.16,w))
    for x in np.arange(x0+.4,x1,3.4):
        for s in(-1,1): box('spruce_log',(x,-2.0,z+s*(w/2-.1)),(.34,6.6,.34))
pier(-12.5,6.4,1.2,2.6)
for i in range(9): box('725430',(5.1,1.0,2.7+i*.0+(.31+i*.5)),(2.6,.16,.46))
for x in(4.1,6.1): box('spruce_log',(x,-2,6.9),(.34,6.6,.34))
def lamp(x,y,z):
    box('spruce_log',(x,y+1.25,z),(.16,2.5,.16)); box('spruce_log',(x+.3,y+2.45,z),(.7,.13,.13)); box('ochre_froglight',(x+.55,y+2.05,z),(.34,.42,.34),glow=True); LAMPS.append((np.array([x+.55,y+1.8,z]),7.5,1.0)); box('3a3f4a',(x+.55,y+2.3,z),(.4,.1,.4))
lamp(5.9,1.05,.25); lamp(-3.5,1.05,.2); lamp(-11.8,.2,3.4)
still=dict(legR=0,legL=0,bob=4)
# 釣魚的人坐在盡頭，竿子拉彎
box('barrel',(5.3,1.38,6.35),(.62,.62,.62)); ang=dict(legR=-88,legL=-88,bob=-4)
model('walker',(5.3,.72,6.5),62,1.25,pick=dict(cloth='yellow_terracotta',cape='yellow_terracotta',skin='white_terracotta',pants='gray_terracotta'),pose=ang)
p=np.array([6.0,2.15,6.8]); d=np.array([.62,.55,.12]); pts=[p]
for i in range(8): p=p+d*.62; d=d+np.array([.03,-.085,0]); pts.append(p)
def stick(a,b,w,c):
    v=b-a; L=np.linalg.norm(v); yaw=math.degrees(math.atan2(-v[2],v[0])); pit=math.degrees(math.asin(v[1]/L)); r=rot(0,yaw,0)@rot(0,0,pit); solid(cube*np.array([L+.03,w,w])@r.T+(a+b)/2,c)
for a,b in zip(pts,pts[1:]): stick(a,b,.1,'8a6a3a')
bob=np.array([13.4,-.05,7.6])
def curve(a,b,sag,n=16):
    q=[a+(b-a)*t-np.array([0,sag*4*t*(1-t),0]) for t in np.linspace(0,1,n)]
    for u,v in zip(q,q[1:]): stick(u,v,.045,'e6e8ea')
curve(pts[-1],bob+[0,.2,0],.5)
box('c0392b',bob+[0,.12,0],(.34,.2,.34)); box('e9ecec',bob+[0,-.06,0],(.34,.18,.34))
# 水面一圈光
for i in range(26):
    a=i*2*math.pi/26; box('ochre_froglight',bob+[math.cos(a)*1.9,-.02,math.sin(a)*1.9],(.3,.06,.16),(0,-math.degrees(a)+90,0),glow=True)
for r,n in((1.1,7),(2.7,11)):
    for i in range(n): a=i*2*math.pi/n+r; box('dfe9ee',bob+[math.cos(a)*r,-.02,math.sin(a)*r],(.14,.1,.14))
# 水底下的大魚，抬頭看著浮標
def fish(at,yaw,pitch,s,body,belly,fin,eye=True):
    M=mat4(rot(0,yaw,0)@rot(pitch,0,0)*s,np.array(at,float))
    def b(c,p,z,t=(0,0,0),kite=False):
        P=cube.copy(); z=np.array(z,float)
        if kite: P=P@rot(0,45,0).T; z=z*np.array([.70711,1,.70711])
        P=P*z@rot(*t).T+np.array(p,float); solid(P@M[:3,:3].T+M[:3,3],c,cast=False)
    b(body,(0,0,0),(1.7,2.3,3.4)); b(body,(0,.05,2),(1.5,1.9,1.4)); b(body,(0,-.05,2.9),(1.2,1.35,.9)); b(body,(0,.05,-2.2),(1.3,1.7,1.6)); b(body,(0,.05,-3.3),(.85,1.1,1.2)); b(body,(0,.05,-4.1),(.5,.7,1))
    b(belly,(0,-.95,.7),(1.4,.7,4.2)); b(belly,(0,-.62,2.9),(1.02,.4,.8)); b('2a2f38',(0,-.28,3.1),(1.24,.07,.6))
    b(fin,(0,.6,-5.2),(.16,2.1,1.1),(35,0,0)); b(fin,(0,-.45,-5.2),(.16,1.9,1.1),(-35,0,0)); b(fin,(0,1.45,-.1),(.16,1,2.4),(-8,0,0))
    for k in(-1,1):
        b(fin,(k*1.15,-.5,1.1),(1.3,.14,.9),(0,k*25,-k*28))
        if eye: b('f2e7b8',(k*.77,.3,2.35),(.06,.36,.36)); b('14161b',(k*.8,.3,2.38),(.06,.24,.24))
fish((11.3,-3.75,8.0),70,-20,1.2,'7f9ac0','c9d6e6','93acd0')
for x,y,z,w,c in((1.5,-3.2,9.6,75,'d08a4e'),(.2,-3.9,8.6,80,'d08a4e'),(-1,-3.0,10.4,70,'d08a4e'),(17.5,-5.2,4,-60,'9a86b8'),(18.6,-2.6,9.8,-100,'c97f8c')): fish((x,y,z),w,0,.2,c,'e4d9c4',c)
# 一頭很大的牛
def cow(at,yaw,s):
    M=mat4(rot(0,yaw,0)*s,np.array(at,float))
    def b(c,p,z): solid((cube*np.array(z)+np.array(p,float))@M[:3,:3].T+M[:3,3],c)
    B='5a4436'; Wt='d9d5cc'
    b(B,(0,.9,-.5),(1.1,1,1.9)); b(Wt,(.4,1.1,-.9),(.36,.65,.7)); b(Wt,(-.35,1.35,0),(.5,.15,.6)); b(B,(0,1.5,.75),(.75,.75,.6)); b(Wt,(0,1.62,1.06),(.3,.4,.04)); b('b89a8c',(0,1.25,1.08),(.5,.26,.12))
    for k in(-1,1): b('14161b',(k*.27,1.62,1.06),(.12,.1,.03)); b(Wt,(k*.33,1.98,.7),(.1,.26,.1)); b(B,(k*.47,1.6,.65),(.22,.14,.14))
# 月光照不亮牠
cow((13.2,-1.7,-6.6),205-180,2.5)
for i in range(22):
    a=i*2*math.pi/22; box('dfe9ee',(13+math.cos(a)*3.1,-.05,-6.8+math.sin(a)*3.4),(.34,.12,.2),(0,-math.degrees(a),0),cast=False)
# 小船和驚訝的人
part('rowboat',(5.2,-.05,-6.6),60,scale=1.35)
model('walker',(5.3,.2,-6.5),95,1.15,pick=dict(cloth='red_terracotta',cape='gray_wool',skin='packed_mud',pants='brown_terracotta'),pose=ang)
# 岸上：魚架、木箱、魚販
def on(x,z): return land(x,z)+.12
part('fish_rack',(-15.2,on(-15.2,6.2),6.2),20,scale=1.3); part('fish_crates',(-12.2,on(-12.2,6.9),6.9),-25,scale=1.25)
model('walker',(-13.6,on(-13.6,4.2),4.2),100,1.25,pick=dict(cloth='cyan_terracotta',cape='white_wool',skin='white_terracotta',pants='brown_terracotta'),pose=still)
model('child',(-6.6,1.08,1.1),85,1.25,pick=dict(cloth='blue_terracotta',skin='white_terracotta',pants='gray_terracotta'),pose=dict(legR=0,legL=0,bob=-2)); model('dog',(-8.2,1.08,1.6),70,1.35,pick=dict(fur='smooth_sandstone'),pose={'wag':25})
def tree(x,z,s,leaf):
    y=on(x,z)-.12; H=3.2*s; box('oak_log',(x+.5,y+H/2,z+.5),(.7*s,H,.7*s))
    for dx,dy,dz,a,b,c,k in((0,0,0,4,1.6,3.6,1),(.6,1.2,-.3,3,1.4,2.8,1.07),(-1.1,.5,.7,2.2,1.4,2,.95),(1.5,-.3,.6,1.8,1.2,1.8,.93),(.2,2.2,0,1.6,.9,1.5,1.12)): box(tint(leaf,k),(x+.5+dx*s,y+H+.5*s+dy*s,z+.5+dz*s),(a*s,b*s,c*s))
tree(-18,-8,1.15,'4a6a37'); tree(-13,-9.5,.95,'5b7a3c'); tree(-19,-1,.9,'4f7038')
LAMPS.append((np.array([5.6,3.2,6.6]),4.2,.75)); LAMPS.append((np.array([13.2,3.5,-2.5]),6,.4))
LAMPS.append((bob+[0,.3,0],4.6,.8))
draw(sys.argv[1],1600,960,(-.2,1.75,0),52.5,yaw=-24,pitch=20,ss=int(sys.argv[2]),bg=(84,103,126),night=(.60,.69,.84))
