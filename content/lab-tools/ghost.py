import numpy as np, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from shotlib import *
SRC='/home/claude/lab/src/mw4_reveal_trailer.mp4'
BOX=(138,804)  # scope letterbox
B=0.6966/2
shots=[(155.3,12*B,0.5,0.72)]   # intro: Ghost walks in, slow-mo, 2 bars
cut=[(104.9,.6),(124.3,.5),(131.0,.45),(133.0,.5),(85.2,.5),(92.5,.52),(116.0,.55),(134.0,.55),(41.0,.5),(125.0,.5),(138.0,.55),(121.0,.5)]
for t,cx in cut: shots.append((t,2*B,1.0,cx))
shots+= [(109.1,2*B,1.0,.42),(144.0,4*B,1.0,.42),(153.9,4*B,0.6,.45)]
ending_hold=1.6
def font(sz): return ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf' if False else '/usr/share/fonts/opentype/inter/Inter-Black.otf' if __import__('os').path.exists('/usr/share/fonts/opentype/inter/Inter-Black.otf') else '/usr/share/fonts/opentype/inter/Inter-Bold.otf',sz)
def text_layer(lines,size,y,tracking=6,alpha=255):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); f=font(size)
    for i,ln in enumerate(lines):
        w=sum(d.textlength(c,font=f)+tracking for c in ln)-tracking; x=(W-w)/2
        for c in ln:
            d.text((x,y+i*size*1.1),c,font=f,fill=(255,255,255,alpha)); x+=d.textlength(c,font=f)+tracking
    sh=im.split()[3].filter(ImageFilter.GaussianBlur(12))
    base=Image.new('RGBA',(W,H),(0,0,0,0)); base.putalpha(sh.point(lambda v:v*0.7))
    return Image.alpha_composite(base,im)
TF=text_layer(['TASK FORCE','141'],118,780,tracking=3)
GH=text_layer(['GHOST.'],170,820,tracking=10)
CR=text_layer(['Footage: Call of Duty: Modern Warfare 4 (Activision)'],30,1660,tracking=1)
dur=sum(s[1] for s in shots)+ending_hold
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss','20.015','-t',str(round(dur+0.3,2)),'-i','/home/claude/lab/music/vandela.wav','-af','afade=t=in:d=0.2,afade=t=out:st=%.2f:d=1.2'%(dur-1.0),'phonk.wav'],check=True)
w=Writer('ghost_raw.mp4')
t=0; drop=12*B; last=None
for i,(t0,d,sp,cx) in enumerate(shots):
    fr=read_shot(SRC,t0,d,sp,cx,BOX)
    for k in range(len(fr)):
        f=grade(punch(fr[k],k,0.10 if i>0 else 0))
        if i==1 and k<2: f=np.clip(f.astype(int)+[170,170,170][k] ,0,255).astype(np.uint8) if k==0 else f
        im=Image.fromarray(f).convert('RGBA')
        if drop<=t<drop+3*B: im=Image.alpha_composite(im,TF)
        if i==len(shots)-1 and k>len(fr)*0.45: im=Image.alpha_composite(im,GH)
        w.write(np.asarray(im.convert('RGB'))); last=im; t+=1/FPS
# end hold: freeze with Ghost text + credit, slow fade
for k in range(int(ending_hold*FPS)):
    im=Image.alpha_composite(last,CR); a=1-max(0,(k-25))/ (ending_hold*FPS-25)*0.85
    w.write((np.asarray(im.convert('RGB'))*a).astype(np.uint8))
w.close()
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i','ghost_raw.mp4','-i','phonk.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k',
                '-af','loudnorm=I=-14:TP=-1.5:LRA=9','-shortest','-movflags','+faststart','ghost_edit.mp4'],check=True)
print('dur',dur)
