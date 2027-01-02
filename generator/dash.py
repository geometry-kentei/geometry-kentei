"""ダッシュ型の試作: python3 dash.py out.mp4 / python3 dash.py --frames 秒,秒 / --check
図形が自動で走り、自分と同じ形の穴を選んで壁を抜ける。図形・色・音はすべて自作。"""
import cairocffi as c,numpy as np,math,subprocess,sys
from math import pi,sin,cos
W,H,FPS,BPM=1080,1920,30,128
BT=60/BPM; F="Noto Sans CJK JP Black"
h=lambda s:tuple(int(s[i:i+2],16)/255 for i in(0,2,4))
BGS=[h(s) for s in('14213d','1b3a4b','2d2250','3a1f3d','402218')]; WALL=[h(s) for s in('3fa7d6','2fbf9b','9b7bf0','ee6c8a','f28c38')]
YEL=h('ffd447');FG=h('fff8e7');GRN=h('5be584');INK=h('0b1020')
# ---- 形(面積をそろえ、重心を原点に) ----
def norm(p):
    p=np.array(p,float); x,y=p[:,0],p[:,1]; x1,y1=np.roll(x,-1),np.roll(y,-1); k=x*y1-x1*y; A=k.sum()/2
    p-=[((x+x1)*k).sum()/6/A,((y+y1)*k).sum()/6/A]; return p/math.sqrt(abs(A))
ng=lambda n:norm([(cos(2*pi*i/n-pi/2),sin(2*pi*i/n-pi/2)) for i in range(n)])
def cells(s):
    """マス目の図('/'区切り)の外周をたどる"""
    C={(i,j) for j,r in enumerate(s.split('/')) for i,ch in enumerate(r) if ch=='#'}; E={}
    for i,j in C:
        for a,b,n in(((i,j),(i+1,j),(i,j-1)),((i+1,j),(i+1,j+1),(i+1,j)),((i+1,j+1),(i,j+1),(i,j+1)),((i,j+1),(i,j),(i-1,j))):
            if n not in C: E[a]=b
    a=min(E); p=[a]; b=E[a]
    while b!=a: p.append(b); b=E[b]
    q=[p[k] for k in range(len(p)) if (p[k][0]-p[k-1][0])*(p[(k+1)%len(p)][1]-p[k][1])-(p[k][1]-p[k-1][1])*(p[(k+1)%len(p)][0]-p[k][0])]
    assert len(p)==len(E); return norm(q)
mir=lambda p:p*[-1,1]
L=cells('#./#./##');T=cells('###/.#.');Fp=cells('.##/##./.#.');P=cells('##/##/#.');X6=cells('##../.###/.#..');Y6=cells('##../.###/..#.')
# (走る形, [(穴の形, 回転度)×3], 正解)
Q=[(ng(3),[(ng(60),0),(ng(4),45),(ng(3),180)],2),
   (ng(6),[(ng(6),30),(ng(5),0),(ng(8),22.5)],0),
   (L,[(mir(L),90),(L,90),(T,0)],1),
   (Fp,[(mir(Fp),180),(P,90),(Fp,270)],2),
   (X6,[(X6,135),(Y6,45),(mir(X6),225)],0)]
RUSH=[0,3,3,3,3];THINK=[6,5,7,8,10];END=11
SC=150
segs=[];b=0
for r,t in zip(RUSH,THINK): segs.append((b,b+r,b+r+t,b+r+t+1)); b+=r+t+1   # 開始, 考える開始, 跳ぶ, 抜ける
EB=b; TB=b+END; TOTAL=TB*BT; N=round(TOTAL*FPS)
# ---- 進んだ距離 ----
FAST,SLOW=850,22; dt=1/240; tt=np.arange(0,TOTAL+1,dt); v=np.full(len(tt),float(FAST))
for s,a,l,e in segs: v[(tt>=a*BT)&(tt<l*BT-.03)]=SLOW
v[tt>(EB+2)*BT]=260
k=np.hanning(31);k/=k.sum(); v=np.convolve(np.pad(v,15,'edge'),k,'valid'); dist=np.concatenate([[0],np.cumsum(v)[:-1]*dt])
S=lambda t:float(np.interp(t,tt,dist))
RX=265;GY=1370;HY=[500,800,1100]
WP=[S(e*BT-.04) for *_,e in segs]
HU=[S((s+1.6)*BT) for s,a,*_ in segs[1:]]+[S((EB+1.6)*BT)]
sm=lambda u:(lambda u:u*u*(3-2*u))(min(1,max(0,u)))
def rot(p,d): a=math.radians(d); return p@np.array([[cos(a),sin(a)],[-sin(a),cos(a)]])
def path(x,p):
    x.move_to(*p[0])
    for q in p[1:]: x.line_to(*q)
    x.close_path()
