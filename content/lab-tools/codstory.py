from cdllib import *
SRC='/home/claude/lab/src/cdl_huke_1v4_mw4.mp4'
# (t0, out_dur, speed, kind, top_text)
plan=[(0.0,3.0,1.0,'play',"His whole team is dead."),
      (3.0,3.0,1.0,'play',"1 vs 4. Round on the line."),
      (6.0,8.2,1.0,'play',"Watch Huke."),
      (14.2,0.9,1.0,'freeze',"TWO DOWN."),
      (14.2,8.1,1.0,'play',"Two left."),
      (22.3,4.0,0.5,'play',"LAST ONE."),
      (24.3,2.4,1.0,'play',"He wins it."),
      (26.7,2.7,1.0,'play','And then he said: "He\'s just a noob."')]
TOT=sum(p[1] for p in plan)
parts=[]
for i,(t0,d,sp,kind,_) in enumerate(plan):
    o=f'cs{i}.wav'
    if kind=='freeze': silence(d,o)
    else: seg_audio(SRC,t0,d,o,sp)
    parts.append(o)
concat(parts,'codstory.wav')
o=Out('cod_story.mp4','codstory.wav')
credit=txt('Clip: Call of Duty League (@CODLeague) · Huke, OpTic Texas',28,1872,BOLD,fill=(170,170,180),stroke=0)
T=0.0
for i,(t0,d,sp,kind,top) in enumerate(plan):
    big=kind=='freeze' or top in ('LAST ONE.',)
    tt=txt(top,110 if big else 56,150 if big else 170,BLACK,fill=(255,214,92) if big else (255,255,255),stroke=8)
    if kind=='freeze':
        fr=next(cdl_frames(SRC,t0,0.05))
        base=canvas(fr)
        for k in range(int(round(d*FPS))):
            g=base.convert('L').convert('RGBA'); s=1+0.04*k/(d*FPS)
            g=g.resize((int(W*s),int(H*s))).crop(((int(W*s)-W)//2,(int(H*s)-H)//2,(int(W*s)-W)//2+W,(int(H*s)-H)//2+H))
            im=Image.alpha_composite(g,tt); im=Image.alpha_composite(im,credit); o.w(im); T+=1/FPS
        continue
    for k,fr in enumerate(cdl_frames(SRC,t0,d,sp)):
        im=canvas(fr); im=Image.alpha_composite(im,tt); im=Image.alpha_composite(im,credit); o.w(im); T+=1/FPS
o.close(); print('dur',T)
