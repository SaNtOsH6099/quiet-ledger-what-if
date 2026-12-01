"""Strategic Management study video — Manim stills, one per section.

Source: ~/workspace/your_files/study-audio/strategic-management-script.md
(25 sections, organised and deduped. No new facts added.)

Each Scene renders ONE still slide (1920x1080). Render with:
  manim render -qm --format=png -s study_video.py <SceneName>
or all at once with render_all.sh in this folder.
Stills are then assembled with ffmpeg using durations from durations.txt
(word count of each section / 2.5 words per second, matching the narration pace).

Design: dark navy background, white title, coloured boxes, big text.
Only Manim Text (Pango) is used — no LaTeX, so it renders anywhere.
"""
from manim import *

config.pixel_width = 1920
config.pixel_height = 1080
config.background_color = "#0F2040"

# Frame is 14.22 x 8 units at 16:9.
TITLE_Y = 3.55
SUB_Y = 2.95
TOP = 2.45
BOTTOM = -3.65

PALETTE = ["#2E6FB7", "#1B9A8B", "#D9A441", "#3E9B4F",
           "#C0453E", "#7A5FBF", "#3D5A80", "#B07A2A"]


def wrap(text, width=22):
    """Simple word wrap for a single box text."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width:
            lines.append(cur.strip())
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return "\n".join(lines)


def fit(group, max_w, max_h):
    """Shrink a group to fit inside max_w x max_h, never enlarge."""
    if group.width > max_w:
        group.scale_to_fit_width(max_w)
    if group.height > max_h:
        group.scale_to_fit_height(max_h)
    return group


def textbox(heading, body="", w=4.0, h=1.8, color="#2E6FB7", hsize=30, bsize=24):
    """A filled rounded box. heading bold on top, body lines below."""
    rect = RoundedRectangle(corner_radius=0.12, width=w, height=h,
                            fill_color=color, fill_opacity=0.9,
                            stroke_color=WHITE, stroke_width=2)
    parts = []
    if heading:
        parts.append(Text(wrap(heading, 20), font_size=hsize, weight=BOLD))
    if body:
        parts.append(Text(wrap(body, 26), font_size=bsize))
    label = VGroup(*parts).arrange(DOWN, buff=0.12, aligned_edge=ORIGIN)
    fit(label, w * 0.92, h * 0.88)
    label.move_to(rect.get_center())
    return VGroup(rect, label)


def header(title, subtitle=""):
    t = Text(title, font_size=54, weight=BOLD)
    if t.width > 13.2:
        t.scale_to_fit_width(13.2)
    t.to_edge(UP, buff=0.45)
    out = [t]
    if subtitle:
        s = Text(subtitle, font_size=30, color="#FFD98A")
        if s.width > 12.8:
            s.scale_to_fit_width(12.8)
        s.next_to(t, DOWN, buff=0.18)
        out.append(s)
    # thin gold rule under the header
    rule = Line(LEFT * 6.4, RIGHT * 6.4, color="#D9A441", stroke_width=4)
    rule.next_to(out[-1], DOWN, buff=0.22)
    out.append(rule)
    return VGroup(*out)


def footer(n):
    f = Text("Strategic Management  |  Section %d of 25" % n,
             font_size=22, color="#9FB3CC")
    f.to_edge(DOWN, buff=0.25)
    return f


def arrow_between(a, b, direction=DOWN):
    return Arrow(a.get_edge_center(direction), b.get_edge_center(-direction),
                 buff=0.08, color=WHITE, stroke_width=5)


class SlideBase(Scene):
    """Base: override build() to add content, then wait one frame."""
    section = 0
    title = ""
    subtitle = ""

    def construct(self):
        self.add(header(self.title, self.subtitle))
        self.add(footer(self.section))
        self.build()
        self.wait(0.2)

    def build(self):
        pass


# ---------------------------------------------------------------- sections
class S01(SlideBase):
    section, title = 1, "What is Strategy?"
    subtitle = "A long-term plan to win - from the Greek word Strategos"

    def build(self):
        boxes = [
            textbox("Strategos", "Greek word", 4.2, 2.2, PALETTE[0]),
            textbox("Generalship", "The art of a general", 4.2, 2.2, PALETTE[1]),
            textbox("Long-term plan", "Achieve objectives, gain competitive advantage",
                    4.2, 2.2, PALETTE[2]),
        ]
        g = VGroup(*boxes).arrange(RIGHT, buff=0.5)
        g.move_to([0, -0.4, 0])
        self.add(g)


class S02(SlideBase):
    section, title = 2, "What is Strategic Management?"
    subtitle = "A dynamic process - it keeps changing"

    def build(self):
        items = ["Formulation\nMaking the strategy",
                 "Implementation\nPutting it into action",
                 "Evaluation\nChecking the strategy",
                 "Control\nCorrecting it"]
        boxes = [textbox(it.split("\n")[0], it.split("\n")[1], 2.9, 2.2,
                         PALETTE[i]) for i, it in enumerate(items)]
        g = VGroup()
        for i, b in enumerate(boxes):
            g.add(b)
            if i < len(boxes) - 1:
                g.add(Text(">", font_size=40, weight=BOLD, color="#FFD98A"))
        g.arrange(RIGHT, buff=0.2)
        if g.width > 13.4:
            g.scale_to_fit_width(13.4)
        g.move_to([0, -0.3, 0])
        self.add(g)
        note = Text("Then back to Formulation - the cycle repeats",
                    font_size=28, color="#FFD98A")
        note.next_to(g, DOWN, buff=0.7)
        self.add(note)


class S03(SlideBase):
    section, title = 3, "The Process of Strategic Management"
    subtitle = "Five steps, in order"

    def build(self):
        steps = ["1  Strategic Intent", "2  Environmental Analysis",
                 "3  Strategy Formulation", "4  Strategy Implementation",
                 "5  Strategy Evaluation and Control"]
        boxes = [textbox(s, "", 8.5, 0.8, PALETTE[i % len(PALETTE)], hsize=30)
                 for i, s in enumerate(steps)]
        g = VGroup(*boxes).arrange(DOWN, buff=0.2)
        g.move_to([0, -0.7, 0])
        self.add(g)


class S04(SlideBase):
    section, title = 4, "Why Strategic Management is Important"
    subtitle = "Ten reasons"

    def build(self):
        items = ["Achieving goals", "Direction", "Decision making",
                 "Long-term growth", "Better use of resources",
                 "Deals with change", "Competitive advantage",
                 "Reduce risk", "Coordination", "Improves performance"]
        boxes = [textbox(it, "", 2.55, 1.5, PALETTE[i % len(PALETTE)], hsize=26)
                 for i, it in enumerate(items)]
        rows = [VGroup(*boxes[i:i + 5]).arrange(RIGHT, buff=0.3)
                for i in (0, 5)]
        g = VGroup(*rows).arrange(DOWN, buff=0.4)
        g.move_to([0, -0.5, 0])
        self.add(g)


class S05(SlideBase):
    section, title = 5, "Strategic Intent"
    subtitle = "Vision, Mission, Goal, Objectives"

    def build(self):
        top = [textbox(x, "", 3.1, 1.6, PALETTE[i], hsize=30)
               for i, x in enumerate(["Vision", "Mission", "Goal", "Objectives"])]
        g1 = VGroup(*top).arrange(RIGHT, buff=0.35)
        g1.move_to([0, 1.3, 0])
        self.add(g1)
        lab = Text("Why it matters:", font_size=28, weight=BOLD, color="#FFD98A")
        lab.next_to(g1, DOWN, buff=0.45)
        self.add(lab)
        items = ["Clear direction", "Decision making", "Planning",
                 "Employee motivation", "Innovation", "Business growth"]
        boxes = [textbox(it, "", 4.1, 1.1, PALETTE[(i + 4) % len(PALETTE)], hsize=26)
                 for i, it in enumerate(items)]
        rows = [VGroup(*boxes[i:i + 3]).arrange(RIGHT, buff=0.35)
                for i in (0, 3)]
        g2 = VGroup(*rows).arrange(DOWN, buff=0.3)
        g2.next_to(lab, DOWN, buff=0.3)
        self.add(g2)


class S06(SlideBase):
    section, title = 6, "Vision vs Mission"
    subtitle = "They sound similar, but they are different"

    def build(self):
        vision = ["Wants to become\nin the future", "Long-term goal",
                  "What we want\nto become", "Inspires employees",
                  "Future oriented", "A future dream",
                  "Where do we\nwant to go?"]
        mission = ["Main purpose of\nthe organisation", "Current activities",
                   "What we do", "Guides employees in\ntheir work",
                   "Action oriented", "Organisation purpose",
                   "Why do we exist?"]
        def col(head, rows, color):
            hb = textbox(head, "", 5.6, 0.8, color, hsize=30)
            rb = [textbox(r, "", 5.6, 0.5, "#24406B", hsize=20)
                  for r in rows]
            return VGroup(hb, *rb).arrange(DOWN, buff=0.08)
        left = col("VISION", vision, PALETTE[0])
        right = col("MISSION", mission, PALETTE[1])
        g = VGroup(left, right).arrange(RIGHT, buff=0.5)
        g.move_to([0, -0.6, 0])
        self.add(g)


class S07(SlideBase):
    section, title = 7, "Levels of Strategic Management"
    subtitle = "Corporate level - the top level"

    def build(self):
        widths = [5.0, 7.0, 9.0]
        names = ["Corporate Level", "Business Level", "Functional Level"]
        boxes = [textbox(n, "", widths[i], 1.25, PALETTE[i], hsize=32)
                 for i, n in enumerate(names)]
        g = VGroup(*boxes).arrange(DOWN, buff=0.25)
        g.move_to([-1.6, -0.4, 0])
        self.add(g)
        side = textbox("Who works here?", "MD, CEO, President,\nBoard of Directors",
                       3.6, 2.4, PALETTE[2], hsize=28)
        side.move_to([5.0, -0.4, 0])
        self.add(side)


class S08(SlideBase):
    section, title = 8, "Business Level"
    subtitle = "One business unit - beat the competition"

    def build(self):
        top = textbox("Business Level", "One particular business unit",
                      9.0, 1.3, PALETTE[0], hsize=34)
        top.move_to([0, 1.5, 0])
        self.add(top)
        items = ["Cost reduction", "Customer satisfaction", "Product quality",
                 "Business strategy", "Market analysis", "Profitability",
                 "Innovation", "Competition"]
        boxes = [textbox(it, "", 3.1, 1.15, PALETTE[i % len(PALETTE)], hsize=26)
                 for i, it in enumerate(items)]
        rows = [VGroup(*boxes[i:i + 4]).arrange(RIGHT, buff=0.35)
                for i in (0, 4)]
        g = VGroup(*rows).arrange(DOWN, buff=0.3)
        g.move_to([0, -0.7, 0])
        self.add(g)
        f = Text("GM  |  Business Unit Manager  |  Marketing Manager  |  Production Manager",
                 font_size=26, color="#FFD98A")
        f.next_to(g, DOWN, buff=0.45)
        self.add(f)


class S09(SlideBase):
    section, title = 9, "Functional Level"
    subtitle = "Each department supports the business level"

    def build(self):
        depts = ["HR", "Production", "Marketing", "Finance"]
        top = [textbox(d, "", 3.1, 1.3, PALETTE[i], hsize=32)
               for i, d in enumerate(depts)]
        g1 = VGroup(*top).arrange(RIGHT, buff=0.35)
        g1.move_to([0, 1.4, 0])
        self.add(g1)
        items = ["Departmental planning", "Marketing strategy",
                 "Financial management", "Human resource management",
                 "Production management", "Coordination", "Efficiency",
                 "Research and development"]
        boxes = [textbox(it, "", 3.1, 1.15, PALETTE[(i + 4) % len(PALETTE)], hsize=24)
                 for i, it in enumerate(items)]
        rows = [VGroup(*boxes[i:i + 4]).arrange(RIGHT, buff=0.35)
                for i in (0, 4)]
        g2 = VGroup(*rows).arrange(DOWN, buff=0.3)
        g2.move_to([0, -1.0, 0])
        self.add(g2)


class S10(SlideBase):
    section, title = 10, "Business Environment"
    subtitle = "Inside and outside factors that influence the organisation"

    def build(self):
        centre = textbox("Business Environment", "", 5.2, 1.3, PALETTE[0], hsize=30)
        centre.move_to([0, 1.35, 0])
        self.add(centre)
        left = textbox("Internal Factors", "Inside the company", 4.4, 1.2, PALETTE[1])
        right = textbox("External Factors", "Outside the company", 4.4, 1.2, PALETTE[3])
        g = VGroup(left, right).arrange(RIGHT, buff=1.2)
        g.next_to(centre, DOWN, buff=0.3)
        self.add(g)
        items = ["Dynamic", "Complex", "Interrelated",
                 "Internal + External", "Opportunities + Threats", "Uncertain"]
        boxes = [textbox(it, "", 4.0, 0.8, PALETTE[(i + 4) % len(PALETTE)], hsize=22)
                 for i, it in enumerate(items)]
        rows = [VGroup(*boxes[i:i + 3]).arrange(RIGHT, buff=0.35)
                for i in (0, 3)]
        g2 = VGroup(*rows).arrange(DOWN, buff=0.25)
        g2.next_to(g, DOWN, buff=0.3)
        self.add(g2)


class S11(SlideBase):
    section, title = 11, "SWOT Analysis"
    subtitle = "Strength and Weakness are inside. Opportunities and Threats are outside."

    def build(self):
        cells = [
            ("STRENGTH", "Internal, Positive",
             "Good quality product, brand image, skilled employees, good services, strong finance",
             PALETTE[3]),
            ("WEAKNESS", "Internal, Negative",
             "Poor finance, lack of skilled staff, old technology, poor marketing, poor management",
             PALETTE[4]),
            ("OPPORTUNITIES", "External, Positive",
             "New markets, more customer demand, new technology, government support, expansion",
             PALETTE[1]),
            ("THREATS", "External, Negative",
             "Competition and other outside dangers that can harm the business",
             PALETTE[2]),
        ]
        boxes = [textbox(h + "\n" + s, b, 6.4, 2.5, c, hsize=30, bsize=22)
                 for h, s, b, c in cells]
        g = VGroup(VGroup(boxes[0], boxes[1]).arrange(RIGHT, buff=0.4),
                    VGroup(boxes[2], boxes[3]).arrange(RIGHT, buff=0.4)
                    ).arrange(DOWN, buff=0.4)
        g.move_to([0, -0.5, 0])
        self.add(g)


class S12(SlideBase):
    section, title = 12, "Porter's Five Forces Model"
    subtitle = "Michael Porter, 1979"

    def build(self):
        centre = textbox("Competitive Rivalry", "Pepsi vs Coca-Cola:\nquality, price, quantity",
                         4.6, 2.0, PALETTE[4], hsize=30)
        centre.move_to([0, -0.55, 0])
        self.add(centre)
        tl = textbox("Threat of New Entrants", "How easily a new company can enter",
                     4.2, 1.7, PALETTE[0], hsize=26)
        tr = textbox("Bargaining Power of Suppliers", "Can raise raw material prices",
                     4.2, 1.7, PALETTE[1], hsize=26)
        bl = textbox("Bargaining Power of Buyers", "Demand lowest price, better quality",
                     4.2, 1.7, PALETTE[3], hsize=26)
        br = textbox("Threat of Substitutes", "Tea or coffee - same need, other product",
                     4.2, 1.7, PALETTE[2], hsize=26)
        tl.move_to([-4.6, 1.35, 0]); tr.move_to([4.6, 1.35, 0])
        bl.move_to([-4.6, -2.55, 0]); br.move_to([4.6, -2.55, 0])
        self.add(tl, tr, bl, br)


class S13(SlideBase):
    section, title = 13, "Limitations of Porter's Five Forces"
    subtitle = "Useful, but not perfect for every situation"

    def build(self):
        items = [("1 Complex analysis", "Hard to collect all information"),
                 ("2 Ignores technology", "Not enough importance to innovation"),
                 ("3 Time consuming", "All five forces take a lot of time"),
                 ("4 Difficult to apply", "Not easy for every industry"),
                 ("5 Uncertain environment", "Cannot predict future changes")]
        boxes = [textbox(h, b, 10.5, 0.8, PALETTE[i % len(PALETTE)], hsize=28, bsize=22)
                 for i, (h, b) in enumerate(items)]
        g = VGroup(*boxes).arrange(DOWN, buff=0.2)
        g.move_to([0, -0.7, 0])
        self.add(g)


class S14(SlideBase):
    section, title = 14, "Value Chain Analysis"
    subtitle = "Michael Porter, 1985 - every step adds value"

    def build(self):
        lab1 = Text("SUPPORT ACTIVITIES", font_size=28, weight=BOLD, color="#FFD98A")
        lab1.move_to([0, 1.55, 0])
        self.add(lab1)
        sup = ["Firm Infrastructure", "Human Resource\nManagement",
               "Technology\nDevelopment", "Procurement"]
        b1 = [textbox(x.split("\n")[0] + (" " + x.split("\n")[1] if "\n" in x else ""),
                     "", 3.1, 1.3, PALETTE[i], hsize=26) for i, x in enumerate(sup)]
        g1 = VGroup(*b1).arrange(RIGHT, buff=0.3)
        g1.next_to(lab1, DOWN, buff=0.3)
        self.add(g1)
        lab2 = Text("PRIMARY ACTIVITIES", font_size=28, weight=BOLD, color="#FFD98A")
        lab2.next_to(g1, DOWN, buff=0.45)
        self.add(lab2)
        pri = ["Inbound\nLogistics", "Operations", "Outbound\nLogistics",
               "Marketing\nand Sales", "Services"]
        b2 = [textbox(x.replace("\n", " "), "", 2.55, 1.3,
                      PALETTE[(i + 4) % len(PALETTE)], hsize=26) for i, x in enumerate(pri)]
        g2 = VGroup(*b2).arrange(RIGHT, buff=0.3)
        g2.next_to(lab2, DOWN, buff=0.3)
        self.add(g2)


class S15(SlideBase):
    section, title = 15, "Strategy Formulation"
    subtitle = "Making the right plan, before we act"

    def build(self):
        steps = ["1  Environmental Analysis - study inside and outside",
                 "2  Set Objectives - decide goals and targets",
                 "3  Strategy Development - compare risk, cost, benefits",
                 "4  SWOT - strength, weakness, opportunities, threats",
                 "5  Selection of the Best Strategy"]
        boxes = [textbox(s, "", 10.5, 0.8, PALETTE[i % len(PALETTE)], hsize=28)
                 for i, s in enumerate(steps)]
        g = VGroup(*boxes).arrange(DOWN, buff=0.2)
        g.move_to([0, -0.7, 0])
        self.add(g)


class S16(SlideBase):
    section, title = 16, "Alternative Strategies"
    subtitle = "Different plans to achieve the same goals"

    def build(self):
        items = [("Growth Strategy", "Expand the business"),
                 ("Stability Strategy", "Maintain present position"),
                 ("Retrenchment Strategy", "Cut back, reduce costs"),
                 ("Combination Strategy", "Use more than one together")]
        boxes = [textbox(h, b, 3.1, 2.0, PALETTE[i], hsize=28) for i, (h, b) in enumerate(items)]
        g = VGroup(*boxes).arrange(RIGHT, buff=0.35)
        g.move_to([0, -0.3, 0])
        self.add(g)


class S17(SlideBase):
    section, title = 17, "Growth Strategy - 4 Methods"
    subtitle = "Expand the business: more sales, more market share, more profit"

    def build(self):
        col1 = Text("Existing Market", font_size=26, weight=BOLD, color="#FFD98A")
        col2 = Text("New Market", font_size=26, weight=BOLD, color="#FFD98A")
        cells = [
            ("Market Penetration", "Same product, same market - sell more", PALETTE[0]),
            ("Market Development", "Same product, new market", PALETTE[1]),
            ("Product Development", "New or improved product", PALETTE[3]),
            ("Diversification", "New product, new market", PALETTE[4]),
        ]
        boxes = [textbox(h, b, 5.6, 1.9, c, hsize=30) for h, b, c in cells]
        grid = VGroup(VGroup(boxes[0], boxes[1]).arrange(RIGHT, buff=0.4),
                      VGroup(boxes[2], boxes[3]).arrange(RIGHT, buff=0.4)
                      ).arrange(DOWN, buff=0.4)
        grid.move_to([0, -0.9, 0])
        self.add(grid)
        row1 = Text("Existing Product", font_size=26, weight=BOLD, color="#FFD98A")
        row1.next_to(grid, UP, buff=0.25)
        self.add(row1)


class S18(SlideBase):
    section, title = 18, "Stability and Retrenchment Strategy"
    subtitle = "Stay as you are, or cut back to survive"

    def build(self):
        left = textbox("Stability Strategy", "Performed well - maintain\npresent position, no expansion,\nno reduction", 6.0, 2.4, PALETTE[3], hsize=30)
        right = textbox("Retrenchment Strategy", "Poor performance, losses,\nfinancial difficulties - reduce\ncosts, improve efficiency",
                        6.0, 2.4, PALETTE[4], hsize=30)
        g = VGroup(left, right).arrange(RIGHT, buff=0.5)
        g.move_to([0, 1.0, 0])
        self.add(g)
        items = ["Turnaround", "Divestment", "Liquidation"]
        boxes = [textbox(it, "", 3.4, 1.0, PALETTE[(i + 5) % len(PALETTE)], hsize=28)
                 for i, it in enumerate(items)]
        g2 = VGroup(*boxes).arrange(RIGHT, buff=0.4)
        g2.next_to(g, DOWN, buff=0.5)
        self.add(g2)
        f = Text("Liquidation: Close the business  >  Sell all assets  >  Pay debts  >  Business ends",
                 font_size=26, color="#FFD98A")
        f.next_to(g2, DOWN, buff=0.45)
        self.add(f)


class S19(SlideBase):
    section, title = 19, "Strategy Implementation"
    subtitle = "Converting a plan into actual action"

    def build(self):
        steps = ["Strategic Plan", "Setting Objectives", "Allocate Resources",
                 "Assign Responsibility", "Take Action", "Monitor Performance",
                 "Goal Achievement"]
        boxes = [textbox(s, "", 8.5, 0.6, PALETTE[i % len(PALETTE)], hsize=28)
                 for i, s in enumerate(steps)]
        g = VGroup(*boxes).arrange(DOWN, buff=0.12)
        g.move_to([0, -0.75, 0])
        self.add(g)


class S20(SlideBase):
    section, title = 20, "Zero Base Budgeting"
    subtitle = "Every new budget starts from zero"

    def build(self):
        lab1 = Text("PROCESS - 7 steps", font_size=26, weight=BOLD, color="#FFD98A")
        lab1.move_to([-3.4, 1.6, 0])
        self.add(lab1)
        steps = ["Set Objectives", "Identify Activities", "Prepare Decision Package",
                 "Rank Activity", "Evaluate Activity", "Allocate Resources", "Final Budget"]
        boxes = [textbox(s, "", 6.0, 0.55, PALETTE[i % len(PALETTE)], hsize=24)
                 for i, s in enumerate(steps)]
        g1 = VGroup(*boxes).arrange(DOWN, buff=0.1)
        g1.next_to(lab1, DOWN, buff=0.25)
        self.add(g1)
        lab2 = Text("ADVANTAGES", font_size=26, weight=BOLD, color="#FFD98A")
        lab2.move_to([3.6, 1.6, 0])
        self.add(lab2)
        adv = ["Reduce unnecessary expenses", "Improves resource allocation",
               "Helps in cost control", "Encourages efficient working",
               "Departments more accountable", "Better decision making"]
        b2 = [textbox(a, "", 5.6, 0.6, PALETTE[(i + 3) % len(PALETTE)], hsize=20)
              for i, a in enumerate(adv)]
        g2 = VGroup(*b2).arrange(DOWN, buff=0.12)
        g2.next_to(lab2, DOWN, buff=0.25)
        self.add(g2)


class S21(SlideBase):
    section, title = 21, "Performance Based Budgeting"
    subtitle = "Not only how much did we spend - what did we achieve?"

    def build(self):
        lab1 = Text("PROCESS - 7 steps", font_size=26, weight=BOLD, color="#FFD98A")
        lab1.move_to([-3.4, 1.6, 0])
        self.add(lab1)
        steps = ["Setting Objectives", "Identification of Activities",
                 "Allocation of Funds", "Fixing Performance Standards",
                 "Implementation", "Performance Management",
                 "Evaluation and Corrective Action"]
        boxes = [textbox(s, "", 6.0, 0.55, PALETTE[i % len(PALETTE)], hsize=24)
                 for i, s in enumerate(steps)]
        g1 = VGroup(*boxes).arrange(DOWN, buff=0.1)
        g1.next_to(lab1, DOWN, buff=0.25)
        self.add(g1)
        lab2 = Text("ADVANTAGES", font_size=26, weight=BOLD, color="#FFD98A")
        lab2.move_to([3.6, 1.6, 0])
        self.add(lab2)
        adv = ["Focus on results", "Improves efficiency", "Better control",
               "Helps corrective action"]
        b2 = [textbox(a, "", 5.6, 0.6, PALETTE[3], hsize=24) for a in adv]
        g2 = VGroup(*b2).arrange(DOWN, buff=0.12)
        g2.next_to(lab2, DOWN, buff=0.25)
        self.add(g2)
        dis = textbox("DISADVANTAGES", "Difficult to measure some results, time consuming,\nneeds trained employees, affected by outside factors",
                      5.6, 1.1, PALETTE[4], hsize=22)
        dis.next_to(g2, DOWN, buff=0.3)
        self.add(dis)


class S22(SlideBase):
    section, title = 22, "Break-even Analysis"
    subtitle = "The point of no profit and no loss"

    def build(self):
        ax = Axes(x_range=[0, 10, 2], y_range=[0, 10, 2],
                  x_length=9.0, y_length=4.6,
                  axis_config={"color": WHITE, "stroke_width": 3})
        ax.move_to([0, -1.0, 0])
        cost = ax.plot(lambda x: 2 + 0.5 * x, x_range=[0, 10], color="#C0453E")
        income = ax.plot(lambda x: x, x_range=[0, 10], color="#3E9B4F")
        dot = Dot(ax.c2p(4, 4), color="#FFD98A", radius=0.12)
        self.add(ax, cost, income, dot)
        leg1 = Text("Total Income - green line", font_size=24, color="#3E9B4F")
        leg1.move_to(ax.c2p(2.2, 9.3))
        leg2 = Text("Total Cost - red line", font_size=24, color="#C0453E")
        leg2.move_to(ax.c2p(2.2, 8.5))
        bp = Text("Break-even Point", font_size=28, weight=BOLD, color="#FFD98A")
        bp.move_to(ax.c2p(6.6, 3.4))
        self.add(leg1, leg2, bp)
        loss = Text("LOSS", font_size=28, weight=BOLD, color="#C0453E")
        loss.move_to(ax.c2p(2.0, 0.9))
        prof = Text("PROFIT", font_size=28, weight=BOLD, color="#3E9B4F")
        prof.move_to(ax.c2p(7.6, 9.0))
        self.add(loss, prof)


class S23(SlideBase):
    section, title = 23, "Risk Management"
    subtitle = "Find risk early, understand it, handle it"

    def build(self):
        centre = textbox("RISK", "Possibility of loss, damage,\nfailure from an uncertain event",
                         5.0, 1.6, PALETTE[4], hsize=32)
        centre.move_to([0, 1.2, 0])
        self.add(centre)
        types = ["Financial", "Environmental", "Political", "Legal", "Strategic",
                 "Business", "Credit", "Technology", "Market", "Reputational"]
        boxes = [textbox(t, "", 2.55, 0.95, PALETTE[i % len(PALETTE)], hsize=24)
                 for i, t in enumerate(types)]
        rows = [VGroup(*boxes[i:i + 5]).arrange(RIGHT, buff=0.3)
                for i in (0, 5)]
        g = VGroup(*rows).arrange(DOWN, buff=0.3)
        g.next_to(centre, DOWN, buff=0.35)
        self.add(g)
        f = Text("Process: Identify  >  Analyse  >  Evaluate  >  Treat  >  Implement  >  Monitor and Review",
                 font_size=26, color="#FFD98A")
        if f.width > 13.0:
            f.scale_to_fit_width(13.0)
        f.next_to(g, DOWN, buff=0.4)
        self.add(f)


class S24(SlideBase):
    section, title = 24, "Uncertainty"
    subtitle = "We cannot predict the future outcome"

    def build(self):
        centre = textbox("Uncertainty", "Future outcome cannot be predicted\n- lack of proper information",
                         8.0, 1.9, PALETTE[5], hsize=32)
        centre.move_to([0, 1.2, 0])
        self.add(centre)
        items = ["Changes in\ncustomer demand", "Government\npolicies",
                 "Economic\nconditions"]
        boxes = [textbox(it.replace("\n", " "), "", 4.0, 1.5, PALETTE[i], hsize=28)
                 for i, it in enumerate(items)]
        g = VGroup(*boxes).arrange(RIGHT, buff=0.4)
        g.next_to(centre, DOWN, buff=0.6)
        self.add(g)
        f = Text("Example: Will the price increase or decrease next year? We do not know.",
                 font_size=26, color="#FFD98A")
        f.next_to(g, DOWN, buff=0.5)
        self.add(f)


class S25(SlideBase):
    section, title = 25, "Quick Revision"
    subtitle = "Thank you for listening - good luck for your exam"

    def build(self):
        topics = ["Strategy  |  Strategic Management  |  Strategic Intent",
                  "Vision and Mission  |  Three Levels  |  Business Environment",
                  "SWOT  |  Porter's Five Forces  |  Value Chain",
                  "Strategy Formulation  |  Growth, Stability, Retrenchment",
                  "Implementation  |  Zero Base Budgeting  |  Performance Budgeting",
                  "Break-even  |  Risk Management  |  Uncertainty"]
        lines = [Text(t, font_size=28) for t in topics]
        g = VGroup(*lines).arrange(DOWN, buff=0.35, aligned_edge=ORIGIN)
        g.move_to([0, -0.5, 0])
        self.add(g)
