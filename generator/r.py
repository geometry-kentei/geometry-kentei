import cairocffi as c,math,numpy as np,cv2,subprocess,sys,re
from math import pi,sin,cos
from script import L
W,H,FPS,BPM=1080,1920,30,130
BT=60/BPM; TOTAL=144*BT; N=round(TOTAL*FPS)
D=[len(x)/48000 for x in np.load('v.npy',allow_pickle=True)]
gap=(TOTAL-sum(D))/len(D)
S=[];t=.12
for d in D: S.append(t); t+=d+gap
CS=[max(0,s-.3) for s in S]; CS[0]=0; CE=CS[1:]+[TOTAL]
SC={}
for i,l in enumerate(L): SC.setdefault(l[0],CS[i])
INK=(.10,.07,.24);CREAM=(1,.97,.88);YEL=(1,.79,.12);RED=(1,.33,.22);WHT=(1,1,1);GRN=(.12,.72,.42)
h=lambda s:tuple(int(s[i:i+2],16)/255 for i in(0,2,4))
BG=[h('1fa6d8'),h('12b08a'),h('ee4b5e'),h('7b52e0'),h('f07f1c'),h('2f74e8'),h('d9418f')]
WC=[h('ffd23e'),h('ff8f6b'),h('ffd98a'),h('54e0c7'),h('8f6bff'),h('ffb13b'),h('7fe08a')]
F="Noto Sans CJK JP Black"
def mk(w,hh):
    s=c.ImageSurface(c.FORMAT_ARGB32,int(w),int(hh));return s,c.Context(s)
def font(x,z): x.select_font_face(F); x.set_font_size(z)
_x=mk(4,4)[1]
def adv(s,z): font(_x,z); return _x.text_extents(s)[4]
def parts(s): return [(m[1],m[2]) if m[1] else (m[3],None) for m in re.finditer(r'\{(.+?)\|(.+?)\}|([^{]+)',s)]
cache={}
def text(s,z,fill=CREAM,sw=None,box=None,pad=36):
    """multi-line text -> centred surface; '/' = newline, {漢字|かな} = ruby"""
    k=(s,z,fill,sw,box)
    if k in cache: return cache[k]
    sw=z*.2 if sw is None else sw
    ls=[parts(l) for l in s.split('/')]; ru=any(r for l in ls for _,r in l)
    lh=z*(1.52 if ru else 1.2); ws=[sum(adv(a,z) for a,_ in l) for l in ls]
    w=max(ws)+2*pad+sw; hh=lh*len(ls)+pad*1.3+(z*.12 if ru else 0)
    sf,x=mk(w+16,hh+16)
    if box: rr(x,8,8,w,hh,30); x.set_source_rgb(*box); x.fill_preserve(); x.set_source_rgb(*INK); x.set_line_width(8); x.stroke()
    x.set_line_join(c.LINE_JOIN_ROUND)
    for i,l in enumerate(ls):
        px=8+(w-ws[i])/2; y=8+pad*.65+lh*(i+1)-z*.2+(z*.06 if ru else 0)
        for a,r in l:
            for q,qz,qx,qy in [(a,z,px,y)]+([(r,z*.4,px+(adv(a,z)-adv(r,z*.4))/2,y-z*.93)] if r else []):
                font(x,qz); x.move_to(qx,qy); x.text_path(q)
                if sw: x.set_source_rgb(*INK); x.set_line_width(sw*(1 if qz==z else .5)); x.stroke_preserve()
                x.set_source_rgb(*fill); x.fill()
            px+=adv(a,z)
    cache[k]=sf; return sf
def rr(x,a,b,w,hh,r):
    x.new_sub_path(); x.arc(a+w-r,b+r,r,-pi/2,0); x.arc(a+w-r,b+hh-r,r,0,pi/2); x.arc(a+r,b+hh-r,r,pi/2,pi); x.arc(a+r,b+r,r,pi,1.5*pi); x.close_path()
