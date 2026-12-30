"""python3 generator/make.py 31 60 [種類,種類,...] [direct] : 動画 videos/NN.mp4 と posts.json を追加する
種類を省くと番号順(track,rot,gear,count,laser,mem,mix)。指定すると順に繰り返す。新しい種類は k.py の CLS/HK/NAME/INTRO と下の K に足す。
4つ目に direct と書くと、表紙なしで1コマ目から第1問が始まる(posts.json の hook に残る)。省くと従来どおり表紙あり。
neg と書くと、direct と同じ作りで、冒頭の約3秒の見出しと声が「5問目、たぶん間違えます」になる(言葉は k.py の ng_ と INTRO)。"""
import sys,os,json,glob,subprocess,shutil
D=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(D)
KS=['track','rot','gear','count','laser','mem','mix']
K=dict(zip(KS,[('最後まで追える?印のコマはどれ','#動体視力'),('回すと同じ形、見抜ける?','#空間認識'),('最後の歯車はどっち回り?','#なぞとき'),('一瞬で何個あるか分かる?','#瞬間記憶'),('この光、どこから出る?','#パズル'),('光った順番、覚えてる?','#記憶力'),('全部ちがう5問、何問解ける?','#頭の体操')]))
SEL=sys.argv[3].split(',') if len(sys.argv)>3 and sys.argv[3] else None; HOOK=sys.argv[4] if len(sys.argv)>4 else 'title'
K['area']=('面積が一番大きいのはどれ?','#錯覚')  # 番号順の7種類(KS)には入れない。種類に area と書いたときだけ作る
# 音声のクレジットは動画の最後の画面(k.py)と YouTube の説明文に入れる。TikTok の投稿文には入れない(見栄えのため、利用者の希望)
CR='音声: HTS Voice "Mei" (MMDAgent / 名古屋工業大学) CC BY 3.0'
P=os.path.join(R,'posts.json'); J=json.load(open(P)) if os.path.exists(P) else {}
for e in range(int(sys.argv[1]),int(sys.argv[2])+1):
    n=f'{e:02d}'; hk=J.get(n,{}).get('hook',HOOK); k=SEL[(e-int(sys.argv[1]))%len(SEL)] if SEL else KS[(e-1)%7]; v=f'{R}/videos/{n}.mp4'
    if not os.path.exists(v):
        os.makedirs(D+'/out',exist_ok=True); subprocess.check_call([sys.executable,'k.py',str(e)],cwd=D,env={**os.environ,'KIND':k,'HOOK':hk}); shutil.move(glob.glob(f'{D}/out/*_{n}.mp4')[0],v)
    t,h=K[k]; tg=f'#脳トレ #クイズ {h} #図形'
    J.setdefault(n,{'kind':k,'video_url':f'https://raw.githubusercontent.com/geometry-kentei/geometry-kentei/main/videos/{n}.mp4','tiktok_caption':f'{t}【ジオメトリー検定 #{n}】\n5問目が本番。何問できたかコメントで教えてください。\n{tg}','youtube_title':f'{t}【ジオメトリー検定 #{n}】 #Shorts','youtube_description':f'5問目が本番。何問できたかコメントで教えてください。\n{tg}\n\n{CR}','tiktok_posted':None,'youtube_posted':None,**({'hook':hk} if hk!='title' else {})})
json.dump(J,open(P,'w'),ensure_ascii=False,indent=1)
