"""python3 generator/make.py 31 60 : 動画 videos/NN.mp4 と posts.json を追加する"""
import sys,os,json,glob,subprocess,shutil
D=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(D)
K=[('最後まで追える?印のコマはどれ','#動体視力'),('回すと同じ形、見抜ける?','#空間認識'),('最後の歯車はどっち回り?','#なぞとき'),('一瞬で何個あるか分かる?','#瞬間記憶'),('この光、どこから出る?','#パズル'),('光った順番、覚えてる?','#記憶力'),('全部ちがう5問、何問解ける?','#頭の体操')]
CR='音声: HTS Voice "Mei" (MMDAgent / 名古屋工業大学) CC BY 3.0'
P=os.path.join(R,'posts.json'); J=json.load(open(P)) if os.path.exists(P) else {}
for e in range(int(sys.argv[1]),int(sys.argv[2])+1):
    n=f'{e:02d}'; v=f'{R}/videos/{n}.mp4'
    if not os.path.exists(v):
        os.makedirs(D+'/out',exist_ok=True); subprocess.check_call([sys.executable,'k.py',str(e)],cwd=D); shutil.move(glob.glob(f'{D}/out/*_{n}.mp4')[0],v)
    t,h=K[(e-1)%7]; tg=f'#脳トレ #クイズ {h} #図形'
    J.setdefault(n,{'video_url':f'https://raw.githubusercontent.com/geometry-kentei/geometry-kentei/main/videos/{n}.mp4','tiktok_caption':f'{t}【ジオメトリー検定 #{n}】\n5問目が本番。何問できたかコメントで教えてください。\n{tg}\n{CR}','youtube_title':f'{t}【ジオメトリー検定 #{n}】 #Shorts','youtube_description':f'5問目が本番。何問できたかコメントで教えてください。\n{tg}\n\n{CR}','tiktok_posted':None,'youtube_posted':None})
json.dump(J,open(P,'w'),ensure_ascii=False,indent=1)
