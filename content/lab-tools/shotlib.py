import numpy as np, subprocess
W,H,FPS=1080,1920,30
def read_shot(src,t0,dur,speed=1.0,cx=0.5,box=None,src_wh=(1920,1080)):
    """Return frames (n,H,W,3) uint8: 9:16 crop of src starting t0 lasting dur output seconds at `speed`."""
    sw,sh=src_wh
    y0,ch=box if box else (0,sh)
    cw=int(ch*9/16)//2*2; x=int(np.clip(cx*sw-cw/2,0,sw-cw))
    srcdur=dur*speed
    vf=f"crop={cw}:{ch}:{x}:{y0},setpts=PTS/{speed},fps={FPS},scale={W}:{H}:flags=lanczos,unsharp=5:5:0.6"
    raw=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(t0),'-t',str(srcdur+0.2),'-i',src,'-vf',vf,
                        '-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    n=int(round(dur*FPS)); fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
    if len(fr)<n: fr=np.concatenate([fr,np.repeat(fr[-1:],n-len(fr),0)])
    return fr[:n]
def punch(fr,k,amt=0.09,n=7):
    if k>=n: return fr
    s=1+amt*(1-k/n)**2
    h,w=fr.shape[:2]; ch,cw=int(h/s),int(w/s); y=(h-ch)//2; x=(w-cw)//2
    from PIL import Image
    return np.asarray(Image.fromarray(fr[y:y+ch,x:x+cw]).resize((w,h),Image.BILINEAR))
def grade(fr,contrast=1.12,sat=1.1,teal_orange=0.06):
    f=fr.astype(np.float32)/255
    f=0.5+(f-0.5)*contrast
    l=f.mean(2,keepdims=True); f=l+(f-l)*sat
    sh=(1-l); f[...,2]+=teal_orange*sh[...,0]*0.6; f[...,0]+=teal_orange*l[...,0]*0.5
    return (np.clip(f,0,1)*255).astype(np.uint8)
class Writer:
    def __init__(s,path,audio=None):
        cmd=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-']
        if audio: cmd+=['-i',audio]
        cmd+=['-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-profile:v','high']
        if audio: cmd+=['-c:a','aac','-b:a','192k','-shortest']
        cmd+=['-movflags','+faststart',path]
        s.p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    def write(s,fr): s.p.stdin.write(np.ascontiguousarray(fr).tobytes())
    def close(s): s.p.stdin.close(); s.p.wait()
