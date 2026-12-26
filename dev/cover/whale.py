import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cover.py'),encoding='utf-8').read())
rng=random.Random(4)
X0,X1,Z0,Z1=-21,21,-12,12
def hgt(x,z):
    h=0
    d=math.hypot((x+13)/9,(z+10)/7); h+=max(0,4.6*(1-d))
    d=math.hypot((x-17)/7,(z+11)/6); h+=max(0,3.4*(1-d))
    return int(round(h+.25*math.sin(x*.7+z*.5)))if h>.3 else 0
def pond(x,z): return ((x-12)/6.2)**2+((z-6)/3.8)**2+.12*math.sin(x*1.7+z)<1
def road(x,z): return abs(z-(3.2+1.8*math.sin(x*.16+.6)))<1.25 and not pond(x,z)
for x in range(X0,X1):
    for z in range(Z0,Z1):
        h=hgt(x,z); k=1+.03*((x*7+z*13)%5-2)+(.0)
        if pond(x,z):
            box('water',(x+.5,-.35,z+.5),(1,.3,1),cast=False); top=-.5
        else:
            c='path' if road(x,z) else 'grass'; q=hexc(c)*k; C['_']='%02x%02x%02x'%tuple(np.clip(q,0,255).astype(int)); y=h-(.08 if c=='path' else 0)
            box('_',(x+.5,y-.5,z+.5),(1,1,1)); top=y-1
        # 切面：草下面是土
        if x in(X0,X1-1) or z in(Z0,Z1-1) or h>0:
            q=hexc('dirt')*(1+.03*((x*5+z*11)%5-2)); C['_']='%02x%02x%02x'%tuple(np.clip(q,0,255).astype(int)); box('_',(x+.5,(top-1.9)/2,z+.5),(1,top+1.9,1))
def tree(x,z,s=1,leaf='4f7038'):
    y=hgt(x,z); H=3.2*s
    box('oak_log',(x+.5,y+H/2,z+.5),(.7*s,H,.7*s)); box('oak_log',(x+.5+.5*s,y+H*.75,z+.5),(1*s,.4*s,.4*s),(0,0,35))
    for dx,dy,dz,a,b,c,k in((0,0,0,4,1.6,3.6,1),(.6,1.2,-.3,3,1.4,2.8,1.07),(-1.1,.5,.7,2.2,1.4,2,.95),(1.5,-.3,.6,1.8,1.2,1.8,.93),(.2,2.2,0,1.6,.9,1.5,1.12)):
        q=hexc(leaf)*k; C['_']='%02x%02x%02x'%tuple(np.clip(q,0,255).astype(int)); box('_',(x+.5+dx*s,y+H+.5*s+dy*s,z+.5+dz*s),(a*s,b*s,c*s))
tree(-17,-7,1.15); tree(-10,-9,.95,'5b7a3c'); tree(17,-9,1.05,'4a6a37'); tree(-18,7,.85,'5b7a3c')
for i in range(46):
    x,z=rng.randint(X0+1,X1-2),rng.randint(Z0+1,Z1-2)
    if pond(x,z) or road(x,z): continue
    y=hgt(x,z); c=rng.choice(['d9d6c6','c9b24a','5f8a3e','5f8a3e','a7503f']); box('5f8a3e',(x+.5,y+.2,z+.5),(.1,.4,.1)); box(c,(x+.5,y+.45,z+.5),(.28,.22,.28))
up=dict(legR=0,legL=0,bob=-14)
def on(x,z): return hgt(math.floor(x),math.floor(z))-(.08 if road(math.floor(x),math.floor(z)) else 0)
# 趕路的人停下來抬頭看
for n,x,z,yaw,pk,sd in(('walker',-2.2,4.6,170,dict(cloth='red_terracotta',cape='gray_wool',skin='white_terracotta',pants='gray_terracotta'),1),('child',-.7,5.1,185,dict(cloth='yellow_terracotta',skin='white_terracotta',pants='brown_terracotta'),2),('walker',6.6,.4,215,dict(cloth='blue_terracotta',cape='brown_wool',skin='packed_mud',pants='brown_terracotta'),3)):
    model(n,(x,on(x,z),z),yaw,1.25,pick=pk,pose=up)
model('llama_pack',(-5.2,on(-5.2,4.6),4.4),75,1.2,pick=dict(fur='smooth_sandstone',rug='red_terracotta'),pose=dict(legRB=0,legRF=0,legLB=0,legLF=0,neck=-6))
model('laundry',(-12.5,on(-12.5,0),.4),12,1.25,t=12,pick=dict(a='white_wool',b='red_terracotta',c='yellow_terracotta'))
model('sign_post',(4.2,0,5.4),20,1.15)
for x,z,y,s in((-15.5,3.4,40,1),(-13.6,4.9,110,2),(-16.4,5.2,-30,3)): model('sheep',(x,on(x,z),z),y,1.15,seed=s,pose=dict(legRB=0,legRF=0,legLB=0,legLF=0,neck=18))
# 小棧橋
for i in range(5): box('spruce_planks',(7.6+i*.95,.06,6.2),(.88,.16,1.5))
for i in(0,2,4): box('spruce_log',(7.6+i*.95,-.1,5.35),(.24,1.1,.24)); box('spruce_log',(7.6+i*.95,-.1,7.05),(.24,1.1,.24))
T=52
model('whale_garden',(0.5,13.4,-3.5),-68,1.0,t=T,pitch=-5,roll=5)
model('whale_calf',(9.6,9.4,2.6),-74,.42,t=20,pitch=-9,roll=4)
out,W,H=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
draw(out,W,H,(-.2,6.75,0),51.5,yaw=float(sys.argv[4]) if len(sys.argv)>4 else -24,pitch=20,ss=int(sys.argv[5]) if len(sys.argv)>5 else 2)
