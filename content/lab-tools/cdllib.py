import subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from dramalib import F, BOLD, BLACK, wrap
W,H,FPS=1080,1920,30
Y0,CH,PLACE=170,1470,300
BG=(11,11,16)
def cdl_frames(src,t0,dur,speed=1.0,mode='cam'):
    if mode=='band':
        vf=(f"setpts=PTS/{speed},fps={FPS},crop=1080:608:0:655,split[a][b];"
            f"[a]scale=-2:1920,crop=1080:1920,boxblur=30:3,eq=brightness=-0.22:saturation=0.8[bg];"
            f"[b]crop=800:608:140:0,scale=1080:821[fg];[bg][fg]overlay=0:520,crop=1080:{CH}:0:{PLACE}")
    else:
        vf=f"setpts=PTS/{speed},fps={FPS},crop=1080:{CH}:0:{Y0}"
    p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-ss',str(t0),'-t',str(dur*speed+0.1),'-i',src,'-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    sz=1080*CH*3; n=int(round(dur*FPS)); k=0; last=None
    while k<n:
        b=p.stdout.read(sz)
        if len(b)<sz: break
        last=np.frombuffer(b,np.uint8).reshape(CH,1080,3); yield last; k+=1
    p.kill()
    while k<n and last is not None: yield last; k+=1
def canvas(fr):
    c=Image.new('RGB',(W,H),BG); c.paste(Image.fromarray(fr),(0,PLACE)); return c.convert('RGBA')
def txt(text,size,y,font=BLACK,fill=(255,255,255),stroke=7,maxw=960,align='c'):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); f=F(size,font)
    for i,ln in enumerate(wrap(d,text,f,maxw)):
        w=d.textlength(ln,font=f); x=(W-w)/2
        d.text((x,y+i*size*1.15),ln,font=f,fill=fill,stroke_width=stroke,stroke_fill=(0,0,0))
    return im
class Out:
    def __init__(s,path,audio):
        s.p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',audio,
          '-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-profile:v','high','-c:a','aac','-b:a','192k',
          '-af','loudnorm=I=-14:TP=-1.5','-shortest','-movflags','+faststart',path],stdin=subprocess.PIPE)
    def w(s,im): s.p.stdin.write(np.asarray(im.convert('RGB')).tobytes())
    def close(s): s.p.stdin.close(); s.p.wait()
def seg_audio(src,t0,dur,out,speed=1.0):
    af=f'atempo={speed}' if speed!=1.0 else 'anull'
    if speed<0.5: af=f'atempo=0.5,atempo={speed/0.5}'
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(t0),'-t',str(dur*speed),'-i',src,'-vn','-ac','2','-ar','48000','-af',af+f',apad=whole_dur={dur}','-t',str(dur),out],check=True)
def silence(dur,out):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-t',str(dur),out],check=True)
def concat(parts,out):
    open('cc.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','cc.txt','-c:a','pcm_s16le',out],check=True)
