#!/usr/bin/env python3
"""Build 37 Shark Teeth REVAMP v2. Hook clip 0-3.70 + 24 farm scenes
(scene1 frames from 3.70s). Norm 67.84s -16.13 LUFS TP -1.70 alimiter level=0.
Captions captions-37r.ass 32 events digits kf voiced ends. Cards y1600."""
import subprocess,sys,os,json
BASE=os.path.dirname(os.path.abspath(__file__))
FPS=30;XFADE=0.25;NARR_END=67.84
NORM="narration-37r-norm.wav";ASS="captions-37r.ass"
MAN=json.load(open(os.path.join(BASE,"cfg-manifest-revamp.json")))
# (start,kind,ref,start_frame)
ITEMS=[(0.00,"hook","hook.mp4",0),(3.70,"frames","37r-01",111)]+[
    (MAN[j]["start"],"frames",j,0) for j in sorted(MAN) if j!="37r-01"]
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
CARDS=[(53.6,57.4,"30 volunteers"),(57.9,61.9,"24 children")]
def item_pad(i):
    st,kind,ref,sf=ITEMS[i]
    have=(3.95 if kind=="hook" else (MAN[ref]["frames"]-sf)/FPS)
    end=ITEMS[i+1][0]+XFADE if i+1<len(ITEMS) else NARR_END
    return max(0.0,(end-st)-have)
def graph(ass_path):
    f=[]
    for i,(st,kind,ref,sf) in enumerate(ITEMS):
        pad=item_pad(i)
        tpad=f",tpad=stop_duration={pad:.3f}:stop_mode=clone" if pad>0 else ""
        if kind=="hook":
            f.append(f"[{i}:v]scale=1080:1920,fps={FPS},trim=duration=3.95,setpts=PTS-STARTPTS,format=yuv420p,settb=AVTB{tpad}[v{i}]")
        else:
            f.append(f"[{i}:v]format=yuv420p,settb=AVTB{tpad}[v{i}]")
    prev="v0"
    for i in range(1,len(ITEMS)):
        out=f"x{i}" if i<len(ITEMS)-1 else "vpre"
        f.append(f"[{prev}][v{i}]xfade=transition=fade:duration={XFADE}:offset={ITEMS[i][0]}[{out}]")
        prev=out
    card_dir=os.path.join(BASE,"cards");os.makedirs(card_dir,exist_ok=True)
    for i,(st,en,text) in enumerate(CARDS):
        tf=os.path.join(card_dir,f"card37r-{i}.txt");open(tf,"w").write(text+"\n")
        nxt="vcard" if i==len(CARDS)-1 else f"card{i}"
        f.append(f"[{prev}]drawtext=fontfile={FONT}:textfile={tf}:fontsize=36:fontcolor=white:borderw=2:bordercolor=black:x=(w-text_w)/2:y=1600:enable='between(t,{st},{en})'[{nxt}]")
        prev=nxt
    f.append(f"[{prev}]subtitles='{ass_path}'[vout]" if ass_path else f"[{prev}]null[vout]")
    return ";".join(f)
def render(out_name,ass_path):
    cmd=["ffmpeg","-y","-i",os.path.join(BASE,"hook.mp4")]
    for st,kind,ref,sf in ITEMS[1:]:
        cmd+=["-framerate",str(FPS),"-start_number",str(sf),"-i",os.path.join(BASE,f"frames-{ref}","p_%03d.png")]
    cmd+=["-i",os.path.join(BASE,NORM)]
    cmd+=["-filter_complex",graph(ass_path),"-map","[vout]","-map",f"{len(ITEMS)}:a","-c:v","libx264","-pix_fmt","yuv420p","-r",str(FPS),"-c:a","aac","-b:a","192k","-t",str(NARR_END),"-crf","19","-movflags","+faststart",os.path.join(BASE,out_name)]
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode!=0:
        print(r.stderr[-4000:],file=sys.stderr);sys.exit(1)
    print("Done:",out_name)
if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="full":render("37 - What If Your Teeth Replaced Themselves Like a Shark's? v2.mp4",os.path.join(BASE,ASS))
    elif mode=="clean":render("37 - What If Your Teeth Replaced Themselves Like a Shark's? v2 (clean).mp4",None)
    else:sys.exit(2)