def T_(x,s,z,col,cx,y,a=1,ol=0):
    x.select_font_face(F); x.set_font_size(z); e=x.text_extents(s); x.move_to(cx-e[4]/2,y); x.text_path(s); x.set_line_join(1)
    if ol: x.set_source_rgba(*INK,a); x.set_line_width(ol); x.stroke_preserve()
    x.set_source_rgba(*col,a); x.fill()
def base(i,ang=0): return rot(Q[i][0],ang)*SC
def rest(i,ang=0): return GY-base(i,ang)[:,1].max()
def frame(t):
    b=t/BT; d=S(t); sf=c.ImageSurface(c.FORMAT_RGB24,W,H); x=c.Context(sf)
    i=next((k for k,s in enumerate(segs) if b<s[3]),5); cur=min(i,4); s=segs[cur]
    mix=sm((b-s[0])/1.5) if i<5 else 1; A=BGS[max(0,cur-1)];B=BGS[cur]; bg=tuple(p+(q-p)*mix for p,q in zip(A,B)); wc=WALL[cur]
    g=c.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,*[q*.75 for q in bg]); g.add_color_stop_rgb(1,*[min(1,q*1.7) for q in bg]); x.set_source(g); x.paint()
    pul=max(0,1-(b%1)*2.2)
    for k in range(9):   # 遠景の輪と多角形
        px=(k*271-d*.18*(1+k%3*.35))%1500-210; py=330+(k*397)%900; r=70+(k*53)%90
        x.save(); x.translate(px,py); x.rotate(d*.0006*(1 if k%2 else -1)); path(x,ng([60,5,6][k%3])*r*1.6); x.set_source_rgba(1,1,1,.055); x.set_line_width(14+4*pul); x.stroke(); x.restore()
    # 地面
    x.rectangle(0,GY,W,H-GY); x.set_source_rgba(*INK,.55); x.fill(); x.rectangle(0,GY,W,10); x.set_source_rgb(*FG); x.fill()
    for k in range(-1,10): px=k*130-d%130; x.rectangle(px,GY+34,70,12); x.set_source_rgba(*FG,.28); x.fill()
    for q in HU:
        px=RX+q-d
        if -100<px<W+100: x.new_sub_path(); x.arc(px,GY,54,pi,2*pi); x.close_path(); x.set_source_rgb(*wc); x.fill_preserve(); x.set_source_rgb(*FG); x.set_line_width(8); x.stroke()
    # 走る形の位置
    up=0;ang=0;y=None
    if i<5:
        cor=Q[i][1][Q[i][2]]; tgt=(cor[1]+180)%360-180
        if b>=s[2]: u=sm((b-s[2])/.72); ang=tgt*u; y=rest(i)+(HY[Q[i][2]]-rest(i))*u
        elif b<s[1]:
            u=b-s[0]; pc=Q[i-1][1][Q[i-1][2]]; 
            if u<.95: w=min(1,u/.95); y=HY[Q[i-1][2]]+(rest(i)-HY[Q[i-1][2]])*w*w
            else:
                w=min(1,max(0,(u-1.05)/1.1)); ang=360*sm(w)
                y=rest(i)-330*4*w*(1-w)*.9
        else: y=rest(i)-10*pul*(1 if b<s[2]-.1 else 0)
        sh=Q[i][0]
    else:
        u=b-EB; sh=Q[4][0]; i_=4; y0=HY[Q[4][2]]
        if u<.95: w=u/.95; y=y0+(rest(4)-y0)*w*w; ang=Q[4][1][Q[4][2]][1]*(1-w)
        else:
            w=min(1,max(0,(u-1.05)/1.1)); ang=360*sm(w); y=rest(4)-330*4*w*(1-w)*.9
            if u>3: q=(u%2)/2; y=rest(4)-120*4*q*(1-q)
    for k in range(7,0,-1):   # 尾
        sp=float(np.interp(t,tt,v))/FAST; x.arc(RX-60-k*34*sp,y+10*sin(k+t*9)*sp,38-k*4,0,7); x.set_source_rgba(*YEL,.30*(1-k/8)*sp); x.fill()
    def runner():
        x.save(); x.translate(RX,y); path(x,rot(sh,ang)*SC*.965); x.set_line_join(1); x.set_source_rgba(*YEL,.25); x.set_line_width(34); x.stroke_preserve() if 1 else 0
        x.set_source_rgb(*YEL); x.fill_preserve(); x.set_source_rgb(*FG); x.set_line_width(7); x.stroke(); x.restore()
    runner()
    # 壁
    for k in range(5):
        wx=RX+WP[k]-d
        if not -260<wx<W+330: continue
        lit=b>=segs[k][2]; co=WALL[k]; top=335
        x.save(); x.push_group(); x.new_path(); x.rectangle(wx-165,top,330,GY-top)
        for j,(p,a) in enumerate(Q[k][1]):
            x.new_sub_path(); path(x,rot(p,a)*SC+[wx,HY[j]])
        x.set_fill_rule(c.FILL_RULE_EVEN_ODD); x.set_source_rgb(*[q*.82 for q in co]); x.fill_preserve(); x.set_source_rgb(*FG); x.set_line_width(7); x.set_line_join(1); x.stroke()
        for j in range(3):
            ok=lit and j==Q[k][2]
            if ok: path(x,rot(Q[k][1][j][0],Q[k][1][j][1])*SC+[wx,HY[j]]); x.set_source_rgb(*GRN); x.set_line_width(18); x.stroke()
            lx=wx-165; x.new_path(); x.arc(lx,HY[j]-95,46,0,7); x.set_source_rgb(*(GRN if ok else FG)); x.fill(); T_(x,'ABC'[j],62,INK,lx,HY[j]-72)
        x.pop_group_to_source(); x.paint(); x.restore()
    if i<5 and b>=s[2] or (b-EB<.5 and i==5) or (0<i<5 and b-s[0]<.4): runner()
    # 抜けた瞬間の粒
    for k,(*_,e) in enumerate(segs):
        u=(b-e)/1.3
        if 0<=u<1:
            for j in range(14):
                a=2*pi*j/14+.2; r=60+340*(1-(1-u)**2); px,py=RX+r*cos(a)-u*120,HY[Q[k][2]]+r*sin(a)
                x.save(); x.translate(px,py); x.rotate(a+u*4); path(x,ng([3,6,5][j%3])*26*(1-u)); x.set_source_rgba(*[GRN,YEL,FG][j%3],1-u); x.fill(); x.restore()
    # 文字
    if i<5:
        T_(x,'同じ形の穴はどれ?',92,FG,540,225,1,16)
        if cur>=2: T_(x,'回すのはOK・裏返しはダメ',50,YEL,540,300,min(1,mix*1.0),10)
        for k in range(5):
            x.arc(540+(k-2)*92,1478,26 if k!=cur else 31,0,7); x.set_source_rgba(*(GRN if k<cur else WALL[k] if k==cur else FG),1 if k<=cur else .25); x.fill(); T_(x,str(k+1),34,INK,540+(k-2)*92,1490)
        if s[1]<=b<s[2]:
            q=1-(b-s[1])/(s[2]-s[1]); x.rectangle(240,1535,600,16); x.set_source_rgba(1,1,1,.18); x.fill(); x.rectangle(240,1535,600*q,16); x.set_source_rgb(*YEL); x.fill()
    else:
        u=b-EB; a=sm((u-.6)/.8)
        T_(x,'何枚目の壁で',96,FG,540,400,a,16); T_(x,'ぶつかった?',140,YEL,540,560,a,20)
        for k in range(5):
            o=sm((u-1.6-k*.3)/.5); cx=540+(k-2)*178
            x.arc(cx,760,70,0,7); x.set_source_rgba(*WALL[k],o); x.fill(); T_(x,'ABC'[Q[k][2]],84,INK,cx,790,o); T_(x,f'{k+1}枚目',36,FG,cx,880,o)
        T_(x,'音声 HTS Voice "Mei" © 名古屋工業大学 MMDAgent・CC BY 3.0',30,FG,540,1500,a)
    return sf
