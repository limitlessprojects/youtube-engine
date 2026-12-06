from dramalib import *
S='/home/claude/lab/src/'
segs=[(5,'arafta_refuses_leave_alone',110.0,8.5,'He "had" to wait for her'),
      (4,'arafta_cant_hide_heat',64.0,7.5,'"Let me help you."'),
      (3,'arafta_cant_hide_feelings',101.5,9.0,'"Does it hurt?"'),
      (2,'arafta_mercan_wont_wake',20.0,9.5,'When she wouldn\'t wake up'),
      (1,'arafta_admitted_jealous',36.0,10.0,'He finally admitted it')]
title=text_img('5 times Ateş couldn\'t hide how he feels',70,1240,BLACK,maxw=940)
credit=text_img('Arafta (official English dub) · GoQuest Media',30,1690,BOLD,stroke=3,fill=(230,230,230))
outro=text_img('Which one got you?',76,1240,BLACK)
def badge(n,label):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    f=F(150,BLACK); s=f'#{n}'; w=d.textlength(s,font=f)
    d.text(((W-w)/2,235),s,font=f,fill=(255,214,92),stroke_width=8,stroke_fill=(0,0,0))
    return Image.alpha_composite(im,text_img(label,56,420,BOLD,maxw=900,stroke=7))
import subprocess
TOT=sum(s[3] for s in segs)
# audio: concat segments with 60ms fades
parts=[]
for i,(n,f,t0,d,l) in enumerate(segs):
    o=f'ra{i}.wav'; subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(t0),'-t',str(d),'-i',S+f+'.mp4','-vn','-ac','2','-ar','48000',
        '-af',f'afade=t=in:d=0.06,afade=t=out:st={d-0.08}:d=0.08',o],check=True); parts.append(o)
open('ra.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','ra.txt','-c','copy','ranked.wav'],check=True)
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','ranked.wav',
   '-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-profile:v','high','-c:a','aac','-b:a','192k',
   '-af',f'loudnorm=I=-14:TP=-1.5,afade=t=out:st={TOT-0.7:.2f}:d=0.7','-shortest','-movflags','+faststart','ranked.mp4'],stdin=subprocess.PIPE)
T=0.0
for i,(n,f,t0,d,l) in enumerate(segs):
    b=badge(n,l); k=0
    for f0 in frames(S+f+'.mp4',t0,d):
        if k>=int(round(d*FPS)): break
        im=Image.fromarray(f0).convert('RGBA')
        if k<2 and i>0: im=Image.blend(im,Image.new('RGBA',(W,H),(255,255,255,255)),0.6 if k==0 else 0.3)
        if k>=3: im=Image.alpha_composite(im,b)
        if T<3.6: im=Image.alpha_composite(im,title)
        if T>TOT-3.0: im=Image.alpha_composite(im,outro)
        im=Image.alpha_composite(im,credit)
        p.stdin.write(np.asarray(im.convert('RGB')).tobytes()); k+=1; T+=1/FPS
p.stdin.close(); p.wait(); print('dur',T)
