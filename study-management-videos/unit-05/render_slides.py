#!/usr/bin/env python3
"""Unit 5 — Risk Management / Uncertainty. Renders 7 still slides (1920x1080, PIL).
Slides match narration-clean-unit-05.txt segments 1-7, verified against
strategic-management-CLEAN.md Sections 5.1-5.2. No invented content.
Run: python3 render_slides.py  -> writes slides/slide1.png ... slide7.png
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
BG = (16, 39, 63)        # dark navy
PANEL = (27, 58, 92)     # lighter navy
PANEL2 = (35, 74, 115)
GOLD = (212, 160, 23)
WHITE = (255, 255, 255)
SOFT = (205, 220, 235)
INK = (16, 39, 63)

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def font(size, bold=True):
    return ImageFont.truetype(BOLD if bold else REG, size)

def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def base(title, kicker):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 10], fill=GOLD)
    d.text((90, 42), kicker, font=font(34), fill=GOLD)
    d.text((90, 100), title, font=font(78), fill=WHITE)
    d.line([90, 200, 1830, 200], fill=GOLD, width=3)
    return img, d

def rbox(d, xy, fill=PANEL, outline=None, width=3, radius=18):
    d.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)

def centre_text(d, cx, y, text, fnt, fill=WHITE):
    d.text((cx - d.textlength(text, font=fnt) / 2, y), text, font=fnt, fill=fill)

def para(d, x, y, text, fnt, max_w, fill=WHITE, lh=1.35):
    lines = wrap(d, text, fnt, max_w)
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += int(fnt.size * lh)
    return y

def numbered_list(d, items, x, y, col_w, size=44, gap=86, num_fill=GOLD):
    for i, it in enumerate(items, 1):
        d.text((x, y), f"{i}.", font=font(size), fill=num_fill)
        d.text((x + 62, y), it, font=font(size), fill=WHITE)
        y += gap
    return y

# ---------- Slide 1: Risk definition ----------
def slide1():
    img, d = base("Risk Management", "UNIT 5  •  SECTION 23  •  RISK MANAGEMENT")
    y = para(d, 90, 260,
             "Risk refers to the possibility of loss, damage and failure "
             "due to an uncertain future event.",
             font(52), 1740, lh=1.4)
    y = para(d, 90, y + 30,
             "It affects the achievement of business objectives.",
             font(46, bold=False), 1740, fill=SOFT)
    rbox(d, [90, 640, 1830, 900], fill=PANEL2, outline=GOLD, width=4)
    d.text((140, 680), "EXAMPLE", font=font(36), fill=GOLD)
    para(d, 140, 750,
         "Loss due to fire, theft, market changes and competition.",
         font(48), 1600)
    return img

# ---------- Slide 2: Objectives (10) ----------
def slide2():
    img, d = base("Objectives of Risk Management  —  10", "UNIT 5  •  SECTION 23  •  RISK MANAGEMENT")
    left = ["Identify risk", "Reduce losses", "Protect assets",
            "Ensure safety", "Increase profit"]
    right = ["Better decision", "Business continuity", "Reduce uncertainty",
             "Improve efficiency", "Achieve goals"]
    numbered_list(d, left, 120, 280, 800, size=48, gap=128)
    numbered_list(d, right, 1000, 280, 800, size=48, gap=128)
    return img

# ---------- Slide 3: Types of risk (10) — centre box + 10 around ----------
def slide3():
    img, d = base("Types of Risk  —  10", "UNIT 5  •  SECTION 23  •  RISK MANAGEMENT")
    left = ["Financial risk", "Environmental risk", "Political risk",
            "Legal risk", "Strategic risk"]
    right = ["Business risk", "Credit risk", "Technology risk",
             "Market risk", "Reputational risk"]
    bw, bh, gap = 430, 96, 28
    x0, y0 = 90, 280
    for i, t in enumerate(left):
        rbox(d, [x0, y0 + i * (bh + gap), x0 + bw, y0 + i * (bh + gap) + bh])
        centre_text(d, x0 + bw / 2, y0 + i * (bh + gap) + 26, t, font(40))
    x1 = 1400
    for i, t in enumerate(right):
        rbox(d, [x1, y0 + i * (bh + gap), x1 + bw, y0 + i * (bh + gap) + bh])
        centre_text(d, x1 + bw / 2, y0 + i * (bh + gap) + 26, t, font(40))
    # centre box
    rbox(d, [620, 400, 1300, 700], fill=GOLD, radius=24)
    centre_text(d, 960, 470, "RISK", font(110), fill=INK)
    centre_text(d, 960, 600, "10 types", font(40, bold=False), fill=INK)
    # connector lines from centre box to side boxes
    for i in range(5):
        cy = y0 + i * (bh + gap) + bh / 2
        d.line([520, cy, 620, 550], fill=GOLD, width=4)
        d.line([1300, 550, 1400, cy], fill=GOLD, width=4)
    return img

# ---------- Slide 4: Ways to handle risk (6) ----------
def slide4():
    img, d = base("Ways to Handle Risk  —  6", "UNIT 5  •  SECTION 23  •  RISK MANAGEMENT")
    items = ["Risk avoidance", "Risk reduction", "Risk transfer",
             "Risk retention", "Risk sharing", "Risk diversification"]
    bw, bh = 810, 150
    for i, t in enumerate(items):
        row, col = divmod(i, 2)
        x = 90 + col * (bw + 60)
        y = 280 + row * (bh + 40)
        rbox(d, [x, y, x + bw, y + bh])
        d.text((x + 40, y + 48), f"{i+1}.", font=font(48), fill=GOLD)
        d.text((x + 120, y + 48), t, font=font(48), fill=WHITE)
    return img

# ---------- Slide 5: Process (6 steps) ----------
def slide5():
    img, d = base("Process of Risk Management  —  6 Steps", "UNIT 5  •  SECTION 23  •  RISK MANAGEMENT")
    steps = ["Risk\nidentification", "Risk\nanalysis", "Risk\nevaluation",
             "Risk\ntreatment", "Risk\nimplementation", "Risk monitoring\nand review"]
    bw, bh = 540, 220
    for i, t in enumerate(steps):
        row, col = divmod(i, 3)
        x = 90 + col * (bw + 60)
        y = 300 + row * (bh + 60)
        rbox(d, [x, y, x + bw, y + bh], fill=PANEL2, outline=GOLD, width=3)
        d.text((x + 30, y + 22), f"STEP {i+1}", font=font(32), fill=GOLD)
        yy = y + 66
        for ln in t.split("\n"):
            d.text((x + 30, yy), ln, font=font(44), fill=WHITE)
            yy += 56
        if col < 2:
            ax = x + bw + 8
            ay = y + bh / 2
            d.polygon([(ax, ay - 14), (ax, ay + 14), (ax + 44, ay)], fill=GOLD)
    return img

# ---------- Slide 6: Uncertainty definition ----------
def slide6():
    img, d = base("Uncertainty", "UNIT 5  •  SECTION 24  •  UNCERTAINTY")
    y = para(d, 90, 260,
             "Uncertainty refers to a situation in which the future outcome "
             "of an event cannot be predicted due to lack of proper information.",
             font(50), 1740, lh=1.4)
    d.text((90, 620), "EXAMPLES", font=font(36), fill=GOLD)
    boxes = ["Changes in\ncustomer demand", "Government\npolicies", "Economic\nconditions"]
    bw, bh = 540, 200
    for i, t in enumerate(boxes):
        x = 90 + i * (bw + 60)
        rbox(d, [x, 680, x + bw, 680 + bh])
        yy = 680 + 42
        for ln in t.split("\n"):
            centre_text(d, x + bw / 2, yy, ln, font(44))
            yy += 58
    return img

# ---------- Slide 7: Uncertainty — what it means ----------
def slide7():
    img, d = base("Uncertainty — What It Means", "UNIT 5  •  SECTION 24  •  UNCERTAINTY")
    y = para(d, 90, 260,
             "Uncertainty means a situation when a person or a business "
             "does not know what will happen in a future event.",
             font(50), 1740, lh=1.4)
    y = para(d, 90, y + 30,
             "A future event and its results are unknown, and it is "
             "difficult to predict them.",
             font(46, bold=False), 1740, fill=SOFT)
    rbox(d, [90, 640, 1830, 900], fill=PANEL2, outline=GOLD, width=4)
    d.text((140, 680), "EXAMPLE", font=font(36), fill=GOLD)
    para(d, 140, 750,
         "A company does not know whether the price will increase "
         "or decrease next year. That is known as uncertainty.",
         font(46), 1600)
    return img

SLIDES = [slide1, slide2, slide3, slide4, slide5, slide6, slide7]

if __name__ == "__main__":
    os.makedirs("slides", exist_ok=True)
    for i, fn in enumerate(SLIDES, 1):
        fn().save(f"slides/slide{i}.png")
        print(f"slide{i}.png done")
