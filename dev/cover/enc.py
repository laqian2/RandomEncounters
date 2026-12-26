import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cover.py'),encoding='utf-8').read())
rng=random.Random(12)
X0,X1,Z0,Z1=-21,21,-12,12
def tint(c,k): C['_']='%02x%02x%02x'%tuple(np.clip(hexc(c)*k,0,255).astype(int)); return '_'
def rz(x): return 4.2-3.4*math.sin((x+3)*.155)-(x*.09)
def hill(x,z):
    h=0
    for cx,cz,rx,rrz,H in((-15,-9,9,7.5,5.4),(3,-12,8,5.6,3.6),(17,-8,8,8,5.0)): h=max(h,H*(1-math.hypot((x-cx)/rx,(z-cz)/rrz)))
    return h
FLAT=[(-12.6,-7.6,3.2,3),(14.8,-7.2,3.0,3),(2.2,-8.4,2.6,2)]
def hgt(x,z):
    for cx,cz,r,h in FLAT:
        if math.hypot(x-cx,z-cz)<r: return h
    if abs(z-rz(x))<1.8: return 0
    return max(0,int(round(hill(x,z)+.25*math.sin(x*.7+z*.5)-.2)))
def road(x,z): return abs(z-rz(x))<1.1
def snow(x,z): return x-(z*.35)>11.2+1.3*math.sin(z*.8)
for x in range(X0,X1):
    for z in range(Z0,Z1):
        h=hgt(x+.5,z+.5); k=1+.03*((x*7+z*13)%5-2); r=road(x+.5,z+.5); sn=snow(x,z); c=('b9b6a4' if sn else 'path') if r else ('e6ecee' if sn else 'grass'); y=h-(.08 if r else 0)
        box(tint(c,k),(x+.5,y-.5,z+.5),(1,1,1))
        if x in(X0,X1-1) or z in(Z0,Z1-1) or h>0: box(tint('dirt' if x in(X0,X1-1) or z in(Z0,Z1-1) else c,(1+.03*((x*5+z*11)%5-2))),(x+.5,(y-1-1.9)/2,z+.5),(1,y-1+1.9,1))
def on(x,z): return hgt(x,z)-(.08 if road(x,z) else 0)
def P(n,x,z,yaw,s=1.2,var=None): part(n,(x,on(x,z),z),yaw,var,s)
def tree(x,z,s,leaf,sn=False):
    y=hgt(x+.5,z+.5); H=3.0*s; box('spruce_log' if sn else 'oak_log',(x+.5,y+H/2,z+.5),(.62*s,H,.62*s))
    if sn:
        for i,(w,hh) in enumerate(((3.6,1.0),(2.8,1.0),(1.9,1.0),(1.0,.9))): box(tint(leaf,1+.05*i),(x+.5,y+1.7*s+i*1.25*s,z+.5),(w*s,hh*s,w*s)); box('eef2f3',(x+.5,y+(1.7+hh/2+.08)*s+i*1.25*s,z+.5),(w*s*.94,.16*s,w*s*.94))
        return
    for dx,dy,dz,a,b,c,k in((0,0,0,4,1.6,3.6,1),(.6,1.2,-.3,3,1.4,2.8,1.07),(-1.1,.5,.7,2.2,1.4,2,.95),(1.5,-.3,.6,1.8,1.2,1.8,.93),(.2,2.2,0,1.6,.9,1.5,1.12)): box(tint(leaf,k),(x+.5+dx*s,y+H+.5*s+dy*s,z+.5+dz*s),(a*s,b*s,c*s))
