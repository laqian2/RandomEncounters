"""首頁封面。四個 repo 要放在同一個資料夾：python3 whale.py 輸出.png 1600 960 -24 2；fish.py、enc.py 輸出.png 2。是示意圖，不是遊戲截圖"""
import sys, os, math, random, re, yaml, numpy as np
BASE=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..",".."))
from PIL import Image
sys.path.insert(0,''+BASE+'/RandomEncounters/dev')
import render as R
C=dict(R.C); C.update(calcite='dfe0dc',gray_concrete='36393d',white_concrete='cfd5d6',flowering_azalea_leaves='b07a9c',azalea_leaves='66803a',fern='5f8a3e',oxeye_daisy='e6e6da',azure_bluet='d8dde4',
 stripped_birch_wood='c4b076',packed_mud='8e6a4f',black_wool='1d1c21',blue_wool='35399d',stripped_oak_wood='b19056',grass='76a052',dirt='86603f',water='6f93ab',path='a08a55',ochre_froglight='f6dc9a')
def rot(x,y,z): return R.rot(x,y,z)
def mat4(M3,t):
    M=np.eye(4); M[:3,:3]=M3; M[:3,3]=t; return M
MODELS={k: v for f in sorted(__import__('glob').glob(BASE+'/RandomEvents/src/main/resources/models/*.yml')) for k, v in yaml.safe_load(open(f)).items()}
cube=np.array([[x,y,z] for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)])
FACES=((0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5))
F=[]  # (quad, colour, glow, casts)
def hexc(c): c=C.get(c,c); return np.array([int(c[i:i+2],16) for i in(0,2,4)],float)
def solid(P,col,glow=False,cast=True,alpha=1,only=None):
    cc=P.mean(0)
    for fi,q in enumerate(FACES):
        if only and fi not in only: continue
        Q=P[list(q)]; n=np.cross(Q[1]-Q[0],Q[2]-Q[0]); l=np.linalg.norm(n)
        if l<1e-9: continue
        n/=l
        if n@(Q.mean(0)-cc)<0:n=-n
        F.append((Q,n,hexc(col),glow,cast,alpha))
def box(col,at,size,turn=(0,0,0),**k): solid(cube*np.array(size)@rot(*turn).T+np.array(at,float),col,**k)
AX=dict(x=lambda a:rot(a,0,0),y=lambda a:rot(0,a,0),z=lambda a:rot(0,0,a))
def model(name,at,yaw=0,scale=1,t=0,pitch=0,roll=0,pick=None,pose=None,seed=0):
    m=MODELS[name]; J=m.get('joints',{}); rng=random.Random(seed); cols={k:(pick or {}).get(k) or rng.choice(v) for k,v in m.get('colors',{}).items()}
    def jm(n):
        j=J[n]; a=(pose or {}).get(n); a=j.get('rest',0)+j['swing']*math.sin(2*math.pi*(t/j['every']+j.get('phase',0))) if a is None else a
        p=np.array(list(map(float,j['pivot'].split()))); r=AX[j['axis']](a); M=mat4(r,p-r@p); return jm(j['in'])@M if 'in' in j else M
    W=mat4(rot(pitch,yaw,roll)*scale,np.array(at,float))
    for l in m['parts']:
        f=[x.strip() for x in l.split(';')]; b=f[0]; b=cols[b[1:]] if b[0]=='$' else b; kv={x.split()[0]:x.split()[1:] for x in f[1:]}
        s=np.array(list(map(float,kv['size']))); P=cube.copy()
        if 'kite' in kv: P=P@rot(0,45,0).T; s=s*np.array([.70711,1,.70711])
        P=P*s
        if 'turn' in kv: P=P@rot(*map(float,kv['turn'])).T
        P=P+np.array(list(map(float,kv['at']))); M=W@(jm(kv['on'][0]) if 'on' in kv else np.eye(4)); P=P@M[:3,:3].T+M[:3,3]
        if b in('fern','oxeye_daisy','azure_bluet'):   # 小花：細梗加一點顏色
            c=P.mean(0); box('5f8a3e',c-[0,.15,0],(.12,.6,.12)); box(b,c+[0,.2,0],(.4,.28,.4)); continue
        solid(P,b,'glow' in kv)
def ov(M,q,col,glow):
    a,z=np.array(q[:3]),np.array(q[3:]); P=np.array([a+(z-a)*np.array([x,y,k]) for x in(0,1) for y in(0,1) for k in(0,1)]); solid(P@M[:3,:3].T+M[:3,3],col,glow)
