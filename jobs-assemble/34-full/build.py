#!/usr/bin/env python3
"""Build Short 34 — "What If Handkerchiefs Never Existed?"
Adapted from build_30.py (short-29-stirrups).

- Narration: narration-dominic-34a-norm.wav (56.87s, 48kHz).
  The "killed" ride (+2.0 dB) is ALREADY in the mix (mix-34a.py). Norm is
  STATIC gain + limiter, NOT loudnorm dynamic: aresample=48000,
  volume=1.1027 (+0.85 dB, mix measured -16.85 LUFS),
  alimiter=limit=0.82:level=0 -> -16.04 LUFS / -1.70 dBTP.
  Ride re-verified on the norm (+2.05 dB vs trim, target +2.00).
- Items (video-time starts, 26 items, frames rendered on the GitHub
  farm): 01a 0.00, 01b 2.10, 01c 4.20, 01d 6.32, 01e 8.29, 01f 10.66,
  01g 12.62, 02a 14.32, 02b 16.61, 02c 18.65, 02d 21.28, 02e 24.02,
  02f 25.96, 03a 27.26, 03b 29.97, 03c 32.87, 03d 34.58, 04a 36.20,
  04b 38.66, 04c 40.02, 04d 42.64, 04e 45.00, 04f 47.06, 04g 49.12,
  05a 51.61, 05b 54.74. Video end 56.87.
  On-screen text cards (3, from stills-plan.md, drawtext per build_13.py,
  y=1600 below the caption band, on BOTH cuts):
  01d "1000 BC", 02c "2 June 1785", 04a "1924".
  All one line. Windows sit inside their scene's beat, covering the
  spoken date.
  TPAD IS NEEDED (16 v1 lesson): the capture gives each item
  span*30+10 frames, but the xfade needs item i to last until the NEXT
  item's start + 0.25s, and the sentence-boundary silences leave gaps.
  item_pad() computes the hold per item from cfg-manifest-34.json.
  The hold is the natural visual — the scene holds while the
  narration pauses.
- Captions: captions-34.ass (28 events, max 2 lines, 80px, shadow-
  only, words present white + gold \\kf from RMS voiced ends —
  the kf-defect fix; digits rule: "3,000" / "1,000 bc" / "2 june 1785," /
  "1924" / "1930,"). Zero sync notes from the generator.
Modes (LOCAL test only — full/clean renders run on the GitHub farm):
  python3 build_30.py test [--item N] [--at S]
      -> renders a 2.5s test clip of item N with captions, extracts
         a frame at clip time S.
  python3 build_30.py full
      -> full captioned render (58.61s)
  python3 build_30.py clean
      -> same render WITHOUT karaoke captions
"""
import subprocess, sys, os, argparse, re

BASE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
XFADE = 0.25
NARR_END = 56.87
NARR_NORM = "narration-dominic-34a-norm.wav"
ASS = "captions-34.ass"

# (start, frames_dir, start_number, manifest_key) — frames are p_000.png (0-indexed)
ITEMS = [
    (0.00,  "frames-34-01a", 0, "34-01a"),
    (2.10,  "frames-34-01b", 0, "34-01b"),
    (4.20,  "frames-34-01c", 0, "34-01c"),
    (6.32,  "frames-34-01d", 0, "34-01d"),
    (8.29,  "frames-34-01e", 0, "34-01e"),
    (10.66,  "frames-34-01f", 0, "34-01f"),
    (12.62,  "frames-34-01g", 0, "34-01g"),
    (14.32,  "frames-34-02a", 0, "34-02a"),
    (16.61,  "frames-34-02b", 0, "34-02b"),
    (18.65,  "frames-34-02c", 0, "34-02c"),
    (21.28,  "frames-34-02d", 0, "34-02d"),
    (24.02,  "frames-34-02e", 0, "34-02e"),
    (25.96,  "frames-34-02f", 0, "34-02f"),
    (27.26,  "frames-34-03a", 0, "34-03a"),
    (29.97,  "frames-34-03b", 0, "34-03b"),
    (32.87,  "frames-34-03c", 0, "34-03c"),
    (34.58,  "frames-34-03d", 0, "34-03d"),
    (36.20,  "frames-34-04a", 0, "34-04a"),
    (38.66,  "frames-34-04b", 0, "34-04b"),
    (40.02,  "frames-34-04c", 0, "34-04c"),
    (42.64,  "frames-34-04d", 0, "34-04d"),
    (45.00,  "frames-34-04e", 0, "34-04e"),
    (47.06,  "frames-34-04f", 0, "34-04f"),
    (49.12,  "frames-34-04g", 0, "34-04g"),
    (51.61,  "frames-34-05a", 0, "34-05a"),
    (54.74,  "frames-34-05b", 0, "34-05b"),
]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# (start, end, card_id) — card text files written by write_cards()
# Windows sit inside their scene's beat.
CARDS = [
    (6.60, 8.10, "card-01d"),
    (18.90, 21.10, "card-02c"),
    (36.40, 38.50, "card-04a"),
]
CARD_TEXT = {
    "card-01d": ["1000 BC"],
    "card-02c": ["2 June 1785"],
    "card-04a": ["1924"],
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
    man = json.load(open(os.path.join(BASE, "cfg-manifest-34.json")))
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
        shifted = os.path.join(BASE, f"captions-test-34-shifted-item{args.item}.ass")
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
        out = os.path.join(BASE, f"test-clip-34-item{args.item}.mp4")
        run(["ffmpeg", "-y", "-framerate", "30", "-start_number", str(sn),
             "-i", os.path.join(BASE, d, "p_%03d.png"),
             "-filter_complex", ";".join(vf), "-map", "[vout]",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
             "-t", "2.5", "-crf", "19", out])
        frame = os.path.join(BASE, f"test-frame-34-item{args.item}.png")
        run(["ffmpeg", "-y", "-ss", str(args.at), "-i", out,
             "-frames:v", "1", frame])
        print(f"test frame: {frame} (absolute {shift + args.at:.2f}s)")
        return

    if args.mode == "full":
        render("34 - What If Handkerchiefs Never Existed?.mp4",
               os.path.join(BASE, ASS))
        return

    if args.mode == "clean":
        render("34 - What If Handkerchiefs Never Existed? (clean).mp4",
               None)
        return


if __name__ == "__main__":
    main()