def put(x,sf,cx,cy,s=1,r=0):
    if s<=.01: return
    w,hh=sf.get_width(),sf.get_height()
    x.save(); x.translate(cx,cy); x.rotate(r); x.scale(s,s); x.set_source_surface(sf,-w/2,-hh/2); x.paint(); x.restore()
def fs(x,f,lw=9,line=INK):
    x.set_source_rgb(*f); x.fill_preserve(); x.set_source_rgb(*line); x.set_line_width(lw); x.stroke()
def poly(x,r,n,a=0):
    for i in range(n): x.line_to(r*cos(a+2*pi*i/n),r*sin(a+2*pi*i/n))
    x.close_path()
def back(p):
    p=min(1,max(0,p)); return 1+2.7*(p-1)**3+1.7*(p-1)**2
def coin(x,cx,cy,r,ph):
    s=cos(ph); w=max(.12,abs(s))
    x.save(); x.translate(cx,cy)
    x.save(); x.scale(w,1); x.arc(0,0,r,0,2*pi); x.restore(); fs(x,YEL,r*.16)
    if w>.25:
        x.save(); x.scale(w,1); x.arc(0,0,r*.7,0,2*pi); x.restore(); x.set_source_rgb(1,.62,.05); x.set_line_width(r*.09); x.stroke()
        x.save(); x.scale(w,1); font(x,r*1.05); e=x.text_extents('¥'); x.move_to(-e[0]-e[2]/2,-e[1]-e[3]/2); x.set_source_rgb(*INK); x.show_text('¥'); x.new_path(); x.restore()
    x.restore()
def hero(x,cx,cy,r,a,col=RED,happy=False,sq=1):
    x.new_path()
    x.save(); x.translate(cx,cy); x.scale(2-sq,sq); x.set_line_join(c.LINE_JOIN_ROUND)
    x.save(); x.rotate(a); poly(x,r,6); fs(x,col,r*.15)
    for i in range(6): x.arc(r*.72*cos(pi/3*i),r*.72*sin(pi/3*i),r*.08,0,7); x.set_source_rgba(1,1,1,.75); x.fill()
    x.restore()
    for q in(-1,1):
        if happy: x.arc(q*r*.27,-r*.02,r*.15,pi,0); x.set_source_rgb(*INK); x.set_line_width(r*.1); x.set_line_cap(1); x.stroke()
        else:
            x.arc(q*r*.27,-r*.1,r*.2,0,7); x.set_source_rgb(1,1,1); x.fill(); x.arc(q*r*.27+r*.05,-r*.1,r*.1,0,7); x.set_source_rgb(*INK); x.fill()
    x.arc(0,r*.2,r*.2,0,pi); x.close_path(); x.set_source_rgb(*INK); x.fill(); x.restore()
def rays(x,col,a):
    x.set_source_rgb(*col); x.paint(); x.save(); x.translate(540,900); x.rotate(a)
    for i in range(12): x.move_to(0,0); x.line_to(1500*cos(pi*i/6),1500*sin(pi*i/6)); x.line_to(1500*cos(pi*i/6+pi/12),1500*sin(pi*i/6+pi/12)); x.close_path()
    x.set_source_rgba(1,1,1,.13); x.fill(); x.restore()
CX,CY,R=540,1985,620
def jump(b):  # b in beats; apex on odd beats
    u=((b)%2)-1; return max(0,1-(u/.8)**2),u
