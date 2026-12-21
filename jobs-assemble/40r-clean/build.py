#!/usr/bin/env python3
"""Build 40 Radio Waves REVAMP v2. Hook clip 0-4.10 (4.00s + clone hold) + 19 farm scenes.
Narration norm 64.04s (-16.02 LUFS, TP -1.89, alimiter level=0).
Captions captions-revamp-40.ass (29 events, digits 27/3/5, kf at RMS voiced ends).
Cards: 27 kilometres over hook, 5 million times longer on R04. tpad clone."""
import subprocess, sys, os, json
BASE = os.path.dirname(os.path.abspath(__file__))
FPS = 30; XFADE = 0.25; NARR_END = 64.04
NORM = "narration-revamp-40r-a-norm.wav"; ASS = "captions-revamp-40.ass"
MAN = json.load(open(os.path.join(BASE, "cfg-manifest-revamp40.json")))
# (start, kind, ref) kind hook|frames
ITEMS = [(0.00, "hook", "hook.mp4")] + [
    (MAN[j]["start"], "frames", j) for j in sorted(MAN)]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
CARDS = [(0.50, 3.60, "27 kilometres"), (15.90, 18.20, "5 million times longer")]

def item_pad(i):
    st, kind, ref = ITEMS[i]
    have = (4.00 if kind == "hook" else MAN[ref]["frames"] / FPS)
    end = ITEMS[i + 1][0] + XFADE if i + 1 < len(ITEMS) else NARR_END
    return max(0.0, (end - st) - have)

def graph(ass_path):
    f = []
    for i, (st, kind, ref) in enumerate(ITEMS):
        pad = item_pad(i)
        tpad = f",tpad=stop_duration={pad:.3f}:stop_mode=clone" if pad > 0 else ""
        if kind == "hook":
            f.append(f"[{i}:v]scale=1080:1920,fps={FPS},trim=duration=4.00,"
                     f"setpts=PTS-STARTPTS,format=yuv420p,settb=AVTB{tpad}[v{i}]")
        else:
            f.append(f"[{i}:v]format=yuv420p,settb=AVTB{tpad}[v{i}]")
    prev = "v0"
    for i in range(1, len(ITEMS)):
        out = f"x{i}" if i < len(ITEMS) - 1 else "vpre"
        f.append(f"[{prev}][v{i}]xfade=transition=fade:duration={XFADE}:"
                 f"offset={ITEMS[i][0]}[{out}]")
        prev = out
    card_dir = os.path.join(BASE, "cards"); os.makedirs(card_dir, exist_ok=True)
    for i, (st, en, text) in enumerate(CARDS):
        tf = os.path.join(card_dir, f"card40r-{i}.txt")
        open(tf, "w").write(text + "\n")
        nxt = "vcard" if i == len(CARDS) - 1 else f"card{i}"
        f.append(f"[{prev}]drawtext=fontfile={FONT}:textfile={tf}:fontsize=36:"
                 f"fontcolor=white:borderw=2:bordercolor=black:"
                 f"x=(w-text_w)/2:y=1600:enable='between(t,{st},{en})'[{nxt}]")
        prev = nxt
    src = "vcard" if CARDS else prev
    f.append(f"[{src}]subtitles='{ass_path}'[vout]" if ass_path
             else f"[{src}]null[vout]")
    return ";".join(f)

def render(out_name, ass_path):
    cmd = ["ffmpeg", "-y", "-i", os.path.join(BASE, "hook.mp4")]
    for st, kind, ref in ITEMS[1:]:
        cmd += ["-framerate", str(FPS), "-start_number", "0",
                "-i", os.path.join(BASE, f"frames-{ref}", "p_%03d.png")]
    cmd += ["-i", os.path.join(BASE, NORM)]
    cmd += ["-filter_complex", graph(ass_path), "-map", "[vout]",
            "-map", f"{len(ITEMS)}:a", "-c:v", "libx264", "-pix_fmt",
            "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k",
            "-t", str(NARR_END), "-crf", "19", "-movflags", "+faststart",
            os.path.join(BASE, out_name)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-4000:], file=sys.stderr); sys.exit(1)
    print("Done:", out_name)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "full":
        render("40 - What If You Could See Radio Waves? (v2).mp4",
               os.path.join(BASE, ASS))
    elif mode == "clean":
        render("40 - What If You Could See Radio Waves? (clean v2).mp4", None)
    else:
        sys.exit(2)
