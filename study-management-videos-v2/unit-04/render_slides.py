#!/usr/bin/env python3
"""Rebuild v2 — render full-answer slides from slides.json (1920x1080, PIL).
Run: python3 render_slides.py <unit-dir>   -> writes <unit-dir>/slides/slideNN.png
Fails loudly if any slide's content overflows the frame after font shrinking.
Fonts: DejaVu (present on this VM and on GitHub ubuntu runners).
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
BG = (16, 39, 63)
PANEL = (27, 58, 92)
PANEL2 = (35, 74, 115)
GOLD = (212, 160, 23)
WHITE = (255, 255, 255)
SOFT = (205, 220, 235)
INK = (16, 39, 63)
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def font(size, bold=True):
    return ImageFont.truetype(BOLD if bold else REG, size)

def wrap(d, text, fnt, max_w):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def draw_block(d, block, x, y, max_w, size):
    """Draw one block at (x,y); return new y. Raises OverflowError if past bottom."""
    t = block["type"]
    if t == "para":
        fnt = font(size, bold=False)
        for ln in wrap(d, block["text"], fnt, max_w):
            d.text((x, y), ln, font=fnt, fill=WHITE)
            y += int(size * 1.35)
        return y + 18
    if t == "example":
        fnt = font(size - 2, bold=False)
        lines = wrap(d, block["text"], fnt, max_w - 90)
        box_h = 70 + len(lines) * int((size - 2) * 1.35) + 30
        d.rounded_rectangle([x, y, x + max_w, y + box_h], radius=18, fill=PANEL2, outline=GOLD, width=4)
        d.text((x + 45, y + 18), "EXAMPLE", font=font(32), fill=GOLD)
        yy = y + 70
        for ln in lines:
            d.text((x + 45, yy), ln, font=fnt, fill=WHITE)
            yy += int((size - 2) * 1.35)
        return y + box_h + 24
    if t == "list":
        fnt = font(size, bold=False)
        for it in block["items"]:
            lines = wrap(d, it, fnt, max_w - 30)
            for j, ln in enumerate(lines):
                d.text((x + (30 if j else 0), y), ln, font=fnt, fill=WHITE)
                y += int(size * 1.32)
            y += 14
        return y + 10
    if t == "twocol":
        fnt = font(size - 2, bold=False)
        col_w = (max_w - 80) // 2
        ys = []
        for col_x, items in ((x, block["left"]), (x + col_w + 80, block["right"])):
            yy = y
            for it in items:
                for j, ln in enumerate(wrap(d, it, fnt, col_w - 30)):
                    d.text((col_x + (30 if j else 0), yy), ln, font=fnt, fill=WHITE)
                    yy += int((size - 2) * 1.32)
                yy += 16
            ys.append(yy)
        return max(ys) + 10
    if t == "table":
        rows = block["rows"]
        col_w = (max_w - 40) // 2
        fnt_h = font(size - 6)
        fnt = font(size - 8, bold=False)
        yy = y
        # header
        d.rounded_rectangle([x, yy, x + max_w, yy + 62], radius=12, fill=GOLD)
        for ci, cell in enumerate(rows[0]):
            d.text((x + 25 + ci * (col_w + 40), yy + 12), cell, font=fnt_h, fill=INK)
        yy += 74
        for ri, row in enumerate(rows[1:]):
            cell_lines = [wrap(d, c, fnt, col_w - 50) for c in row]
            rh = max(len(cl) for cl in cell_lines) * int((size - 8) * 1.3) + 28
            fill = PANEL if ri % 2 == 0 else PANEL2
            d.rounded_rectangle([x, yy, x + max_w, yy + rh], radius=12, fill=fill)
            for ci, cl in enumerate(cell_lines):
                cy = yy + 14
                for ln in cl:
                    d.text((x + 25 + ci * (col_w + 40), cy), ln, font=fnt, fill=WHITE)
                    cy += int((size - 8) * 1.3)
            yy += rh + 10
        return yy + 10
    raise ValueError(f"unknown block type {t}")

def render_slide(spec, size):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 10], fill=GOLD)
    d.text((90, 42), spec["kicker"], font=font(30), fill=GOLD)
    # title, shrink until it fits
    tsize = 66
    while d.textlength(spec["title"], font=font(tsize)) > 1740 and tsize > 40:
        tsize -= 4
    d.text((90, 92), spec["title"], font=font(tsize), fill=WHITE)
    d.line([90, 190, 1830, 190], fill=GOLD, width=3)
    y = 225
    for block in spec["blocks"]:
        y = draw_block(d, block, 90, y, 1740, size)
        if y > 1030:
            raise OverflowError(f"slide {spec['id']} overflows at size {size}")
    return img

def main():
    unit_dir = sys.argv[1]
    spec = json.load(open(os.path.join(unit_dir, "slides.json")))
    outdir = os.path.join(unit_dir, "slides")
    os.makedirs(outdir, exist_ok=True)
    for s in spec["slides"]:
        img = None
        for size in (46, 42, 38, 34, 30):
            try:
                img = render_slide(s, size)
                break
            except OverflowError:
                continue
        if img is None:
            raise SystemExit(f"FAIL: slide {s['id']} '{s['title']}' does not fit even at 30px — split it")
        img.save(os.path.join(outdir, f"slide{s['id']}.png"))
        print(f"slide{s['id']} ok (body {size}px) — {s['title']}")
    print(f"{len(spec['slides'])} slides rendered to {outdir}")

if __name__ == "__main__":
    main()