def world(x,b,sc,mix):
    th=2*pi*b/24
    col=WC[sc]
    x.save(); x.translate(CX,CY); x.rotate(-th)
    x.arc(0,0,R,0,2*pi); fs(x,col,12)
    for i in range(12):
        a=pi/6*i; x.move_to(0,0); x.arc(0,0,R-70,a,a+pi/12); x.close_path(); x.set_source_rgba(1,1,1,.28); x.fill()
    x.arc(0,0,R-64,0,2*pi); x.set_source_rgb(*INK); x.set_line_width(8); x.stroke()
    for k in range(48): a=pi/24*k; x.arc((R-34)*cos(a),(R-34)*sin(a),8,0,7); x.set_source_rgb(*INK); x.fill()
    x.arc(0,0,250,0,7); fs(x,CREAM,10)
    x.restore()
    for k in range(12):
        off=((2*k+1-b+12)%24)-12   # beats until at top
        if abs(off)>6: continue
        a=2*pi*off/24
        x.save(); x.translate(CX,CY); x.rotate(a); x.translate(0,-R)
        if k%2: # striped barrier
            rr(x,-42,-52,84,58,12); fs(x,CREAM,8); x.save(); rr(x,-38,-48,76,50,9); x.clip()
            for j in range(-2,4): x.move_to(j*36-10,4); x.line_to(j*36+20,-62); x.line_to(j*36+38,-62); x.line_to(j*36+8,4); x.close_path(); x.set_source_rgb(*RED); x.fill()
            x.restore()
        else:
            x.arc(0,2,46,pi,0); x.close_path(); fs(x,GRN,8)
            for q in(-22,20): x.arc(q,-20,8,0,7); x.set_source_rgb(*CREAM); x.fill()
        x.restore()
        rr_=R+56+150
        if off>0: coin(x,CX+rr_*sin(a),CY-rr_*cos(a),40,b*pi/2+k)
        elif off>-.7:
            p=-off/.7
            for j in range(8):
                q=pi/4*j+.3; d=50+90*p; x.move_to(CX+d*cos(q),CY-rr_+d*sin(q)); x.line_to(CX+(d+34*(1-p))*cos(q),CY-rr_+(d+34*(1-p))*sin(q))
            x.set_source_rgb(*YEL); x.set_line_width(12*(1-p)+1); x.set_line_cap(1); x.stroke()
    for j in range(1,6):
        jh,_=jump(b-j*.16); a=-2*pi*j*.16/24*1.4; q=R+56+150*jh
        x.arc(CX+q*sin(a),CY-q*cos(a),34-j*5,0,7); x.set_source_rgba(1,1,1,.55-j*.08); x.fill()
    jh,u=jump(b); sq=1-.16*max(0,1-abs(abs(u)-.9)/.1)
    hero(x,CX,CY-R-56-150*jh,62,b*pi/3*1.5,happy=jh>.6,sq=sq)