def audio(fn):
    import pyopenjtalk; from scipy.io import wavfile
    R=48000; o=np.zeros(int(TOTAL*R)+R); rng=np.random.default_rng(7)
    def add(t,w,g=1): i=int(t*R); w=w[:max(0,len(o)-i)]; o[i:i+len(w)]+=w*g
    tm=lambda d:np.arange(int(d*R))/R
    def note(m,d,g,t0,kind='p'):
        u=tm(d); f=440*2**((m-69)/12); w=sum(sin_(2*pi*f*n*u)/n**1.3 for n in((1,2,3,4) if kind=='p' else (1,3,5))); add(t0,w*np.exp(-u*(7 if kind=='p' else 3))*np.minimum(1,u*400),g)
    sin_=np.sin; u=tm(.28); kick=sin_(2*pi*(48*u+95*(1-np.exp(-u*28))/28))*np.exp(-u*13)
    hat=np.diff(rng.normal(size=int(.05*R)+1))*np.exp(-tm(.05)*90); cl=rng.normal(size=int(.14*R))*np.exp(-tm(.14)*32)
    think=lambda b:any(a<=b<l for _,a,l,_ in segs)
    ch=[(45,(69,72,76,81)),(41,(65,69,72,77)),(48,(67,72,76,79)),(43,(67,71,74,79))]
    for q in range(TB*2):
        b=q/2; th=think(b); bass,ar=ch[int(b//4)%4]
        if b>=TB-1: break
        if q%2==0: add(b*BT,kick,.55 if not th else .32)
        add((b+.0)*BT,hat,.05 if q%2 else .02)
        if not th and int(b)%2==1 and q%2==0: add(b*BT,cl,.10)
        note(bass-(0 if q%4 else 12)+0,.3,.13,b*BT,'s')
        for z in range(2):
            if not th or z==0: note(ar[(q*2+z*1)%4]+(0 if th else 12*((q//4)%2)),.22,.05 if th else .075,(b+z/4)*BT)
    for s,a,l,e in segs:
        for k in range(3): note(84,.08,.10,(l-3+k)*BT)
        u=tm(BT*.8); add(l*BT,sin_(2*pi*(300*u+900*u*u))*np.hanning(len(u)),.10)
        for k,m in enumerate((76,81,88)): note(m,.5,.15,e*BT+k*.05)
    for w in [(s[0]+1.05) for s in segs[1:]]+[EB+1.05]: u=tm(.16); add(w*BT,sin_(2*pi*(420*u+1500*u*u))*np.exp(-u*14),.16)
    for T0,tx in((.05,'同じ形の穴は、どれ?'),(segs[2][0]*BT+.25,'裏返しは、ダメ。'),(EB*BT+.9,'何枚目の壁で、ぶつかった?')):
        w=pyopenjtalk.tts(tx,speed=1.15,half_tone=-1)[0]; i=np.where(abs(w)>300)[0]; w=w[i[0]:i[-1]+2000]; w=w/abs(w).max(); i=int(T0*R); o[i:i+len(w)]*=.5; add(T0,w,.75)
    o=o[:int(TOTAL*R)]; o[-R//2:]*=np.linspace(1,0,R//2); wavfile.write(fn,R,(np.tanh(o*1.1)*.9*32767).astype('int16'))
def check():
    """描画とは別の計算: 形を画素で塗り、1度ずつ回して、穴との重なり(IoU)の最大を出す"""
    import cv2
    def ras(p): m=np.zeros((400,400),'uint8'); cv2.fillPoly(m,[np.round((p*100+200)*16).astype(int)],1,shift=4); return m>0
    for i,(r,hs,ans) in enumerate(Q):
        v=[max((lambda a,b:(a&b).sum()/(a|b).sum())(ras(rot(r,d)),ras(rot(p,a))) for d in range(0,360)) for p,a in hs]
        ex=[round(float(np.ptp(rot(p,a)*SC,0).max())) for p,a in hs]
        print(i+1,'正解','ABC'[ans],'一致度',[round(float(q),3) for q in v],'大きさ',ex); assert v[ans]>.97 and max(q for j,q in enumerate(v) if j!=ans)<.95
if __name__=='__main__':
    if sys.argv[1]=='--check': check(); print(TOTAL,segs)
    elif sys.argv[1]=='--frames':
        for q in sys.argv[2].split(','): frame(float(q)).write_to_png(f'f_{float(q):05.2f}.png')
    else:
        audio('a.wav')
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr0 -s {W}x{H} -r {FPS} -i - -i a.wav -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -crf 20 -preset veryfast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af loudnorm=I=-14:TP=-1.5 -ar 48000 -c:a aac -b:a 192k -movflags +faststart -shortest {sys.argv[1]}'.split(),stdin=-1)
        for n in range(N): p.stdin.write(bytes(frame(n/FPS).get_data()))
        p.stdin.close(); assert p.wait()==0
