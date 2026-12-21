#!/usr/bin/env python3
"""Build Short 33 — "What If Bottle Caps Never Existed?"
Adapted from build_29.py (short-28-forks).

- Narration: narration-dominic-33a-norm.wav (51.78s, 48kHz).
  Rides are ALREADY in the mix (mix-33a.py): S6 tilt +0.97,
  S7 tilt +1.87, S9 tilt +1.44 dB, "drink." +2.00 dB. Norm is
  STATIC gain + limiter, NOT loudnorm dynamic: aresample=48000,
  volume=1.047 (+0.4 dB to compensate the limiter's integrated
  drop), alimiter=limit=0.82:level=0 -> measured -16.27 LUFS,
  TP -1.69 dBTP on the norm file (mix measured -16.26 / -0.33).
  Rides re-verified on the norm file: S6 +1.37, S7 +2.26,
  S9 +1.83 dB vs the trim; S1-S5, S8, S10 +0.28 to +0.39 dB
  (the static gain). Norm peak 0.820 (the 0.82 cap).
 - Items (video-time starts, 19 items, frames rendered on the GitHub
  farm): 01a 0.00, 01b 3.94, 02a 7.00, 02b 9.24, 02c 11.88,
  03a 14.90, 03b 17.16, 03c 19.02, 04a 21.16, 04b 25.38,
  05a 27.44, 05b 30.88, 05c 33.54, 05d 36.18, 06a 38.96,
  06b 41.42, 06c 44.80, 07a 47.48, 07b 49.64.
  Video end 51.78.
  On-screen text cards (2, from stills-plan.md, drawtext per build_13.py,
  y=1600 below the caption band, on BOTH cuts):
  05a "2 February 1892", 05b "US Patent 468,258".
  All one line (short texts, ~250px at 36px).
  TPAD IS NEEDED (16 v1 lesson): the capture gives each item
  span*30+10 frames, but the xfade needs item i to last until the NEXT
  item's start + 0.25s, and the sentence-boundary silences leave gaps.
  item_pad() computes the hold per item from cfg-manifest-revamp33.json.
  The hold is the natural visual — the scene holds while the
  narration pauses.
 - Captions: captions-33.ass (27 events, max 2 lines, 80px, shadow-
  only, words present white + gold \\kf from RMS voiced ends —
  the kf-defect fix; digits rule: "24" / "21" / "85" / "1872," /
  "1879," / "2nd" / "1892,"). Zero sync notes from the generator.

Modes:
  python3 build_33.py test [--item N] [--at S]
      -> renders a 2.5s test clip of item N with captions, extracts
         a frame at clip time S.
  python3 build_33.py full
      -> full captioned render (51.52s)
  python3 build_33.py clean
      -> same render WITHOUT karaoke captions
"""
import subprocess, sys, os, argparse, re

BASE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
XFADE = 0.25
NARR_END = 61.87
NARR_NORM = "narration-revamp-33b-norm.wav"
ASS = "captions-revamp33.ass"

# (start, frames_dir, start_number, manifest_key) — frames are p_000.png (0-indexed)
ITEMS = [
    (0.00, "frames-revamp33-r01", 0, "revamp33-r01"),
    (2.35, "frames-revamp33-r02", 0, "revamp33-r02"),
    (4.55, "frames-revamp33-r03", 0, "revamp33-r03"),
    (7.05, "frames-revamp33-r04", 0, "revamp33-r04"),
    (10.40, "frames-revamp33-r05", 0, "revamp33-r05"),
    (12.15, "frames-revamp33-r06", 0, "revamp33-r06"),
    (16.45, "frames-revamp33-r07", 0, "revamp33-r07"),
    (19.15, "frames-revamp33-r08", 0, "revamp33-r08"),
    (23.20, "frames-revamp33-r09", 0, "revamp33-r09"),
    (27.05, "frames-revamp33-r10", 0, "revamp33-r10"),
    (29.15, "frames-revamp33-r11", 0, "revamp33-r11"),
    (32.60, "frames-revamp33-r12", 0, "revamp33-r12"),
    (36.80, "frames-revamp33-r13", 0, "revamp33-r13"),
    (39.75, "frames-revamp33-r14", 0, "revamp33-r14"),
    (43.20, "frames-revamp33-r15", 0, "revamp33-r15"),
    (45.90, "frames-revamp33-r16", 0, "revamp33-r16"),
    (49.25, "frames-revamp33-r17", 0, "revamp33-r17"),
    (51.00, "frames-revamp33-r18", 0, "revamp33-r18"),
    (53.15, "frames-revamp33-r19", 0, "revamp33-r19"),
    (57.05, "frames-revamp33-r20", 0, "revamp33-r20"),
    (59.20, "frames-revamp33-r21", 0, "revamp33-r21"),
]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# (start, end, card_id) — card text files written by write_cards()
# Windows sit inside their scene's beat; Kirby card at the 02c beat.
CARDS = [
    (32.83, 35.78, "card-date"),
    (35.78, 36.80, "card-patent"),
]
CARD_TEXT = {
    "card-date": ["2 February 1892"],
    "card-patent": ["US Patent 468,258"],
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
    man = json.load(open(os.path.join(BASE, "cfg-manifest-revamp33.json")))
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
        shifted = os.path.join(BASE, f"captions-test-revamp33-shifted-item{args.item}.ass")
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
        out = os.path.join(BASE, f"test-clip-revamp33-item{args.item}.mp4")
        run(["ffmpeg", "-y", "-framerate", "30", "-start_number", str(sn),
             "-i", os.path.join(BASE, d, "p_%03d.png"),
             "-filter_complex", ";".join(vf), "-map", "[vout]",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
             "-t", "2.5", "-crf", "19", out])
        frame = os.path.join(BASE, f"test-frame-revamp33-item{args.item}.png")
        run(["ffmpeg", "-y", "-ss", str(args.at), "-i", out,
             "-frames:v", "1", frame])
        print(f"test frame: {frame} (absolute {shift + args.at:.2f}s)")
        return

    if args.mode == "full":
        render("33 - What If Bottle Caps Never Existed? v2.mp4",
               os.path.join(BASE, ASS))
        return

    if args.mode == "clean":
        render("33 - What If Bottle Caps Never Existed? (clean) v2.mp4",
               None)
        return


if __name__ == "__main__":
    main()