def pill(s,col): return text(s,50,CREAM,0,col,30)
def num(v): return str(int(v))
def card(x,i,t,dur):
    """t: secs since card start"""
    st=lambda d,l=.45:min(1,max(0,(t-d)/l))
    pin=1 if i==0 else st(0); po=min(1,max(0,(t-(dur-.18))/.18)) if i<11 or True else 0
    if i==0: s,r=1,0
    else: s,r=back(pin),-(1-pin)**2*pi*1.2
    s*=1-po; r+=po*1.5
    wob=.025*sin(t*2*pi/(BT*4))
    x.save(); x.translate(540,540); x.rotate(r+wob); s*=.95; x.scale(max(s,.001),max(s,.001))
    pop=lambda sf,cx,cy,d,z=1: put(x,sf,cx,cy,z*back(st(d)),-(1-st(d))*2)
    pulse=1+.03*max(0,cos(2*pi*t/BT))
    if i==0:
        coin(x,-265,-215+0,88,t*4); coin(x,265,-215,88,t*4+pi/2); hero(x,0,-215,92,t*3,happy=True)
        put(x,text('ジオメトリーダッシュ',84),0,-55); put(x,text('動画で',120,WHT),0,75); put(x,text('かせげる!?',178,YEL),0,245,pulse)
    if i==1:
        put(x,text('ゲームの公式ルール',72),0,-250)
        x.save(); x.translate(0,40); x.save(); x.rotate(t*.8); 
        for q in range(32): rad=235 if q%2 else 200; x.line_to(rad*cos(pi*q/16),rad*sin(pi*q/16))
        x.close_path(); fs(x,GRN,12); x.restore(); x.restore(); put(x,text('OK!',170,CREAM),0,40,pulse)
    if i==2:
        put(x,text('クリアするのは',84),0,-240)
        for q,(cc,n) in enumerate([(BG[2],'1'),(BG[3],'2'),(BG[4],'3')]):
            e=back(st(.9+q*.3)); a=(1-st(.9+q*.3))*4
            if e>0.01: x.save(); x.translate(-290+290*q,10); x.scale(e,e); x.save(); x.rotate(a+t*.7*(1 if q%2 else -1)); poly(x,130,6); fs(x,cc,12); x.restore(); put(x,text(n,140,YEL),0,-8); x.restore()
        pop(text('3つのステージ',104,YEL),0,235,2.2)
    if i in(3,4,5): put(x,pill('STAGE 1  YouTube',INK),0,-285)
    if i in(6,7): put(x,pill('STAGE 2  TikTok',INK),0,-285)
    if i in(8,9): put(x,pill('STAGE 3  オリジナル',INK),0,-285)
    if i==3:
        put(x,text('チャンネル{登録|とうろく}',88),0,-130); v=round(1000*min(1,max(0,(t-.5)/1.6))); put(x,text(num(v)+'人',230,YEL),0,90,pulse)
    if i==4:
        put(x,text('ショート 90日で',92),0,-150); v=round(2000*min(1,max(0,(t-1.2)/2.4))/20)*20; put(x,text(num(v)+'万回',215,YEL),0,50,pulse)
        put(x,text('2027年2月から 新しく申しこむ人',46,CREAM,0,INK,26),0,250)
    if i==5:
        put(x,text('または 長い動画 1年で',78),0,-150); v=round(8000*min(1,max(0,(t-.4)/1.6))/50)*50; put(x,text(num(v)+'時間',205,YEL),0,60,pulse); put(x,text('こっちでもクリア！',62),0,235)
    if i==6:
        pop(text('フォロワー',72),0,-175,.3); pop(text('1万人',180,YEL),0,-45,.9); pop(text('30日の{再生|さいせい}',72),0,105,2.4); pop(text('10万回',180,YEL),0,245,3)
    if i==7:
        x.arc(-270,50,190,0,7); fs(x,CREAM,16)
        for q in range(12): x.move_to(-270+150*cos(pi*q/6),50+150*sin(pi*q/6)); x.line_to(-270+168*cos(pi*q/6),50+168*sin(pi*q/6))
        x.set_source_rgb(*INK); x.set_line_width(10); x.stroke()
        a=-pi/2+2*pi*t/2.2; x.move_to(-270,50); x.line_to(-270+140*cos(a),50+140*sin(a)); x.set_source_rgb(*RED); x.set_line_width(20); x.set_line_cap(1); x.stroke(); x.arc(-270,50,18,0,7); x.set_source_rgb(*INK); x.fill()
        put(x,text('1分',210,YEL),205,-20,pulse); put(x,text('より長く！',84),205,160)
    if i==8:
        for q,(s1) in enumerate(['人の動画の/コピー','同じような/動画ばかり']):
            y=-85+q*225; put(x,text(s1,68,INK,0,CREAM,40),-110,y)
            e=back(st(1.6+q*1.5)) 
            if e>.01:
                x.save(); x.translate(300,y); x.rotate((1-st(1.6+q*1.5))*5); x.scale(e,e)
                for lw,cc in((62,INK),(38,RED)):
                    x.move_to(-60,-60); x.line_to(60,60); x.move_to(60,-60); x.line_to(-60,60); x.set_line_cap(1); x.set_line_width(lw); x.set_source_rgb(*cc); x.stroke()
                x.restore()
    if i==9:
        for q,(s1,dd) in enumerate([('自分の声',.2),('{攻略|こうりゃく}のコツ',.8),('曲のルール{確認|かくにん}',2.6)]):
            y=-140+q*170; p=st(dd)
            if p>0:
                x.save(); x.translate(-350,y+8); x.rotate((1-p)*5); e=back(p); x.scale(e,e); x.arc(0,0,48,0,7)
                for lw,cc in((44,INK),(24,GRN)): x.arc(0,0,46,0,7); x.set_line_width(lw); x.set_source_rgb(*cc); x.stroke()
                x.restore(); sf=text(s1,82); put(x,sf,-265+sf.get_width()/2*e,y,e)
    if i==10:
        put(x,text('お金の申しこみは',84),0,-250); put(x,text('大人のしごと',140,YEL),0,-110)
        hero(x,-130,150,140,t*.8,BG[4],True); hero(x,140,198,92,-t*1.6,RED,True)
    if i==11:
        x.save(); x.translate(0,-110); x.save(); x.rotate(t*1.4); poly(x,170,6); fs(x,RED,16); x.restore()
        x.move_to(-48,-75); x.line_to(85,0); x.line_to(-48,75); x.close_path(); x.set_line_join(1); fs(x,CREAM,12); x.restore()
        put(x,text('1本目をつくろう！',108,YEL),0,150,pulse); put(x,text('2026年12月に調べた情報です・{非公式|ひこうしき}の解説',34,CREAM,0,INK,22),0,275)
    x.restore()