PARTS={k: v for f in sorted(__import__('glob').glob(BASE+'/RandomEncounters/src/main/resources/parts/*.yml')) for k, v in yaml.safe_load(open(f)).items()}
def part(name,at,yaw=0,var=None,scale=1):
    W=mat4(rot(0,yaw,0)*scale,np.array(at,float))
    for l in PARTS[name]['pieces']:
        b,M,g=R.mat(l,var or R.VAR)
        for q,col in (R.itemshape(b[5:]) if b.startswith('item:') else R.shape(b)): ov(W@M,q,col,g or 'lantern' in b)
# --- 上面是工具，下面由各張圖擺場景 ---
LAMPS=[]
def draw(file,W,H,ctr,span,yaw=-24,pitch=22,bg=(150,176,196),sun=(-.2,1,.27),ss=2,night=None):
    w,h=W*ss,H*ss; V=rot(pitch,0,0)@rot(0,yaw,0); sc=w/span; ctr=np.array(ctr,float)
    L=np.array(sun,float); L/=np.linalg.norm(L); Ls=np.array([-.35,.85,.45]); Ls/=np.linalg.norm(Ls)
    a=np.cross(L,[1,0,0]); a/=np.linalg.norm(a); b=np.cross(L,a); S=np.array([b,a,L]); ps=60; N=5000
    img=np.empty((h,w,3),np.float32); img[:]=bg; zb=np.full((h,w),-1e9,np.float32); sh=np.full((N,N),-1e9,np.float32)
    def tri(X,Y,Z,w,h):
        x0,x1=max(0,int(X.min())),min(w-1,int(X.max())+1); y0,y1=max(0,int(Y.min())),min(h-1,int(Y.max())+1); D=(Y[1]-Y[2])*(X[0]-X[2])+(X[2]-X[1])*(Y[0]-Y[2])
        if x1<x0 or y1<y0 or abs(D)<1e-9: return None
        gx=np.arange(x0,x1+1)[None,:]+.5; gy=np.arange(y0,y1+1)[:,None]+.5
        u=((Y[1]-Y[2])*(gx-X[2])+(X[2]-X[1])*(gy-Y[2]))/D; v=((Y[2]-Y[0])*(gx-X[2])+(X[0]-X[2])*(gy-Y[2]))/D; q=1-u-v
        return (slice(y0,y1+1),slice(x0,x1+1)),(u>=-1e-6)&(v>=-1e-6)&(q>=-1e-6),u*Z[0]+v*Z[1]+q*Z[2]
    for Q,n,c,g,cast,al in F:
        if not cast: continue
        P=(Q-ctr)@S.T
        for t in((0,1,2),(0,2,3)):
            r=tri(P[list(t),0]*ps+N/2,P[list(t),1]*ps+N/2,P[list(t),2],N,N)
            if r: s=sh[r[0]]; m=r[1]&(r[2]>s); s[m]=r[2][m]
    for Q,n,c,g,cast,al in sorted(F,key=lambda f:(f[5]<1,((f[0].mean(0)-ctr)@V.T)[2])):
        if (V@n)[2]<=1e-4: continue
        P=(Q-ctr)@V.T; X=P[:,0]*sc+w/2; Y=h/2-P[:,1]*sc
        if night is not None and not g:
            mid=Q.mean(0); warm=sum((max(0,1-np.linalg.norm((mid-l)*[1,.8,1])/rr)**1.4*pw for l,rr,pw in LAMPS),0.); c=c*(np.array(night)+min(warm,.95)*np.array([.78,.5,.2]))
        lit=.62+.42*max(0,n@Ls)+.08*abs(n[0]); dark=lit*.74; B=(Q-ctr)@S.T
        for t in((0,1,2),(0,2,3)):
            t=list(t); r=tri(X[t],Y[t],P[t,2],w,h)
            if not r: continue
            s=zb[r[0]]; m=r[1]&(r[2]>s)
            if not m.any(): continue
            if al<1: img[r[0]][m]=img[r[0]][m]*(1-al)+c*lit*al; continue
            s[m]=r[2][m]
            if g: img[r[0]][m]=c*1.05; continue
            i=[tri(X[t],Y[t],B[t,k],w,h)[2][m] for k in range(3)]; sx=np.clip((i[0]*ps+N/2).astype(int),0,N-1); sy=np.clip((i[1]*ps+N/2).astype(int),0,N-1)
            away=n@L<=.03; hid=(sh[sy,sx]>i[2]+.13+.2*(1-abs(n@L))) if not away else np.zeros(len(sx),bool); img[r[0]][m]=c*np.where(hid,dark,lit*(.93 if away else 1))[:,None]
    Image.fromarray(np.clip(img,0,255).astype('uint8')).resize((W,H),Image.LANCZOS).save(file)
