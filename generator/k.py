"""ジオメトリー検定: python3 k.py EP [s]"""
import sys,random,os,subprocess,math
import numpy as np,cv2,pyopenjtalk
from math import pi,sin,cos
from r import text,put,rr,back,mk,rgb,h,c
W,H,FPS=1080,1920,30
EP=int(sys.argv[1]); MODE=sys.argv[2] if len(sys.argv)>2 else 'all'
rd=random.Random(EP*104729+7)
KINDS=['track','rot','gear','count','laser','mem','mix']; KIND=os.environ.get('KIND') or KINDS[(EP-1)%7]
HOOK=os.environ.get('HOOK') or 'title'; O=0 if HOOK in('direct','neg') else 8  # direct: 表紙なしで1コマ目から第1問
SHORT=os.environ.get('LEN')=='short'  # 1問だけの短い動画(約15秒)。HOOK=direct と一緒に使う。省くと従来どおり
NB=32 if SHORT else 136+O  # 全体の拍数
BPM=rd.choice([124,126,128,130]); BT=60/BPM; TOTAL=NB*BT; N=round(TOTAL*FPS)
TH=[('14182b','f4efe6','ff5c39','3fb8ff'),('0f2e28','f1f3e4','d8f34e','ff8a5c'),('2a1230','fbeee0','ffb000','ff5f8f'),('f1ece0','1b1a22','e5322d','1d5cff'),('1a35d6','ffffff','ffe14a','ff7a59'),('1d1f21','f2f2ee','3fe0c5','ffc247'),('e9c53a','1c1a14','c2261c','1742b8')]
BGc,FG,AC,A2=[h(q) for q in TH[(EP*3+(EP-1)//7)%7]]; BGST=(EP+(EP-1)//7)%4
if KIND=='spin': BGc,FG,AC,A2=[h(q) for q in [('06070f','f4f6ff','ffb000','3fd0ff'),('0a0610','fbf3ff','ff6f91','6fe3c1'),('050b0c','f1fffb','d8f34e','ff8a5c'),('0b0807','fff8ee','ff7a3d','6fb7ff')][EP%4]]  # 暗い背景で、図形だけを目立たせる
PN=tuple(a*.88+b*.12 for a,b in zip(BGc,FG)); DM=tuple(a*.6+b*.4 for a,b in zip(BGc,FG))
sm=lambda p:(lambda q:q*q*(3-2*q))(min(1,max(0,p))); cl=lambda p:min(1,max(0,p))
CX,CY=540,830; ASK,REV=14,19
def col(x,q,a=1): x.set_source_rgba(*q,a)
def ng(x,X,Y,r,n,a=0):
    x.new_path()
    for i in range(n): x.line_to(X+r*cos(a+2*pi*i/n-pi/2),Y+r*sin(a+2*pi*i/n-pi/2))
    x.close_path()
def T(x,s,z,f,X,Y,k=1,r=0): put(x,text(s,z,f,0),X,Y,k,r)
def badge(x,s,X,Y,on,k=1,r=46):
    if k<=.01: return
    x.new_path(); x.arc(X,Y,r*k,0,7); col(x,AC if on else FG); x.fill(); T(x,s,r*1.15,BGc,X,Y,k)
class Track:
    q='印のコマを追え'; say='しるしのコマを、追え'; hook='最後まで/追えるか？'
    def __init__(s,l,rd):
        s.n=n=[3,4,5,6,7][l]; s.k=k=[6,8,11,14,17][l]; s.l=l; slot=list(range(n)); s.t=rd.randrange(n); s.mv=[]; last=None
        for _ in range(k):
            while 1:
                a,b=rd.sample(range(n),2)
                if {a,b}!=last: break
            if rd.random()<.55 and s.t not in(slot[a],slot[b]): a=slot.index(s.t); b=rd.choice([z for z in range(n) if z!=a])
            last={a,b}; s.mv.append((a,b,rd.choice([-1,1]),slot[:])); slot[a],slot[b]=slot[b],slot[a]
        s.fin=slot; s.ans=str(slot.index(s.t)+1); s.sayans=s.ans+'番'; s.spin=[0,0,1,1,-1][l]*pi*[0,0,.5,.8,1.2][l]
    def pos(s,i): a=2*pi*i/s.n-pi/2; return 285*cos(a),285*sin(a)
    def draw(s,x,u):
        n=s.n; p=cl((u-4)/9.6)*s.k; j=min(s.k-1,int(p)); f=sm(p-j); P={}
        if p>=s.k: sl=s.fin; f=0; mv=None
        else: a,b,d,sl=s.mv[j]; mv=1
        for i in range(n): P[sl[i]]=s.pos(i)
        if mv and u>4:
            (ax,ay),(bx,by)=s.pos(a),s.pos(b); mx,my=(ax+bx)/2,(ay+by)/2
            for tok,(px,py) in((sl[a],(ax,ay)),(sl[b],(bx,by))):
                w=pi*f*d; dx,dy=px-mx,py-my; P[tok]=(mx+dx*cos(w)-dy*sin(w),my+dx*sin(w)+dy*cos(w))
        g=s.spin*sm((u-4)/10); g2=s.spin
        x.new_path(); x.arc(CX,CY,285,0,7); col(x,PN); x.set_line_width(10); x.stroke()
        for tok,(px,py) in sorted(P.items()):
            X=CX+px*cos(g)-py*sin(g); Y=CY+px*sin(g)+py*cos(g); on=tok==s.t and (u<3.4 or u>=REV)
            ng(x,X,Y,(88 if n<6 else 76)*back(u/1.2),6,g*2); col(x,AC if on else FG); x.fill_preserve(); col(x,BGc); x.set_line_width(8); x.stroke()
            if u>=ASK: T(x,str(s.fin.index(tok)+1),80,BGc,X,Y,back((u-ASK)/.6))
def norm(cs): mx=min(a for a,_ in cs); my=min(b for _,b in cs); return tuple(sorted((a-mx,b-my) for a,b in cs))
def canon(cs):
    o=[]
    for _ in range(4): cs=[(-b,a) for a,b in cs]; o.append(norm(cs))
    return min(o)
class Rot:
    q='回すと同じ形は？'; say='回すと同じ形は、どれ'; hook='同じ形は/どれだ？'
    def __init__(s,l,rd):
        m=[4,5,6,7,8][l]; s.l=l
        def grow(m):
            cs={(0,0)}
            while len(cs)<m:
                a,b=rd.choice(sorted(cs)); d=rd.choice([(1,0),(-1,0),(0,1),(0,-1)]); cs.add((a+d[0],b+d[1]))
            return cs
        while 1:
            cs=grow(m); w=max(a for a,_ in norm(cs)); hh=max(b for _,b in norm(cs))
            if canon(cs)!=canon([(-a,b) for a,b in cs]) and max(w,hh)<=3: break
        s.cs=norm(cs); ds=[norm([(-a,b) for a,b in cs])]; seen={canon(cs),canon(ds[0])}
        while len(ds)<3:
            c2=set(cs); c2.discard(rd.choice(sorted(c2))); a,b=rd.choice(sorted(c2)); d=rd.choice([(1,0),(-1,0),(0,1),(0,-1)]); c2.add((a+d[0],b+d[1]))
            if len(c2)!=m or canon(c2) in seen: continue
            st=[min(c2)]; vis=set(st)
            while st:
                a,b=st.pop()
                for d in((1,0),(-1,0),(0,1),(0,-1)):
                    z=(a+d[0],b+d[1])
                    if z in c2 and z not in vis: vis.add(z); st.append(z)
            nn=norm(c2)
            if len(vis)!=m or max(max(p) for p in nn)>3: continue
            seen.add(canon(c2)); ds.append(nn)
        s.o=[(s.cs,1)]+[(d,0) for d in ds]; rd.shuffle(s.o); s.ai=[k for _,k in s.o].index(1); s.ans='ABCD'[s.ai]; s.sayans=['エー','ビー','シー','ディー'][s.ai]
        s.an=[rd.choice([1,2,3])*pi/2+(rd.uniform(-.6,.6) if l>1 else 0) for _ in range(4)]; s.w=[0,0,0,.16,.28][l]
    def sh(s,x,cs,X,Y,z,a,f,al=1):
        cx=sum(p[0] for p in cs)/len(cs); cy=sum(p[1] for p in cs)/len(cs)
        x.save(); x.translate(X,Y); x.rotate(a); x.new_path()
        for p in cs: x.rectangle((p[0]-cx-.5)*z,(p[1]-cy-.5)*z,z,z)
        col(x,f,al); x.fill_preserve(); col(x,BGc); x.set_line_width(5); x.stroke(); x.restore()
    def draw(s,x,u):
        dy=0 if O else (sum(b for _,b in s.cs)/len(s.cs)-max(b for _,b in s.cs)/2)*66  # direct は上下中央にそろえ、選択肢に重ねない
        s.sh(x,s.cs,CX,(560 if O else 565)+dy,66*back(u/1),0,AC)
        for i,(cs,k) in enumerate(s.o):
            X=CX-215+430*(i%2); Y=850+290*(i//2); e=back((u-1-i*.3)/.8)
            if e<=.01: continue
            x.new_path(); rr(x,X-200,Y-135,400,270,24); col(x,PN); x.fill()
            a=s.an[i]+s.w*(min(u,REV))*(1 if i%2 else -1); on=u>=REV and k
            if on: a*=1-sm((u-REV)/1.5)
            s.sh(x,cs,X+25,Y,50*e,a,AC if on else FG,1 if u<REV or k else .25); badge(x,'ABCD'[i],X-160,Y-95,on,e,34)
class Gear:
    q='最後の歯車はどっち回り？'; say='さいごの歯車は、どっち回り'; hook='最後は/どっち回り？'
    def __init__(s,l,rd):
        n=[4,5,7,9,11][l]+rd.choice([0,1]); s.l=l
        while 1:
            g=[]; 
            r0=[118,106,90,80,72][l]
            r=r0*rd.uniform(.8,1.1); g=[(-400+r+10,rd.uniform(-250,250),r)]; ok=1
            for i in range(1,n):
                for _ in range(60):
                    r=r0*rd.uniform(.7,1.2); a=rd.uniform(-pi,pi); px,py,pr=g[-1]; q=(px+(pr+r)*cos(a),py+(pr+r)*sin(a),r)
                    if abs(q[0])<405-r and abs(q[1])<375-r and all(math.hypot(q[0]-w[0],q[1]-w[1])>q[2]+w[2]+26 for w in g[:-1]): g.append(q); break
                else: ok=0; break
            if ok: break
        s.g=g; s.d=[1]; s.belt=[]
        for i in range(1,n): s.d.append(-s.d[-1])
        # 歯の位相合わせ
        s.nt=[max(8,round(q[2]/7.4)) for q in g]; s.ph=[0]
        for i in range(1,n):
            a=math.atan2(g[i][1]-g[i-1][1],g[i][0]-g[i-1][0]); t0=((a-s.ph[-1])*s.nt[i-1]/(2*pi))%1; s.ph.append(a+pi-(.5-t0)*2*pi/s.nt[i])
        s.right=s.d[-1]>0; s.ans='A' if s.right else 'B'; s.sayans='右回り' if s.right else '左回り'
    def arrow(s,x,X,Y,r,d,f):
        x.new_path(); a0,a1=-pi*.85,pi*.35
        (x.arc(X,Y,r,a0,a1)); col(x,f); x.set_line_width(r*.24); x.set_line_cap(0); x.stroke()
        e,t=(a1,1) if d>0 else (a0,-1); px,py=X+r*cos(e),Y+r*sin(e); tx,ty=-sin(e)*t,cos(e)*t; q=r*.42
        x.move_to(px+tx*q*1.5,py+ty*q*1.5); x.line_to(px+cos(e)*q,py+sin(e)*q); x.line_to(px-cos(e)*q,py-sin(e)*q); x.close_path(); x.fill()
    def draw(s,x,u):
        ro=0 if u<REV else (u-REV)*.9
        for i,(gx,gy,r) in enumerate(s.g):
            e=back((u-i*.15)/.7)
            if e<=.01: continue
            f=AC if i==0 else (A2 if i==len(s.g)-1 else FG); a=s.ph[i]+s.d[i]*ro*r and s.ph[i]+s.d[i]*ro*100/r; n=s.nt[i]
            x.save(); x.translate(CX+gx,CY+gy); x.scale(e,e); x.save(); x.rotate(a); x.new_path(); st=2*pi/n
            for k in range(n):
                for da,rr_ in((-.27,r-7),(-.16,r+6),(.16,r+6),(.27,r-7)): x.line_to(rr_*cos((k+da)*st),rr_*sin((k+da)*st))
            x.close_path(); col(x,f); x.fill()
            x.new_path(); x.arc(0,-r*.62,r*.1,0,7); col(x,BGc); x.fill(); x.restore()
            if i==0: s.arrow(x,0,0,r*.4,1,BGc)
            elif i==len(s.g)-1:
                if u<REV: T(x,'？',r*1.0,BGc,0,0)
                else: s.arrow(x,0,0,r*.4,s.d[i],BGc)
            else: x.new_path(); x.arc(0,0,r*.2,0,7); col(x,BGc); x.fill()
            x.restore()
        for i,t in enumerate(('右回り','左回り')):
            on=u>=REV and (i==0)==s.right; e=back((u-2-i*.3)/.7)
            if e>.01: put(x,text(t,70,BGc if on or 1 else FG,0,None),CX-215+430*i,1330,0) ; x.save(); x.translate(CX-205+410*i,1330); x.scale(e,e); x.new_path(); rr(x,-190,-62,380,124,24); col(x,AC if on else FG,1 if u<REV or on else .3); x.fill(); T(x,'AB'[i]+' '+t,66,BGc,0,0); x.restore()
class Choice:
    def ch(s,x,u,f0=ASK):
        for i,v in enumerate(s.opt):
            on=u>=REV and v==s.val; e=back((u-f0-i*.15)/.6)
            if e>.01: x.save(); x.translate(CX-315+210*i,1330); x.scale(e,e); x.new_path(); rr(x,-96,-66,192,132,24); col(x,AC if on else FG,1 if u<REV or on else .3); x.fill(); T(x,str(v),84,BGc,0,0); x.restore()
class Count(Choice):
    hook='三角形は/何個？'
    def __init__(s,l,rd):
        s.tg,nm=rd.choice([(3,'三角形'),(5,'五角形'),(6,'六角形'),(4,'四角形')]) if l else (3,'三角形'); s.q=nm+'は何個？'; s.say={3:'さんかくけい',4:'しかくけい',5:'ごかくけい',6:'ろっかくけい'}[s.tg]+'は、何個'
        n=[12,17,23,29,36][l]; s.val=rd.randint(n//4,n//3+1); s.vis=[11,10.5,9.5,8.5,8][l]
        ty=[s.tg]*s.val+[rd.choice([z for z in(3,4,5,6) if z!=s.tg]) for _ in range(n-s.val)]; rd.shuffle(ty); s.it=[]; rings=[(90,3),(190,8),(290,12),(385,16)]; sl=[(R,i,m) for R,m in rings for i in range(m)]; sl=rd.sample(sl,n) if n<=39 else sl
        dr={R:rd.choice([-1,1])*rd.uniform(.06,.1)*(1+l*.35) for R,_ in rings}
        for t,(R,i,m) in zip(ty,sl): s.it.append((t,R,2*pi*i/m,dr[R],rd.uniform(-.5,.5),rd.random()))
        a=rd.randint(0,3); s.opt=[s.val-a+i for i in range(4)]; s.ans='ABCD'[a]; s.ans=str(s.val); s.sayans='%d個'%s.val
    def draw(s,x,u):
        v=s.vis+2
        for t,R,a,w,sp,k in s.it:
            e=back((u-1-k*.8)/.6)*(1-sm((u-v-k*.3)/.5)); on=0
            if u>=REV: e=back((u-REV-k*.3)/.5); on=t==s.tg
            if e<=.01: continue
            q=a+w*u; ng(x,CX+R*cos(q),CY+R*sin(q),45*e,t,sp*u+k*6); col(x,AC if on else (FG if u<REV else DM)); x.fill()
        if v+.8<u<REV: T(x,'？',420,DM,CX,CY,back((u-v-.8)/.6))
        s.ch(x,u,v+.8)
class Laser:
    q='光はどこから出る？'; say='光は、どこから出る'; hook='光は/どこへ出る？'
    def __init__(s,l,rd):
        g=s.g=[4,5,6,7,8][l]; mn=[2,3,5,6,7][l]
        while 1:
            s.m={(i,j):rd.choice('/\\') for i in range(g) for j in range(g) if rd.random()<[.4,.42,.42,.42,.42][l]}; r0=rd.randrange(g)
            def run(i,j,d):
                P=[(i-d[0]*1.0,j-d[1]*1.0),]; b=0; st=0
                while 0<=i<g and 0<=j<g:
                    P.append((i,j)); k=s.m.get((i,j))
                    if k=='/': d=(-d[1],-d[0]); b+=1
                    elif k: d=(d[1],d[0]); b+=1
                    i+=d[0]; j+=d[1]
                P.append((i,j)); return P,b
            s.P,b=run(0,r0,(1,0))
            if b>=mn and s.P[-1]!=(-1,r0) and abs(s.P[-1][0]+1)+abs(s.P[-1][1]-r0)>1.5: break
        per=[(i,-1) for i in range(g)]+[(g,j) for j in range(g)]+[(g-1-i,g) for i in range(g)]+[(-1,g-1-j) for j in range(g)]
        ex=s.P[-1]; oth=[p for p in per if p!=ex and p!=(-1,r0)]
        while 1:
            o=rd.sample(oth,3)+[ex]
            if all(abs(a[0]-b[0])+abs(a[1]-b[1])>1.5 for i,a in enumerate(o) for b in o[:i]+[(-1,r0)]): break
        o.sort(key=per.index); s.o=o; i=o.index(ex); s.ans='ABCD'[i]; s.sayans=['エー','ビー','シー','ディー'][i]; s.r0=r0
    def draw(s,x,u):
        g=s.g; z=700/g; xy=lambda p:(CX-350+(p[0]+.5)*z,CY+20-350+(p[1]+.5)*z); e=back(u/1)
        def ed(p):
            X,Y=xy((min(max(p[0],0),g-1),min(max(p[1],0),g-1))); return X+(p[0]<0)*(-z/2-46)+(p[0]>=g)*(z/2+46),Y+(p[1]<0)*(-z/2-46)+(p[1]>=g)*(z/2+46)
        x.save(); x.translate(CX,CY+20); x.scale(max(.01,e),max(.01,e)); x.translate(-CX,-CY-20)
        for i in range(g):
            for j in range(g): X,Y=xy((i,j)); x.new_path(); rr(x,X-z/2+3,Y-z/2+3,z-6,z-6,8); col(x,PN); x.fill()
        if u>=REV:
            Q=[ed(s.P[0])]+[xy(p) for p in s.P[1:-1]]+[ed(s.P[-1])]; L=[math.dist(a,b) for a,b in zip(Q,Q[1:])]; d=sum(L)*cl((u-REV)/2); x.new_path(); x.move_to(*Q[0])
            for a,b,k in zip(Q,Q[1:],L):
                if d<=0: break
                f=min(1,d/k); x.line_to(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f); d-=k
            col(x,AC); x.set_line_width(14); x.set_line_join(1); x.set_line_cap(1); x.stroke()
        for (i,j),k in s.m.items():
            X,Y=xy((i,j)); q=z*.33*(1 if k=='/' else -1); x.new_path(); x.move_to(X-q,Y+z*.33); x.line_to(X+q,Y-z*.33); col(x,FG); x.set_line_width(12); x.set_line_cap(1); x.stroke()
        X,Y=ed(s.P[0]); x.new_path(); x.move_to(X-34,Y-36); x.line_to(X+34,Y); x.line_to(X-34,Y+36); x.close_path(); col(x,AC); x.fill()
        for i,p in enumerate(s.o): X,Y=ed(p); badge(x,'ABCD'[i],X,Y,u>=REV+1.6 and p==s.P[-1],1,40)
        x.restore()
class Mem:
    say='光った順番を、おぼえろ'; hook='光った順/覚えてる？'
    def __init__(s,l,rd):
        s.g=g=[3,3,4,4,4][l]; n=[4,5,6,7,8][l]; al=[(i,j) for i in range(g) for j in range(g)]; s.sq=rd.sample(al,n); s.k=rd.randrange(1,n-1); s.v=s.sq[s.k]
        o=rd.sample([z for z in s.sq if z!=s.v],3)+[s.v]; o.sort(key=lambda p:(p[1],p[0])); s.o=o; i=o.index(s.v); s.ans='ABCD'[i]; s.sayans=['エー','ビー','シー','ディー'][i]; s.turn=[0,0,0,1,rd.choice([-1,2])][l]; s.q='光った順番を覚えろ'; s.q2='%d番目に光ったのは？'%(s.k+1)
    def draw(s,x,u):
        g=s.g; z=720/g; n=len(s.sq); st=9/n; e=back(u/1); a=s.turn*pi/2*sm((u-11.4)/2)
        x.save(); x.translate(CX,CY+10); x.scale(max(.01,e),max(.01,e)); x.rotate(a)
        for i in range(g):
            for j in range(g):
                X,Y=(i-g/2+.5)*z,(j-g/2+.5)*z; on=0
                if (i,j) in s.sq:
                    k=s.sq.index((i,j)); on=cl(1-abs((u-2-(k+.5)*st)/(st*.5))**4) if 2<=u<11.2 else 0
                hit=u>=REV and (i,j)==s.v; x.new_path(); rr(x,X-z/2+8,Y-z/2+8,z-16,z-16,20); col(x,PN); x.fill_preserve(); col(x,AC,1 if hit else on); x.fill()
                if u>=ASK and (i,j) in s.o:
                    x.save(); x.translate(X,Y); x.rotate(-a); badge(x,'ABCD'[s.o.index((i,j))],0,0,0,back((u-ASK)/.6),52); x.restore()
                elif u>=REV and (i,j) in s.sq: pass
        x.restore()
def star_pts(name):
    """中心から見て1周する形を、角度0.5度ごとの点にする(面積1にそろえる)"""
    V={'triangle':[(cos(2*pi*i/3-pi/2),sin(2*pi*i/3-pi/2)) for i in range(3)],'square':[(-1,-1),(1,-1),(1,1),(-1,1)],'bar':[(-3,-1),(3,-1),(3,1),(-3,1)],
       'circle':[(cos(2*pi*i/180),sin(2*pi*i/180)) for i in range(180)],'ellipse':[(2.1*cos(2*pi*i/180),sin(2*pi*i/180)) for i in range(180)],
       'star':[((1 if i%2==0 else .5)*cos(pi*i/5-pi/2),(1 if i%2==0 else .5)*sin(pi*i/5-pi/2)) for i in range(10)],
       'cross':[(-1,-3),(1,-3),(1,-1),(3,-1),(3,1),(1,1),(1,3),(-1,3),(-1,1),(-3,1),(-3,-1),(-1,-1)],
       'half':[(cos(pi*i/90),sin(pi*i/90)-.42) for i in range(91)],'hexagon':[(cos(pi*i/3),sin(pi*i/3)) for i in range(6)]}[name]
    P=[]
    for k in range(720):
        a=2*pi*k/720; dx,dy=cos(a),sin(a); best=0
        for (ax,ay),(bx,by) in zip(V,V[1:]+V[:1]):
            ex,ey=bx-ax,by-ay; D=dx*ey-dy*ex
            if abs(D)<1e-12: continue
            t=(ax*ey-ay*ex)/D; w=(ax*dy-ay*dx)/D
            if t>0 and -1e-9<=w<=1+1e-9: best=max(best,t)
        P.append((best*dx,best*dy))
    k=shoe(P)**-.5; return [(a*k,b*k) for a,b in P]
def shoe(P): return abs(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(P,P[1:]+P[:1])))/2
class Area:
    """面積くらべ。正解の発表では、面積を変えずに同じ幅の柱へ変え、高さで比べられるようにする"""
    q='面積が大きいのは？'; say='面積が一番大きいのは、どれ'; hook='広いのは/どっち？'
    def __init__(s,l,rd):
        s.n=n=[2,2,3,3,4][l]; m=[1.45,1.32,1.25,1.18,1.12][l]; s.m=m; base=[62000,62000,44000,44000,44000][l]
        nm=rd.sample(['triangle','square','bar','circle','ellipse','star','cross','half','hexagon'],n); s.ai=rd.randrange(n)
        lo=[1/m]+[rd.uniform(.72,1/m) for _ in range(n-2)]; rd.shuffle(lo); s.S=[]; s.nm=nm  # 1位と2位の差は必ず m 倍
        for i in range(n): s.S.append(base if i==s.ai else base*lo.pop())
        s.P=[[(a*z**.5,b*z**.5) for a,b in star_pts(k)] for k,z in zip(nm,s.S)]
        s.a0=[rd.uniform(0,2*pi) for _ in nm]; s.w=[rd.choice([-1,1])*rd.uniform(.05,.09) for _ in nm]
        s.xy={2:[(-240,-20),(240,-20)],3:[(-240,-200),(240,-200),(0,190)],4:[(-235,-215),(235,-215),(-235,205),(235,205)]}[n]
        s.ans='ABCD'[s.ai]; s.sayans=['エー','ビー','シー','ディー'][s.ai]
        s.bw={2:170,3:125,4:125}[n]; s.bx=[(i-(n-1)/2)*{2:330,3:270,4:225}[n] for i in range(n)]
    def draw(s,x,u):
        f=sm((u-REV)/1.4); y1=370
        for i in range(s.n):
            e=back((u-.4-i*.35)/.8)
            if e<=.01: continue
            a=s.a0[i]+s.w[i]*min(u,REV); X0,Y0=s.xy[i]; hh=s.S[i]/s.bw; x.new_path()
            for k,(px,py) in enumerate(s.P[i]):
                X=X0+(px*cos(a)-py*sin(a))*e; Y=Y0+(px*sin(a)+py*cos(a))*e
                if f>0:
                    t=2*pi*k/720+a; g=min(s.bw/2/max(1e-9,abs(cos(t))),hh/2/max(1e-9,abs(sin(t)))); X+=(s.bx[i]+g*cos(t)-X)*f; Y+=(y1-hh/2+g*sin(t)-Y)*f
                x.line_to(CX+X,CY+Y)
            x.close_path(); on=i==s.ai; col(x,AC if u>=REV and on else (DM if u>=REV else FG)); x.fill()
            bxx,byy=X0+(s.bx[i]-X0)*f,Y0+(y1+62-Y0)*f; k=e
            x.new_path(); x.arc(CX+bxx,CY+byy,42*k,0,7); col(x,AC if u>=REV and on else BGc); x.fill()
            T(x,'ABCD'[i],50,BGc if u>=REV and on else FG,CX+bxx,CY+byy,k)
            if f>=1: T(x,'%d'%round(100*s.S[i]/s.S[s.ai]),64,FG,CX+s.bx[i],CY+y1-hh-50,back((u-REV-1.4)/.5))
        if u>=REV+.6: T(x,'同じ幅にそろえて、高さでくらべると…',44,FG,CX,CY+545,back((u-REV-.6)/.5))
class Spin:
    """どっち回りにも見える立体(点の集まり)。遠近も前後の重なりも描かないので、2つの回り方の画像は完全に同じ。どちらも正解。約15秒の短い動画だけ"""
    q='どっちに回って見える？'; say=''; hook='どっちに/回ってる？'; ans='AもBも'; sayans='どちらも'
    def __init__(s,l,rd):
        g=np.random.default_rng(EP); s.nm={46:'ハート',48:'三日月',50:'いなずま'}.get(EP) or ['星','歯車','階段','ばね'][EP%4]; M=9000; z=lambda *a:np.array(a,float)
        if s.nm in('星','歯車','ハート','三日月','いなずま'):
            if s.nm=='星': V=[((300 if i%2==0 else 130)*cos(pi*i/5-pi/2),(300 if i%2==0 else 130)*sin(pi*i/5-pi/2)) for i in range(10)]; D=70
            elif s.nm=='ハート': V=[(17.5*16*sin(a)**3,-17.5*(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a))-30) for a in [2*pi*i/90 for i in range(90)]]; D=75
            elif s.nm=='三日月':  # 外の円弧と、ずらした内側の円弧
                V=[(290*cos(a)+60,290*sin(a)) for a in [pi*(.3+1.4*i/60) for i in range(61)]]; e0=V[-1]; X0=150; R=math.hypot(e0[0]-X0,e0[1]); q=math.atan2(abs(e0[1]),e0[0]-X0)
                V+=[(X0+R*cos(a),R*sin(a)) for a in [-q-(2*pi-2*q)*i/60 for i in range(1,60)]]; D=75
            elif s.nm=='いなずま': V=[(44,-270),(-150,35),(-22,35),(-66,270),(154,-66),(22,-66),(97,-270)]; D=70
            else: V=[((290 if i%4 in(1,2) else 215)*cos(2*pi*i/32),(290 if i%4 in(1,2) else 215)*sin(2*pi*i/32)) for i in range(32)]; D=75
            V=np.array(V); hole=95 if s.nm=='歯車' else 0; c=[]
            while len(c)<M*.5:
                q=g.uniform(-300,300,2)
                if np.hypot(*q)>hole and cv2.pointPolygonTest(V.astype('f4').reshape(-1,1,2),(float(q[0]),float(q[1])),False)>0: c.append((q[0],q[1],g.choice([-D,D])))
            E=np.roll(V,-1,0)-V; L=np.hypot(*E.T); i=g.choice(len(V),int(M*.38),p=L/L.sum()); t=g.random(len(i))[:,None]; e=V[i]+E[i]*t; c=[np.array(c),np.c_[e,g.uniform(-D,D,len(e))]]
            e=V[i]+E[i]*g.random(len(i))[:,None]; c.append(np.c_[e,g.choice([-D,D],len(e))])
            if hole: a=g.uniform(0,2*pi,1500); c.append(np.c_[hole*np.cos(a),hole*np.sin(a),g.uniform(-D,D,1500)])
            s.P=np.vstack(c)
        elif s.nm=='階段':
            B=[(x_,y_,0) for x_ in range(4) for y_ in range(x_+1)]; Z=130; c=[]; S=set(B)
            for bx,by,bz in B:
                for ax in range(3):
                    for d in(0,1):
                        nb=[bx,by,bz]; nb[ax]+=1 if d else -1
                        if tuple(nb) in S: continue
                        q=g.random((420,3)); q[:140,(ax+1)%3]=np.round(q[:140,(ax+1)%3]); q[140:280,(ax+2)%3]=np.round(q[140:280,(ax+2)%3]); q[:,ax]=d; c.append((q+[bx-2,by-2,bz-.5])*Z)
            s.P=np.vstack(c)*[1,-1,1.5]
        else:
            t=g.uniform(0,1,11000); a=2*pi*4*t; w=g.uniform(0,2*pi,11000); r=185+34*np.cos(w); s.P=np.c_[r*np.cos(a),(t-.5)*480+32*np.sin(w),r*np.sin(a)]
        s.tw=5  # 全体での回転数(整数なので、最後から1コマ目へなめらかにつながる)
    def view(s,b,sg=1,P=None):
        a=sg*2*pi*s.tw*(b/NB); P=s.P if P is None else P; return P[:,0]*cos(a)+P[:,2]*sin(a),P[:,1],-P[:,0]*sin(a)+P[:,2]*cos(a)
    def splat(s,sf,b):
        X,Y,Zz=s.view(b); cue=sm((b-10)/.8)*(1-sm((b-16.4)/.6))-sm((b-17)/.8)*(1-sm((b-23.4)/.6)); near=1/(1+np.exp(-Zz*(1 if cue>0 else -1)/35)); w=1-abs(cue)+abs(cue)*(.07+1.75*near)
        im=np.zeros((H,W),'f4'); px=np.round(CX+X*1.3).astype(int); py=np.round(775+Y*1.3).astype(int)
        for dx in(0,1):
            for dy in(0,1): np.add.at(im,(py+dy,px+dx),w.astype('f4'))
        im=np.clip(im*.8+cv2.GaussianBlur(im,(0,0),2)*1.5+cv2.GaussianBlur(im,(0,0),14)*1.1,0,1)[...,None]
        q=AC if cue>.01 else A2 if cue<-.01 else FG; k=abs(cue); q=np.array([f*(1-k)+a*k for f,a in zip(FG,q)]); sf.flush(); D=np.frombuffer(sf.get_data(),'u1').reshape(H,-1,4); D[:,:W,:3]=(D[:,:W,:3]*(1-im)+im*q[::-1]*255).astype('u1'); sf.mark_dirty()
    def ring(s,x,d,k,q):
        """足もとの輪と矢印。d=1 なら手前が右へ"""
        if k<=.01: return
        Y0=1185; x.save(); x.translate(CX,Y0); x.scale(1,.26)
        x.new_path(); x.arc(0,0,350,pi,2*pi); col(x,q,.22*k); x.set_line_width(10); x.stroke(); x.new_path(); x.arc(0,0,350,0,pi); x.restore(); col(x,q,k); x.set_line_width(16); x.stroke()
        X=CX+d*60; Y=Y0+91; x.new_path(); x.move_to(X+d*52,Y); x.line_to(X-d*30,Y-48); x.line_to(X-d*30,Y+48); x.close_path(); col(x,q,k); x.fill()
    def film(s,sf,x,b,pu):
        s.splat(sf,b); A=sm((b-10)/.8)*(1-sm((b-16.4)/.6)); B_=sm((b-17)/.8)*(1-sm((b-23.4)/.6)); s.ring(x,1,A,AC); s.ring(x,-1,B_,A2)
        if b<24: T(x,s.q,86,FG,540,300)
        else: T(x,'実は、どっちも正解！',92,FG,540,300,back((b-24)/.6) if b<NB-.5 else 1)
        for X0,a_,t_,q,on in((300,'A','手前が右へ →',AC,A),(780,'B','手前が左へ ←',A2,B_)):
            e=1+.1*on; dim=.3 if A+B_-on>.5 else 1; x.push_group(); x.save(); x.translate(X0,1405); x.scale(e,e); x.new_path(); rr(x,-215,-82,430,164,26); col(x,PN); x.fill_preserve(); col(x,q); x.set_line_width(6); x.stroke(); T(x,a_,74,q,0,-30); T(x,t_,44,FG,0,44); x.restore(); x.pop_group_to_source(); x.paint_with_alpha(dim)
        if b>=24: T(x,'最初に見えたのは？コメントで！',60,AC,540,1550,1)
        if b>=24 and EP>=46: T(x,FOLLOW,43,FG,540,1640,1)
        if b>=21: T(x,'音声 HTS Voice "Mei" © 名古屋工業大学 MMDAgent・CC BY 3.0',30,FG,540,205)  # 音声の利用条件。消さない
FOLLOW='毎日、昼と夜に新しい問題！フォローしてね'  # 46番からの短い動画の最後に出す
CLS=dict(track=Track,rot=Rot,gear=Gear,count=Count,laser=Laser,mem=Mem)
o_=list(CLS); CLS['area']=Area; CLS['spin']=Spin  # mix の抽選は前からの6種類だけ。新しい種類は抽選に入れない
if KIND=='mix': rd.shuffle(o_); ks=o_[:5]
else: ks=[KIND]*5
if KIND=='spin': assert SHORT
if SHORT: assert O==0 and KIND!='mix'; PZ=[CLS[KIND]({'count':2,'area':4}.get(KIND,3),rd)]
else: PZ=[CLS[k](l,rd) for l,k in enumerate(ks)]
demo=CLS[ks[2]](2,random.Random(EP+999)); SUB={'count':'5秒で消えます','track':'最後まで目を離さないで','mem':'一度しか光りません'}.get(KIND,'9秒で見抜ける？')
HK={'mix':'頭の体操/じゃない'}.get(KIND,PZ[-1 if SHORT else 2].hook)
if KIND=='mix': HK='全部ちがう/5問テスト'
NAME={'track':'追跡','rot':'回転','gear':'歯車','count':'個数','laser':'反射','mem':'記憶','mix':'総合','area':'面積','spin':'どっち回り'}[KIND]
def bg(x,t):
    x.set_source_rgb(*BGc); x.paint(); x.save(); x.translate(540,CY); a=2*pi*t/TOTAL; col(x,FG,.05)
    if BGST==0:
        x.rotate(a*2)
        for i in range(9): x.move_to(0,0); x.arc(0,0,1500,2*pi*i/9,2*pi*i/9+pi/9); x.close_path()
        x.fill()
    elif BGST==1:
        for i in range(1,8): x.new_path(); x.arc(0,0,i*190,a*(i%3+1)*(1 if i%2 else -1),a*(i%3+1)*(1 if i%2 else -1)+4.4); x.set_line_width(60); x.stroke()
    elif BGST==2:
        for i in range(1,7): ng(x,0,0,i*230,6,a*(2 if i%2 else -2)); x.set_line_width(26); x.stroke()
    else:
        x.rotate(a)
        for i in range(-9,10):
            for j in range(-9,10): x.new_path(); x.arc(i*150,j*150,20,0,7); x.fill()
    x.restore()
EN=O+120; S0={'track':1.2,'mem':1.5}.get(ks[0],3)
def u1(u): return S0+u*(8-S0)/8 if u<8 else u
def short(x,u,pu):
    """1問だけ。最後は別の画面に切り替えず、正解を見せたまま問いかけと音声の表記を重ねる"""
    p=PZ[0]; p.draw(x,u1(u)); q=p.q if not hasattr(p,'q2') or u<11.4 else p.q2; e2=back((u-23)/.6)
    if u<23: T(x,q,min(112,940/len(q)),AC if u<8 else FG,540,300,pu if u<8 else 1)
    else: T(x,'当たった？コメントで！',84,FG,540,300,e2)
    if u<7.4: T(x,SUB,62,FG,540,1475,1-sm((u-7)/.4))
    if ASK<=u<REV: w=1-(u-ASK)/(REV-ASK); x.new_path(); rr(x,190,1475,700,26,13); col(x,PN); x.fill(); x.new_path(); rr(x,190,1475,max(26,700*w),26,13); col(x,AC); x.fill()
    if u>=REV+.1: T(x,'正解 '+(p.sayans if isinstance(p,Gear) else p.ans),92,AC,540,1490,back((u-REV-.1)/.6))
    if u>=23 and EP>=46: T(x,FOLLOW,43,FG,540,1610,e2)
    if u>=21: T(x,'音声 HTS Voice "Mei" © 名古屋工業大学 MMDAgent・CC BY 3.0',30,FG,540,205)  # 音声の利用条件。消さない
def frame(n):
    t=n/FPS; b=t/BT; sf,x=mk(W,H)
    if KIND=='spin': x.set_source_rgb(*BGc); x.paint(); PZ[0].film(sf,x,b,1); return sf
    bg(x,t); pu=1+.025*max(0,cos(2*pi*b))
    if SHORT: short(x,0 if b>NB-.5 else b,pu); return sf
    if O==0 and b>135.5: b=0  # 最後の0.5拍は1コマ目に戻して自然に繰り返す
    if O and (b<8 or b>143.5):
        b2=b if b<8 else 0; o=1-sm((b2-7.6)/.4); 
        if b>143.5: o=sm((b-143.5)/.45)
        x.push_group(); x.save(); x.translate(CX,1010); x.scale(.8,.8); x.translate(-CX,-CY); demo.draw(x,5+b2*.95); x.restore(); x.pop_group_to_source(); x.paint_with_alpha(.95*o)
        put(x,text('ジオメトリー検定 #%02d  %s'%(EP,NAME),46,BGc,0,FG if FG[0]>.5 else FG,24),540,215,o)
        T(x,HK,150 if max(map(len,HK.split('/')))<6 else 124,AC,540,455,o*pu)
        if KIND not in('rot','gear'): T(x,'5問目が本番',62,FG,540,1455,o)
    elif b<EN:
        l=int((b-O)//24); u=(b-O)%24; d0=O==0 and l==0; p=PZ[l]; ex=1-sm((u-23.5)/.5)
        x.save(); x.translate(CX,CY); x.scale(max(.01,ex),max(.01,ex)); x.rotate((1-ex)*2); x.translate(-CX,-CY)
        p.draw(x,u1(u) if d0 else u); x.restore()
        for i in range(5): x.new_path(); ng(x,380+i*80,190,26,6); col(x,AC if i<=l else PN); x.fill()
        q=p.q if not hasattr(p,'q2') or u<11.4 else p.q2
        if d0 and u<8:
            ng_='5問目、たぶん間違えます'; w_=sm((u-5.6)/.4) if HOOK=='neg' else 1; o_n=1-sm((u-5.2)/.4)
            if HOOK=='neg' and o_n>0: T(x,ng_,940/len(ng_),AC,540,300,pu*o_n)
            if w_>0: T(x,q,min(112,940/len(q)),AC,540,300,pu*w_)
            T(x,q if HOOK=='neg' else '5問目が本番',62,FG,540,1475,1-sm((u-(5.2 if HOOK=='neg' else 7))/.4))
        else: T(x,'第%d問'%(l+1) if u<1.6 else q,76 if len(q)<11 else 66,FG,540,300,back(u/.6) if u<1.6 else back((u-1.6)/.6)*ex)
        if ASK<=u<REV: w=1-(u-ASK)/(REV-ASK); x.new_path(); rr(x,190,1475,700,26,13); col(x,PN); x.fill(); x.new_path(); rr(x,190,1475,max(26,700*w),26,13); col(x,AC); x.fill()
        if u>=REV+.1: T(x,'正解 '+p.ans if not isinstance(p,Gear) else '正解 '+p.sayans,92,AC,540,1490,back((u-REV-.1)/.6)*ex)
    else:
        u=b-EN; o=1-sm((u-15)/.5)
        T(x,'何問できた？',130,AC,540,400,back(u/.8)*o*pu)
        for i,(a,r_) in enumerate((('5問','S級'),('4問','A級'),('3問','B級'),('0〜2問','もう1周'))):
            e=back((u-1.2-i*.7)/.6)*o
            if e>.01: x.save(); x.translate(540,640+i*175); x.scale(e,e); x.new_path(); rr(x,-380,-72,760,144,24); col(x,AC if i==0 else PN); x.fill(); T(x,a,72,BGc if i==0 else FG,-215,0); T(x,r_,86,BGc if i==0 else FG,170,0); x.restore()
        T(x,'コメントで自己申告',64,FG,540,1400,back((u-5)/.6)*o)
        if EP!=1 and u>1: put(x,text('音声 HTS Voice "Mei" © 名古屋工業大学 MMDAgent・CC BY 3.0',28,tuple(a*.35+b*.65 for a,b in zip(BGc,FG)),0),540,1500,o)  # 音声の利用条件。消さない
    return sf
def audio(out):
    sr=48000; n=int(round(N/FPS*sr)); rng=np.random.default_rng(EP); B=lambda:np.zeros(n+2*sr); mus,fx,vo=B(),B(),B()
    def add(b,t,s,g): i=int(t*sr); s=s[:len(b)-i]; b[i:i+len(s)]+=s*g
    f=lambda m:440*2**((m-69)/12)
    def pl(m,d,du=.5,dec=9,K=8):
        t=np.arange(int(d*sr))/sr; return sum(np.sin(2*np.pi*f(m)*k*t)*(np.sin(np.pi*k*du)/k) for k in range(1,K+1))*np.exp(-t*dec)*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.01)
    t=np.arange(int(.24*sr))/sr; K=np.sin(2*np.pi*(46*t+9*(1-np.exp(-t*30))/3))*np.exp(-t*14); hp=np.diff(rng.standard_normal(sr),prepend=0); ex=lambda d,k:hp[:int(d*sr)]*np.exp(-np.arange(int(d*sr))/sr*k)
    tr=rd.randint(-4,4); prog=rd.choice([[57,57,53,55],[57,53,60,55],[50,57,53,55],[57,55,53,52]]); mn={57,50,52}; st=rd.randrange(3); pat=[rd.randrange(4) for _ in range(16)]; du=rd.choice([.12,.25,.5]); br=[rd.random()<.55 for _ in range(16)]
    for b in range(NB):
        ro=prog[(b//4)%4]+tr; m3=3 if prog[(b//4)%4] in mn else 4; tri=[0,m3,7,12]; T0=b*BT; u=(b-O)%24 if O<=b<EN else 0; q=O<=b<EN and ASK<=u<REV and KIND!='spin'
        if not q and (st!=1 or b%4!=3): add(mus,T0,K,.55)
        if b%2 and not q: add(mus,T0,ex(.15,28),.1)
        add(mus,T0+BT/2,ex(.05,90),.09)
        if st: add(mus,T0+BT/4,ex(.03,140),.05); add(mus,T0+.75*BT,ex(.03,140),.05)
        if q: add(fx,T0,pl(84,.06,.5,30),.2); add(fx,T0+BT/2,pl(79,.05,.5,30),.1)
        else:
            for k in range(4):
                if [k%2==1,k in(0,3),br[(b%4)*4+k]][st]: add(mus,T0+k*BT/4,pl(ro-24 if ro>52 else ro-12,BT*.3,.5,6,10),.24)
        for k in range(4):
            if br[((b%4)*4+k+5)%16] or st==0: add(mus,T0+k*BT/4,pl(ro+12+tri[pat[(b%4)*4+k]],BT*.6,du,12),.035 if q else .06)
    for i in range(len(PZ) if KIND!='spin' else 0):
        for j,m in enumerate((72,76,79,84)): add(fx,(O+24*i+REV)*BT+j*.05,pl(m,.7,.5,5),.11)
    INTRO={'track':'このコマ、最後まで追えますか？','rot':'回すと同じ形、見抜けますか？','gear':'最後の歯車、どっちに回る？','count':'一瞬で、何個あるか分かりますか？','laser':'この光、どこから出るでしょう？','mem':'光った順番、覚えられますか？','mix':'全部ちがう5問、何問解けますか？','area':'面積が一番大きいのは、どれ？','spin':'これ、どっちに回って見えますか？'}[KIND]
    if HOOK=='neg': INTRO='5問目、たぶん間違えます。'+PZ[0].say
    say=[(.1,INTRO)]
    for i,p in enumerate(PZ): say+=([] if O==0 and i==0 else [((O+24*i)*BT+.05,'第%d問。'%(i+1)+(p.say if i==0 or KIND in('mix','count') else ''))])+[((O+24*i+REV)*BT+.2,'正解は、%s'%p.sayans)]
    for i,p in enumerate(PZ):
        if isinstance(p,Mem): say.append(((O+24*i+11.6)*BT,'%d番目は？'%(p.k+1)))
    say+=[((REV+5.2)*BT,'当たった？コメントで教えて')] if SHORT else [(EN*BT+.1,'何問、できましたか？'),((EN+5)*BT,'正解した数を、コメントで教えてください')]
    if KIND=='spin': say=[(.1,INTRO),(10*BT,'手前が右へ動くと思うと、エー'),(17*BT,'左へ動くと思うと、ビー'),(23.6*BT,'実は、どっちも正解。最初は、どっちだった？')]
    for T0,s in say: v=pyopenjtalk.tts(s,speed=1.15,half_tone=-1)[0]; i=np.where(abs(v)>300)[0]; v=v[i[0]:i[-1]+2000]; add(vo,T0,v/abs(v).max()*.9,1)
    for b in(mus,fx): b[:2*sr]+=b[n:n+2*sr]
    e=np.convolve(np.abs(vo[:n:48]),np.ones(150)/150,'same'); g=np.interp(np.arange(n),np.arange(len(e))*48,1-.5*np.clip(e/.06,0,1))
    Y=np.tanh((vo[:n]+(mus[:n]+fx[:n])*g*.75)*1.05); import scipy.io.wavfile as wf; wf.write(out,sr,(np.stack([Y,Y],1)*32000).astype('i2'))
def video(o):
    p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -crf {24 if KIND=="spin" else 20} -preset veryfast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -threads 1 {o}'.split(),stdin=-1)
    for n in range(N): p.stdin.write(rgb(frame(n)).tobytes())
    p.stdin.close(); assert p.wait()==0
if MODE=='s':
    bs=[0,5,9,12,16,20,25,31] if SHORT else [1,O+5,O+24*2+9,O+24*2+17,O+24*4+6,O+24*4+17,O+24*4+22,EN+8]; ims=[cv2.resize(rgb(frame(int(b*BT*FPS))),(270,480),interpolation=3) for b in bs]; cv2.imwrite(f's{EP}.png',cv2.cvtColor(np.hstack(ims),4))
else:
    v=f'k{EP}.v.mp4'; video(v); audio(f'k{EP}.wav'); o=f'out/ジオメトリー検定_{EP:02d}.mp4'; subprocess.check_call(['ffmpeg','-y','-loglevel','error','-i',v,'-i',f'k{EP}.wav','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',o]); os.remove(v); os.remove(f'k{EP}.wav'); print(EP,KIND,round(TOTAL,1),[p.ans for p in PZ])
