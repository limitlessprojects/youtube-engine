from cdllib import *
S='/home/claude/lab/src/'
segs=[(5,'cdl_8_seconds',0.0,8.2,'8 seconds. Whole team down.'),
      (4,'cdl_blocked_by_beans',0.0,9.0,'Blocked by... beans?'),
      (3,'cdl_surely_not',6.0,11.5,'Half HP. Under 20 seconds.'),
      (2,'cdl_it_wasnt_over',4.5,11.0,'"We still win!"'),
      (1,'cdl_dashy_huke_2v4',10.5,15.0,'Dashy + Huke 2v4')]
TOT=sum(s[3] for s in segs)
parts=[]
for i,(n,f,t0,d,l) in enumerate(segs):
    o=f'ca{i}.wav'; seg_audio(S+f+'.mp4',t0,d,o); parts.append(o)
concat(parts,'codranked.wav')
o=Out('cod_ranked.mp4','codranked.wav')
title=txt('Top 5 clutches of the new CDL season',50,245,BOLD,stroke=6)
credit=txt('Clips: Call of Duty League (@CODLeague)',28,1872,BOLD,fill=(170,170,180),stroke=0)
outro=txt('Did #1 deserve it?',54,245,BLACK,fill=(255,255,255))
T=0.0
for i,(n,f,t0,d,l) in enumerate(segs):
    num=txt(f'#{n}',120,120,BLACK,fill=(255,214,92),stroke=8)
    lab=txt(l,50,245,BOLD,stroke=6)
    for k,fr in enumerate(cdl_frames(S+f+'.mp4',t0,d,mode='cam' if n>=4 else 'band')):
        im=canvas(fr)
        if k<2 and i>0: im=Image.blend(im,Image.new('RGBA',(W,H),(255,255,255,255)),0.55 if k==0 else 0.25)
        im=Image.alpha_composite(im,num)
        if T<3.2: im=Image.alpha_composite(im,title)
        elif T>TOT-3.0: im=Image.alpha_composite(im,outro)
        else: im=Image.alpha_composite(im,lab)
        im=Image.alpha_composite(im,credit); o.w(im); T+=1/FPS
o.close(); print('dur',T)
