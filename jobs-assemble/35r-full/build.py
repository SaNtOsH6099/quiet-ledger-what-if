#!/usr/bin/env python3
"""Build Short 35 — "What If Thumbtacks Never Existed?"
Adapted from build_30.py (short-29-stirrups).

- Narration: narration-dominic-35r-d-norm.wav (54.62s, 48kHz).
  Rides are ALREADY in the mix (mix-35a.py): S5 payoff tilt +1.0 dB
  delivered (+0.97 verified). Norm is STATIC gain + limiter, NOT loudnorm
  dynamic: aresample=48000, volume 1.0023, alimiter=limit=0.82:level=0
  -> -15.99 LUFS / -1.69 dBTP. S5 ride re-verified on the norm (+0.94 dB).
- Items (video-time starts, 23 items, frames rendered on the GitHub
  farm): 01a 0.00, 01b 3.48, 01c 5.58, 02a 7.58, 02b 10.04, 02c 12.64,
  02d 14.52, 03a 17.14, 03b 19.88, 03c 21.96, 03d 23.82, 04a 26.30,
  04b 28.58, 04c 30.68, 04d 32.30, 05a 34.48, 05b 37.26, 05c 39.02,
  05d 41.50, 05e 43.74, 05f 46.84, 05g 48.64, 05h 51.36.
  Video end 54.62.
  On-screen text cards (4, from stills-plan.md, drawtext per build_13.py,
  y=1600 below the caption band, on BOTH cuts):
  02a "1750s", 03a "1888", 04a "1900", 05a "1903".
  All one line (short texts, ~250px at 36px). 1900/1903 are date labels
  for beats whose years are implied ("twelve years later" / "three years
  after that"), not spoken.
  TPAD IS NEEDED (16 v1 lesson): the capture gives each item
  span*30+10 frames, but the xfade needs item i to last until the NEXT
  item's start + 0.25s, and the sentence-boundary silences leave gaps.
  item_pad() computes the hold per item from cfg-manifest-35r.json.
  The hold is the natural visual — the scene holds while the
  narration pauses.
- Captions: captions-35r.ass (29 events, max 2 lines, 80px, shadow-
  only, words present white + gold \\kf from RMS voiced ends —
  the kf-defect fix; digits rule: "12" / "$100,"; "three" stays a word
  per the 30 precedent). Zero sync notes from the generator.

Modes (LOCAL test only — full/clean renders run on the GitHub farm):
  python3 build_35.py test [--item N] [--at S]
      -> renders a 2.5s test clip of item N with captions, extracts
         a frame at clip time S.
  python3 build_35.py full
      -> full captioned render (54.62s)
  python3 build_35.py clean
      -> same render WITHOUT karaoke captions
"""
import subprocess, sys, os, argparse, re

BASE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
XFADE = 0.25
NARR_END = 61.59
NARR_NORM = "narration-dominic-35r-d-norm.wav"
ASS = "captions-35r.ass"

# (start, frames_dir, start_number, manifest_key) — frames are p_000.png (0-indexed)
ITEMS = [
    (0.00, "frames-35r-01", 0, "35r-01"),
    (3.86, "frames-35r-02", 0, "35r-02"),
    (7.58, "frames-35r-03", 0, "35r-03"),
    (9.80, "frames-35r-04", 0, "35r-04"),
    (14.70, "frames-35r-05", 0, "35r-05"),
    (17.52, "frames-35r-06", 0, "35r-06"),
    (19.56, "frames-35r-07", 0, "35r-07"),
    (22.20, "frames-35r-08", 0, "35r-08"),
    (25.36, "frames-35r-09", 0, "35r-09"),
    (28.72, "frames-35r-10", 0, "35r-10"),
    (31.10, "frames-35r-11", 0, "35r-11"),
    (33.22, "frames-35r-12", 0, "35r-12"),
    (34.18, "frames-35r-13", 0, "35r-13"),
    (36.50, "frames-35r-14", 0, "35r-14"),
    (40.20, "frames-35r-15", 0, "35r-15"),
    (42.52, "frames-35r-16", 0, "35r-16"),
    (46.04, "frames-35r-17", 0, "35r-17"),
    (48.20, "frames-35r-18", 0, "35r-18"),
    (50.60, "frames-35r-19", 0, "35r-19"),
    (52.52, "frames-35r-20", 0, "35r-20"),
    (54.64, "frames-35r-21", 0, "35r-21"),
    (55.98, "frames-35r-22", 0, "35r-22"),
    (59.70, "frames-35r-23", 0, "35r-23"),
]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# (start, end, card_id) — card text files written by write_cards()
# Windows sit inside their scene's beat.
CARDS = [
    (10.00, 14.50, "card-1750s"),
    (19.76, 22.00, "card-1888"),
    (28.92, 30.90, "card-1900"),
    (42.72, 45.84, "card-1903"),
]
CARD_TEXT = {
    "card-1750s": ["1750s"],
    "card-1888": ["1888"],
    "card-1900": ["1900"],
    "card-1903": ["1903"],
}


