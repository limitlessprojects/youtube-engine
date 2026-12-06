from dramalib import *
SRC='/home/claude/lab/src/arafta_ates_risked_life.mp4'; JS=SRC.replace('.mp4','.json')
T0,DUR=86.0,44.8
caps=captions_from(JS,T0,T0+DUR)
hook=text_img('He never talks about his childhood.',78,300,BLACK,maxw=920)
hook2=text_img('Until tonight.',78,300+92*2+10,BLACK,maxw=920)
outro=text_img('Would you forgive him?',76,300,BLACK)
credit=text_img('Arafta (official English dub) · GoQuest Media',30,1690,BOLD,stroke=3,fill=(230,230,230))
capims=[]
fr=frames(SRC,T0,DUR); audio(SRC,T0,DUR,'emo.wav')
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','emo.wav',
   '-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-profile:v','high','-c:a','aac','-b:a','192k',
   '-af','loudnorm=I=-14:TP=-1.5,afade=t=out:st=%.2f:d=0.8'%(DUR-0.8),'-shortest','-movflags','+faststart','emotional.mp4'],stdin=subprocess.PIPE)
n=0
for k,f0 in enumerate(fr):
    n+=1; t=k/FPS; im=Image.fromarray(f0).convert('RGBA')
    if t<4.2: im=Image.alpha_composite(im,hook)
    if 1.6<t<4.2: im=Image.alpha_composite(im,hook2)
    if t>DUR-3.2: im=Image.alpha_composite(im,outro)
    for a,b,c in capims:
        if a<=t<b: im=Image.alpha_composite(im,c)
    im=Image.alpha_composite(im,credit)
    a=1.0 if t<DUR-0.8 else (DUR-t)/0.8
    p.stdin.write((np.asarray(im.convert('RGB'))*a).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print(len(caps),'caps', n/FPS)
