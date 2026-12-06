import json, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,25
BOLD='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
BLACK='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
def F(sz,b=BOLD): return ImageFont.truetype(b,sz)
def wrap(d,text,f,maxw):
    out=[];cur=''
    for w in text.split():
        t=(cur+' '+w).strip()
        if d.textlength(t,font=f)>maxw and cur: out.append(cur); cur=w
        else: cur=t
    return out+[cur] if cur else out
def text_img(text,size,y,font=BOLD,maxw=900,fill=(255,255,255),stroke=6,box=None):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); f=F(size,font)
    lines=wrap(d,text,f,maxw)
    for i,ln in enumerate(lines):
        w=d.textlength(ln,font=f); x=(W-w)/2; yy=y+i*size*1.18
        if box:
            d.rounded_rectangle([x-24,yy-10,x+w+24,yy+size*1.12],18,fill=box)
        d.text((x,yy),ln,font=f,fill=fill,stroke_width=stroke if not box else 0,stroke_fill=(0,0,0))
    return im
def captions_from(js,t0,t1,maxw=26):
    """chunks of <=maxw chars from whisper word timings, times relative to t0"""
    segs=json.load(open(js)); words=[w for s in segs for w in s['words'] if t0<=w[0]<t1]
    caps=[];cur=[];
    for w in words:
        txt=' '.join(x[2].strip() for x in cur+[w])
        if cur and (len(txt)>maxw or w[0]-cur[-1][1]>0.6):
            caps.append([cur[0][0]-t0,cur[-1][1]-t0,' '.join(x[2].strip() for x in cur)]); cur=[]
        cur.append(w)
    if cur: caps.append([cur[0][0]-t0,cur[-1][1]-t0,' '.join(x[2].strip() for x in cur)])
    for i in range(len(caps)):
        caps[i][1]=max(caps[i][1]+0.25,caps[i][0]+0.9)
        if i+1<len(caps): caps[i][1]=min(caps[i][1],caps[i+1][0]-0.02)
    return caps
def frames(src,t0,dur,vf=None):
    p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-ss',str(t0),'-t',str(dur),'-i',src,'-vf',vf or f'fps={FPS},scale={W}:{H}',
                        '-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    sz=W*H*3
    while True:
        b=p.stdout.read(sz)
        if len(b)<sz: break
        yield np.frombuffer(b,np.uint8).reshape(H,W,3)
    p.wait()
def audio(src,t0,dur,out):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(t0),'-t',str(dur),'-i',src,'-vn','-ac','2','-ar','48000',out],check=True)
