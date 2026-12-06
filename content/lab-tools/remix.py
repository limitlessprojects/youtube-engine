import subprocess, sys
M='/home/claude/lab/music/'
def remix(video,song,start,out,orig_gain,music_gain,ratio,fade_in=0.3):
    dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',video],capture_output=True,text=True).stdout)
    fc=(f"[0:a]aresample=48000,volume={orig_gain},asplit=2[o][key];"
        f"[1:a]aresample=48000,atrim={start}:{start+dur},asetpts=PTS-STARTPTS,volume={music_gain},"
        f"afade=t=in:d={fade_in},afade=t=out:st={dur-1.0:.2f}:d=1.0[m];"
        f"[m][key]sidechaincompress=threshold=0.03:ratio={ratio}:attack=15:release=350[md];"
        f"[md][o]amix=inputs=2:normalize=0,alimiter=limit=0.9,loudnorm=I=-14:TP=-1.5:LRA=9[a]")
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',video,'-i',M+song,'-filter_complex',fc,'-map','0:v','-map','[a]',
                    '-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True)
    print('ok',out)
#remix('cod_ranked.mp4','cozes.wav',7.0,'final_cod_ranked.mp4',1.0,0.55,5)
#remix('cod_story.mp4','namira.wav',75.25,'final_cod_story.mp4',1.0,0.6,5)
#remix('emotional.mp4','rasiya.wav',30.0,'final_arafta_emotional.mp4',0.6,0.9,2,fade_in=1.0)
#remix('ranked.mp4','finn.wav',33.0,'final_arafta_ranked.mp4',0.65,0.85,2)
remix('ranked.mp4','finn.wav',33.0,'final_arafta_ranked.mp4',0.8,0.68,3)