def frame(n):
    t=n/FPS; b=t/BT; sf,x=mk(W,H)
    i=max(k for k in range(12) if CS[k]<=t+1e-6); sc=L[i][0]; p=(t-SC[sc])/.5
    ra=2*pi*t/TOTAL*2
    if sc and p<1:
        rays(x,BG[sc-1],ra); world(x,b,sc-1,0) if False else None
        x.save(); x.move_to(540,900); q=1-(1-p)**2; x.arc(540,900,1600,-pi/2,-pi/2+2*pi*q); x.close_path(); x.clip(); rays(x,BG[sc],ra); x.restore()
    else: rays(x,BG[sc],ra)
    # loop close: wipe back to scene 0 colour
    pe=(t-(TOTAL-.5))/.5
    if pe>0:
        x.save(); x.move_to(540,900); x.arc(540,900,1600,-pi/2,-pi/2+2*pi*pe); x.close_path(); x.clip(); rays(x,BG[0],ra); x.restore()
    world(x,b,0 if pe>.5 else sc-1 if sc and p<.5 else sc,0)
    card(x,i,t-CS[i],CE[i]-CS[i])
    put(x,text(L[i][2],52,INK,0,CREAM,30),540,985)
    return sf
def rgb(sf): return cv2.cvtColor(np.frombuffer(sf.get_data(),np.uint8).reshape(H,W,4),cv2.COLOR_BGRA2RGB)
if __name__=='__main__':
    if sys.argv[1]=='s':
        import time
        T=[0,.8]+[CE[i]-.5 for i in range(1,12)]+[SC[3]+.2]; ims=[]
        t0=time.time()
        for t in T: ims.append(rgb(frame(int(t*FPS))))
        print((time.time()-t0)/len(T),N,TOTAL,gap,[round(s,2) for s in S])
        ims=[cv2.resize(m,(432,768),interpolation=cv2.INTER_AREA) for m in ims]
        cv2.imwrite('a.png',cv2.cvtColor(np.vstack([np.hstack(ims[:4]),np.hstack(ims[4:8])]),4)); cv2.imwrite('b.png',cv2.cvtColor(np.vstack([np.hstack(ims[6:10]),np.hstack(ims[10:14])]),4))
    else:
        a,e,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -threads 1 tmp_{o}'.split(),stdin=-1)
        for n in range(a,e): p.stdin.write(rgb(frame(n)).tobytes())
        p.stdin.close(); assert p.wait()==0
        import os; os.rename('tmp_'+o,o)