tree(-20,-11,.95,'4f7038'); tree(-20,1,.9,'5b7a3c'); tree(-6,-11,.95,'4a6a37'); tree(7,-11,.85,'5b7a3c'); tree(19,0,1.1,'3f5d44',True); tree(18,-12,1.0,'3f5d44',True); tree(11,-11,.8,'47664b',True)
warm=dict(R.VAR,cloth='red_terracotta'); blue=dict(R.VAR2); purple=dict(R.VAR,cloth='purple_terracotta',post='stripped_cherry_log',plank='cherry_planks'); cold=dict(R.VAR,cloth='light_blue_terracotta',leaf='spruce_leaves')
S0=dict(legR=0,legL=0,bob=2); sit=dict(legR=-85,legL=-85,bob=0)
def man(x,z,yaw,cloth,cape,skin='white_terracotta',pose=S0,s=1.25,dy=0,kind='walker'): model(kind,(x,on(x,z)+dy,z),yaw,s,pick=dict(cloth=cloth,cape=cape,skin=skin,pants='brown_terracotta'),pose=pose)
# 左前：營地
P('tent_a',-14.6,-.6,48,1.35,warm); P('fire_spit',-11.4,2.4,20,1.3,warm); P('map_table',-15.6,4.9,25,1.25,warm); P('laundry',-9.2,-2.6,18,1.2,warm) if False else None
man(-12.9,3.9,120,'green_terracotta','brown_wool'); man(-9.6,1.6,-110,'blue_terracotta','gray_wool','packed_mud')
# 左後山上：風車
P('windmill',-12.6,-7.8,28,1.45); P('bench',-10.6,-5.9,30,1.2)
# 中間：路標和走路的你
P('sign_post',-3.6,.6,10,1.35)
for yy,a,c in((2.35,25,'a2824e'),(1.95,-150,'b19056'),(1.55,70,'a2824e')):
    v=rot(0,a,0)@np.array([.62,0,0]); box(c,(-3.6+v[0],yy+.05,.6+v[2]),(1.15,.3,.1),(0,a,0)); box('e9e2cf',(-3.6+v[0],yy+.05,.6+v[2]),(.8,.07,.12),(0,a,0))

model('walker',(-1.2,on(-1.2,rz(-1.2)),rz(-1.2)),92,1.25,t=4,pick=dict(cloth='red_terracotta',cape='green_terracotta',skin='white_terracotta',pants='gray_terracotta')); model('dog',(-2.9,on(-2.9,rz(-2.9)),rz(-2.9)+.3),88,1.35,t=3,pick=dict(fur='smooth_sandstone'))
# 中後小丘：茶攤
P('fish_stall',2.6,-8.3,14,1.25,purple); man(2.3,-9.2,15,'cyan_terracotta','white_wool')
man(8.9,4.6,215,'yellow_terracotta','brown_wool',pose=dict(legR=0,legL=0,bob=-14)); P('picnic_classic',10.4,7.4,25,1.3)
# 前面：熱氣球、一扇沒有牆的門、巨大馬克杯
part('balloon_up',(7.8,4.6,-1.5),-15,dict(R.VAR,cloth='green_terracotta'),1.55)
P('door_cherry',-4.0,8.4,22,1.4); P('giant_mug',.9,8.9,25,1.15)
P('scarecrow',-17.6,9.2,20,1.25); [P('crops_wheat',-18.6+i*2.3,10.2-.2*i,20,1.2) for i in range(2)]
# 右邊雪地
P('tent_snow',14.9,-7.4,-12,1.35,cold); P('snowman',18.4,5.4,-15,1.3); P('ice_hut',14.2,8.4,-10,1.2,cold) if False else P('ice_open',15.0,8.6,0,1.3)
man(13.2,8.9,85,'gray_wool','brown_wool','packed_mud',sit,1.25,-.5); P('fire_stones',11.9,-3.7,0,1.2)
for i in range(44):
    x,z=rng.uniform(X0+1,X1-1),rng.uniform(Z0+1,Z1-1)
    if road(x,z) or snow(x,z): continue
    y=hgt(x,z); c=rng.choice(['d9d6c6','c9b24a','5f8a3e','5f8a3e','a7503f']); box('5f8a3e',(x,y+.2,z),(.1,.4,.1)); box(c,(x,y+.45,z),(.26,.2,.26))
draw(sys.argv[1],1600,960,(-.2,4.3,0),51,yaw=-24,pitch=22,ss=int(sys.argv[2]))
