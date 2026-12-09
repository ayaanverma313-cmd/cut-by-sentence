import difflib
import re
import subprocess
import tempfile
from pathlib import Path
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
def ff(args,cwd=None):
    p=subprocess.run([FF,"-nostdin","-hide_banner","-loglevel","error","-y",*map(str,args)],cwd=cwd,capture_output=True,timeout=240)
    if p.returncode: raise ValueError(p.stderr.decode(errors="replace")[-1600:])

def parse_srt(text):
    def seconds(t):
        h,m,s=re.split(":",t.replace(",","."))
        return 3600*int(h)+60*int(m)+float(s)
    cues=[]
    for block in re.split(r"\n\s*\n",text.strip().replace("\r","")):
        lines=block.strip().splitlines()
        if lines and lines[0].strip().isdigit(): lines=lines[1:]
        if len(lines)<2 or "-->" not in lines[0]:raise ValueError("Each SRT cue needs a time range and dialogue.")
        start,end=map(seconds,lines[0].strip().split(" --> "))
        if not 0<=start<end: raise ValueError("Invalid cue boundaries.")
        cues.append((start,end," ".join(lines[1:])))
    return cues

def match(sentence,cues):
    def words(text):return re.findall(r"\w+",text.casefold())
    return max(range(len(cues)),key=lambda i:difflib.SequenceMatcher(None,words(sentence),words(cues[i][2])).ratio())

def render(timeline):
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        for i,(file,start,end) in enumerate(timeline):
            probe=subprocess.run([FF,"-hide_banner","-i",str(file)],capture_output=True).stderr.decode(errors="replace")
            length=re.search(r"Duration: (\d+):(\d+):([\d.]+)",probe)
            if not length:raise ValueError("Cannot determine source duration.")
            h,m,s=map(float,length.groups())
            if not 0<=start<end<=3600*h+60*m+s+0.02:raise ValueError("A selected cue extends beyond its video.")
            args=["-ss",str(start),"-i",str(file)]
            if "Audio:" not in probe:args+=["-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-map","0:v:0","-map","1:a:0"]
            else:args+=["-map","0:v:0","-map","0:a:0"]
            ff(args+["-t",str(end-start),"-vf","scale=720:720:force_original_aspect_ratio=decrease,pad=720:720:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30","-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p","-ar","48000","-ac","2","-c:a","aac",root/f"{i}.mp4"])
        manifest=root/"clips.txt"
        manifest.write_text("".join(f"file '{i}.mp4'\n" for i in range(len(timeline))),encoding="ascii")
        ff(["-f","concat","-safe","1","-i","clips.txt","-c","copy","-movflags","+faststart","edit.mp4"],cwd=root)
        return (root/"edit.mp4").read_bytes()