def write_cards():
    d = os.path.join(BASE, "cards")
    os.makedirs(d, exist_ok=True)
    for cid, lines in CARD_TEXT.items():
        for li, text in enumerate(lines):
            p = os.path.join(d, f"{cid}-{li}.txt")
            open(p, "w").write(text + "\n")
    return d


def card_filter(inp, out, card_dir):
    """Append the drawtext card filters to the chain. Returns final label.
    Each card line gets its OWN drawtext (y=1600 + 45*line) — a newline
    inside one textfile renders a tofu box at the end of the line, so
    multi-line cards are never one textfile (v1 defect, fixed here)."""
    cur = inp
    filters = []
    for i, (st, en, cid) in enumerate(CARDS):
        for li in range(len(CARD_TEXT[cid])):
            is_last = (i == len(CARDS) - 1 and li == len(CARD_TEXT[cid]) - 1)
            nxt = out if is_last else f"card{i}_{li}"
            tf = os.path.join(card_dir, f"{cid}-{li}.txt")
            y = 1600 + 45 * li
            filters.append(
                f"[{cur}]drawtext=fontfile={FONT}:textfile={tf}:"
                f"fontsize=36:fontcolor=white:borderw=2:bordercolor=black:"
                f"x=(w-text_w)/2:y={y}:"
                f"enable='between(t,{st},{en})'[{nxt}]")
            cur = nxt
    return filters


def ass_time(t):
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def item_pad(i):
    """Hold-last-frame pad (seconds) so item i lasts until the next item's
    start + XFADE (the transition needs BOTH inputs through its end).
    The capture gives each item span*30+10 frames, but the
    sentence-boundary silences leave gaps — without the pad the xfade
    chain truncates at the first short item (16 v1 build: video ended
    at 7.73s, where item 03's frames ran out). The gap is a narration
    silence, so holding the last frame is the natural visual."""
    import json
    man = json.load(open(os.path.join(BASE, "cfg-manifest-35r.json")))
    st, d, sn, key = ITEMS[i]
    nframes = man[key]["frames"]
    have = nframes / FPS
    end = ITEMS[i + 1][0] + XFADE if i + 1 < len(ITEMS) else NARR_END
    need = end - st
    return max(0.0, need - have)


def build_filtergraph(ass_path=None):
    filters = []
    for i, (st, d, sn, key) in enumerate(ITEMS):
        pad = item_pad(i)
        tpad = f",tpad=stop_duration={pad:.3f}:stop_mode=clone" if pad > 0 else ""
        # stop_mode=clone is REQUIRED: tpad's default stop_mode=add appends
        # BLACK frames for the pad — 26's v2 shipped 7 black holes from this;
        # 27's v2 shipped 4 (7.5s, 22.4s, 38.3s, 47.6s). Clone holds the
        # last frame through the pad instead.
        filters.append(f"[{i}:v]format=yuv420p,settb=AVTB{tpad}[v{i}]")
    prev = "v0"
    for i in range(1, len(ITEMS)):
        off = ITEMS[i][0]
        out = f"x{i}" if i < len(ITEMS) - 1 else "vpre"
        filters.append(f"[{prev}][v{i}]xfade=transition=fade:duration={XFADE}:offset={off}[{out}]")
        prev = out
    # on-screen text cards (both cuts)
    card_dir = write_cards()
    filters.extend(card_filter(prev, "vcard", card_dir))
    prev = "vcard"
    if ass_path:
        filters.append(f"[{prev}]subtitles='{ass_path}'[vout]")
    else:
        filters.append(f"[{prev}]null[vout]")
    return ";".join(filters)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-4000:], file=sys.stderr)
        sys.exit(1)
    return r


