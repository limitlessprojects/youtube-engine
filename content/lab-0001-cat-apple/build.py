from PIL import Image, ImageDraw, ImageFont
import subprocess
W,H=1080,1920; SRC='/mnt/user-data/uploads/4028f34a-250311.mp4'
B='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
M='/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
bg=Image.new('RGB',(W,H),(242,242,245)); d=ImageDraw.Draw(bg)
def ctext(dr,y,s,f,fill):
    w=dr.textlength(s,font=f); dr.text(((W-w)/2,y),s,font=f,fill=fill)
ctext(d,300,'Someone made',ImageFont.truetype(B,92),(20,20,22))
ctext(d,405,'a cat into an',ImageFont.truetype(B,92),(20,20,22))
ctext(d,510,'Apple ad 🍎'.replace(' 🍎',''),ImageFont.truetype(B,92),(20,20,22))
ctext(d,1650,'Credit: Apple Labs',ImageFont.truetype(M,38),(110,110,118))
bg.save('bg.png')
caps=[(0.9,2.8,'Terrible eyesight range'),(3.0,4.9,'Comes with crispy ears'),
      (5.0,8.3,'Dual-ear sensors. Always listening.'),(10.4,12.8,'Big temper. Foul mouth.'),
      (13.0,17.6,'Scratches with zero lag.\nBites with zero dropped frames.'),
      (20.4,25.0,'Mi Duo. Relaxed.\nBorn professional.')]
f=ImageFont.truetype(B,54)
inputs=['-i','bg.png','-i',SRC]; fc='[1:v]scale=1080:608,setsar=1,fps=30[v];[0:v][v]overlay=0:656[b0]'
last='b0'
for i,(a,b,s) in enumerate(caps):
    im=Image.new('RGBA',(W,220),(0,0,0,0)); dr=ImageDraw.Draw(im)
    for j,ln in enumerate(s.split('\n')):
        w=dr.textlength(ln,font=f); dr.text(((W-w)/2,10+j*72),ln,font=f,fill=(20,20,22))
    im.save(f'c{i}.png'); inputs+=['-i',f'c{i}.png']
    fc+=f';[{last}][{i+2}:v]overlay=0:1310:enable=\'between(t,{a},{b})\'[b{i+1}]'; last=f'b{i+1}'
cmd=['ffmpeg','-nostdin','-v','error','-y','-loop','1','-t','27.5']+inputs[0:0]
cmd=['ffmpeg','-nostdin','-v','error','-y','-loop','1','-i','bg.png','-i',SRC]
for i in range(len(caps)): cmd+=['-loop','1','-i',f'c{i}.png']
cmd+=['-filter_complex',fc+f';[{last}]format=yuv420p[out]','-map','[out]','-map','1:a',
      '-t','27.5','-r','30','-c:v','libx264','-preset','veryfast','-crf','19','-profile:v','high',
      '-c:a','aac','-b:a','192k','-af','loudnorm=I=-14:TP=-1.5','-movflags','+faststart','cat_apple_ad.mp4']
subprocess.run(cmd,check=True); print('ok')