def render(out_name, ass_path):
    norm = os.path.join(BASE, NARR_NORM)
    assert os.path.exists(norm), f"missing {norm}"
    if ass_path:
        assert os.path.exists(ass_path), f"missing {ass_path}"
    fg = build_filtergraph(ass_path)
    onscreen = []
    for i in range(len(ITEMS)):
        end = ITEMS[i + 1][0] if i + 1 < len(ITEMS) else NARR_END
        onscreen.append(end - ITEMS[i][0])
    print(f"{len(ITEMS)} items, max on-screen {max(onscreen):.2f}s, total {NARR_END}s")
    for i in range(len(ITEMS)):
        print(f"  pad {ITEMS[i][3]}: {item_pad(i):.3f}s")
    out = os.path.join(BASE, out_name)
    cmd = ["ffmpeg", "-y"]
    for st, d, sn, key in ITEMS:
        cmd += ["-framerate", str(FPS), "-start_number", str(sn),
                "-i", os.path.join(BASE, d, "p_%03d.png")]
    cmd += ["-i", norm]
    cmd += ["-filter_complex", fg,
            "-map", "[vout]", "-map", f"{len(ITEMS)}:a",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "192k", "-t", str(NARR_END),
            "-crf", "19", "-movflags", "+faststart", out]
    run(cmd)
    print(f"Done: {out}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["test", "full", "clean"])
    ap.add_argument("--item", type=int, default=0)
    ap.add_argument("--at", type=float, default=1.0)
    args = ap.parse_args()

    if args.mode == "test":
        ass_path = os.path.join(BASE, ASS)
        assert os.path.exists(ass_path)
        shift = ITEMS[args.item][0]
        shifted = os.path.join(BASE, f"captions-test-35r-shifted-item{args.item}.ass")
        txt = open(ass_path).read()

        def parse(t):
            h, mi, s = t.split(":")
            return int(h) * 3600 + int(mi) * 60 + float(s)

        out_lines = []
        for line in txt.splitlines():
            m = re.match(r"(Dialogue: 0,)(\d+:\d\d:\d\d\.\d\d),(\d+:\d\d:\d\d\.\d\d),(.*)$", line)
            if not m:
                out_lines.append(line)
                continue
            ne = parse(m.group(3)) - shift
            if ne <= 0:
                continue
            ns = max(0.0, parse(m.group(2)) - shift)
            out_lines.append(f"{m.group(1)}{ass_time(ns)},{ass_time(ne)},{m.group(4)}")
        open(shifted, "w").write("\n".join(out_lines) + "\n")
        st, d, sn, key = ITEMS[args.item]
        vf = [f"[0:v]format=yuv420p,settb=AVTB[v0]"]
        vf.append(f"[v0]subtitles='{shifted}'[vout]")
        out = os.path.join(BASE, f"test-clip-35r-item{args.item}.mp4")
        run(["ffmpeg", "-y", "-framerate", "30", "-start_number", str(sn),
             "-i", os.path.join(BASE, d, "p_%03d.png"),
             "-filter_complex", ";".join(vf), "-map", "[vout]",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
             "-t", "2.5", "-crf", "19", out])
        frame = os.path.join(BASE, f"test-frame-35r-item{args.item}.png")
        run(["ffmpeg", "-y", "-ss", str(args.at), "-i", out,
             "-frames:v", "1", frame])
        print(f"test frame: {frame} (absolute {shift + args.at:.2f}s)")
        return

    if args.mode == "full":
        render("35 - What If Thumbtacks Never Existed? (v2).mp4",
               os.path.join(BASE, ASS))
        return

    if args.mode == "clean":
        render("35 - What If Thumbtacks Never Existed? (clean v2).mp4",
               None)
        return


if __name__ == "__main__":
    main()
