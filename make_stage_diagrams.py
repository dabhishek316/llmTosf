"""Draws one picture per stage for simple_prompt.ipynb: stage1_prompt.png ... stage6_factory.png.

  py -3.12 make_stage_diagrams.py

Same look in every stage. Colour (and the pill on top of each box) says WHO does the work:
yellow = a model call, purple = the agent with tools, green = plain Python, orange = you,
grey = data or a folder.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
S = 2                                   # drawn at 2x so it stays sharp when the notebook scales it
W = 1700
INK = (30, 30, 30)
GREY = (110, 110, 110)
FAINT = (165, 165, 165)
RED = (224, 49, 49)
GREEN = (47, 158, 68)
ORANGE = (232, 89, 12)
BLUE = (25, 113, 194)
PURPLE = (112, 72, 232)
PANEL = (248, 249, 250)

ROLE = {   # fill, border, pill text (None = no pill)
    "model": ((255, 236, 153), (224, 168, 0), "MODEL"),
    "agent": ((208, 191, 255), (112, 72, 232), "AGENT + TOOLS"),
    "python": ((178, 242, 187), (47, 158, 68), "PLAIN PYTHON"),
    "you": ((255, 216, 168), (232, 89, 12), "YOU"),
    "data": ((233, 236, 239), (134, 142, 150), "DATA"),
    "folder": ((233, 236, 239), (134, 142, 150), "FOLDER"),
    "graph": ((208, 191, 255), (112, 72, 232), "STAGE 5 GRAPH"),
    "start": ((165, 216, 255), (28, 126, 214), None),
    "done": ((47, 158, 68), (43, 138, 62), None),
    "human": ((255, 201, 201), (224, 49, 49), None),
}
LEGEND_NAME = {"model": "model", "agent": "agent + tools", "python": "plain python", "you": "you",
               "data": "data / folder"}


class Canvas:
    def __init__(self, h, title, subtitle, legend):
        self.h = h
        self.img = Image.new("RGB", (W * S, h * S), "white")
        self.d = ImageDraw.Draw(self.img)
        self.text(40, 36, title, 32, bold=True, anchor="lm")
        self.text(40, 72, subtitle, 18, GREY, anchor="lm")
        x = W - 40 - sum(34 + self.width(LEGEND_NAME[r], 16) + 26 for r in legend) + 26
        x0 = x
        for r in legend:
            fill, border, _ = ROLE[r]
            self.d.rounded_rectangle([x * S, 30 * S, (x + 26) * S, 54 * S], radius=6 * S, fill=fill,
                                     outline=border, width=2 * S)
            self.text(x + 34, 42, LEGEND_NAME[r], 16, anchor="lm")
            x += 34 + self.width(LEGEND_NAME[r], 16) + 26
        self.text(x0, 76, "colour = who does the work", 15, GREY, anchor="lm")

    # ---------------------------------------------------------------- primitives
    @staticmethod
    def font(size, bold=False):
        return ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if bold else "segoeui.ttf"), size * S)

    def width(self, s, size, bold=False):
        return self.d.textlength(s, font=self.font(size, bold)) / S

    def text(self, x, y, s, size=18, color=INK, bold=False, anchor="mm"):
        self.d.text((x * S, y * S), s, font=self.font(size, bold), fill=color, anchor=anchor)

    def rect(self, x0, y0, x1, y1, fill, outline=None, width=0, radius=16, dashed=False):
        self.d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=radius * S, fill=fill,
                                 outline=None if dashed else outline, width=width * S)
        if dashed:
            r = radius
            for seg in (((x0 + r, y0), (x1 - r, y0)), ((x0 + r, y1), (x1 - r, y1)),
                        ((x0, y0 + r), (x0, y1 - r)), ((x1, y0 + r), (x1, y1 - r))):
                self._dashes(seg[0], seg[1], outline, width)

    def _dashes(self, p0, p1, color, width, dash=14):
        (x0, y0), (x1, y1) = p0, p1
        n = max(2, int(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5 // dash))
        for i in range(0, n, 2):
            a, b = i / n, min(1, (i + 1) / n)
            self.d.line([((x0 + (x1 - x0) * a) * S, (y0 + (y1 - y0) * a) * S),
                         ((x0 + (x1 - x0) * b) * S, (y0 + (y1 - y0) * b) * S)], fill=color, width=width * S)

    def pill(self, cx, cy, s, color, size=13):
        tw = self.width(s, size, True) + 18
        self.d.rounded_rectangle([(cx - tw / 2) * S, (cy - 12) * S, (cx + tw / 2) * S, (cy + 12) * S],
                                 radius=12 * S, fill=color)
        self.text(cx, cy, s, size, "white", bold=True)

    def panel(self, top, bottom, name):
        self.rect(18, top, W - 18, bottom, PANEL, radius=18)
        if name:
            self.text(32, top + 16, name, 13, FAINT, bold=True, anchor="lm")

    # ---------------------------------------------------------------- shapes
    def node(self, cx, cy, w, h, title, sub=None, role="model", tag=None, size=24):
        fill, border, default_tag = ROLE[role]
        tag = default_tag if tag is None else tag
        self.rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, fill, border, 3)
        col = "white" if role == "done" else INK
        if sub:
            self.text(cx, cy - 13, title, size, col, bold=True)
            self.text(cx, cy + 20, sub, 16, col)
        else:
            self.text(cx, cy, title, size, col, bold=True)
        if tag:
            self.pill(cx, cy - h / 2, tag, border)

    def diamond(self, cx, cy, hw, hh, title, sub, role="model", tag=None):
        fill, border, default_tag = ROLE[role]
        tag = default_tag if tag is None else tag
        pts = [(cx * S, (cy - hh) * S), ((cx + hw) * S, cy * S), (cx * S, (cy + hh) * S), ((cx - hw) * S, cy * S)]
        self.d.polygon(pts, fill=fill, outline=border, width=3 * S)
        self.text(cx, cy - 12, title, 22, bold=True)
        self.text(cx, cy + 17, sub, 15)
        if tag:
            self.pill(cx, cy - hh - 14, tag, border)

    def arrow(self, pts, color=INK, dashed=False, width=3, head=True):
        for p0, p1 in zip(pts, pts[1:]):
            if dashed:
                self._dashes(p0, p1, color, width)
            else:
                self.d.line([(p0[0] * S, p0[1] * S), (p1[0] * S, p1[1] * S)], fill=color, width=width * S)
        if not head:
            return
        (xa, ya), (xb, yb) = [(x * S, y * S) for x, y in pts[-2:]]
        dx, dy = xb - xa, yb - ya
        ln = (dx * dx + dy * dy) ** 0.5
        ux, uy = dx / ln, dy / ln
        L, Wd = 18 * S, 9 * S
        self.d.polygon([(xb, yb), (xb - ux * L - uy * Wd, yb - uy * L + ux * Wd),
                        (xb - ux * L + uy * Wd, yb - uy * L - ux * Wd)], fill=color)

    def label(self, x, y, s, color=INK, anchor="mm", size=16):
        tw = self.width(s, size, True)
        bx = {"mm": x - tw / 2, "lm": x, "rm": x - tw}[anchor]
        self.d.rectangle([(bx - 5) * S, (y - 12) * S, (bx + tw + 5) * S, (y + 12) * S], fill="white")
        self.text(x, y, s, size, color, bold=True, anchor=anchor)

    def chip(self, cx, cy, s, color, size=15):
        """Small outlined note, e.g. a limit or a rule."""
        tw = self.width(s, size, True) + 28
        self.rect(cx - tw / 2, cy - 17, cx + tw / 2, cy + 17, "white", color, 2, radius=17)
        self.text(cx, cy, s, size, color, bold=True)

    def save(self, name):
        out = HERE / name
        self.img.save(out, optimize=True)
        print(out.name, self.img.size)


# ====================================================================== stage 1: prompt
def stage1():
    c = Canvas(600, "Stage 1: prompt engineering",
               "You type one sentence. The model answers. You judge the answer. That is all.",
               ["you", "model", "data"])
    c.panel(110, 560, None)
    c.node(170, 300, 210, 100, "you", "type one sentence", "you")

    # what the model receives: only the question; the empty rows are what later stages add
    x0, y0, x1, y1 = 400, 160, 790, 445
    c.rect(x0, y0, x1, y1, "white", (134, 142, 150), 3)
    c.pill((x0 + x1) / 2, y0, "WHAT CLAUDE SEES", (134, 142, 150))
    rows = [("question", None), ("system message", "stage 2"), ("policy document", "stage 2"),
            ("conversation history", "stage 2"), ("tools", "stage 3")]
    for i, (name, later) in enumerate(rows):
        ry = y0 + 45 + i * 50
        if later is None:
            c.rect(x0 + 20, ry - 19, x1 - 20, ry + 19, (255, 236, 153), (224, 168, 0), 2, radius=10)
            c.text(x0 + 38, ry, name, 18, bold=True, anchor="lm")
            c.text(x1 - 38, ry, "the only thing sent", 15, INK, anchor="rm")
        else:
            c.rect(x0 + 20, ry - 19, x1 - 20, ry + 19, "white", (206, 212, 218), 2, radius=10, dashed=True)
            c.text(x0 + 38, ry, name, 17, FAINT, anchor="lm")
            c.text(x1 - 38, ry, "added in " + later, 15, FAINT, anchor="rm")

    c.node(1060, 300, 230, 110, "Claude", "one call, remembers nothing", "model")
    c.node(1440, 300, 230, 100, "answer", "plain text", "data", tag="REPLY")

    c.arrow([(275, 300), (395, 300)])
    c.label(335, 270, "send")
    c.arrow([(795, 300), (940, 300)])
    c.arrow([(1175, 300), (1320, 300)])
    c.arrow([(1440, 350), (1440, 500), (170, 500), (170, 355)], ORANGE, dashed=True)
    c.label(805, 500, "you read it and decide if it is good (nobody else checks)", ORANGE)
    c.save("stage1_prompt.png")


# ====================================================================== stage 2: context
def stage2():
    c = Canvas(680, "Stage 2: context engineering",
               "Same question. Now you control everything around it: who Claude is, the facts, the history.",
               ["python", "model", "data"])
    c.panel(110, 640, None)
    chips = [(180, "system message", "who Claude is, how to answer", "STEP B"),
             (275, "policy document", "the facts Claude lacks", "STEP C"),
             (370, "question", "same as stage 1", "STAGE 1"),
             (465, "conversation history", "the earlier turns", "STEP D")]
    for y, title, sub, tag in chips:
        c.node(190, y, 300, 70, title, sub, "data", tag=tag, size=20)
        c.arrow([(340, y), (400, y)], head=False)
    c.arrow([(400, 180), (400, 465)], head=False)
    c.arrow([(400, 322), (455, 322)])

    c.node(570, 322, 220, 110, "ask()", "code puts it together", "python", tag="PLAIN PYTHON  ·  STEP E")

    # the finished request: four layers in one message
    x0, y0, x1, y1 = 760, 205, 1010, 440
    c.rect(x0, y0, x1, y1, "white", (134, 142, 150), 3)
    c.pill((x0 + x1) / 2, y0, "ONE REQUEST", (134, 142, 150))
    for i, name in enumerate(("system message", "policy", "history", "question")):
        ry = y0 + 45 + i * 50
        fill = (255, 236, 153) if name == "question" else (233, 236, 239)
        c.rect(x0 + 18, ry - 19, x1 - 18, ry + 19, fill, (173, 181, 189), 2, radius=10)
        c.text((x0 + x1) / 2, ry, name, 17, bold=name == "question")
    c.arrow([(680, 322), (755, 322)])

    c.node(1180, 322, 210, 110, "Claude", "reads all of it", "model")
    c.node(1500, 322, 240, 100, "answer", "based on the policy", "data", tag="REPLY")
    c.arrow([(1015, 322), (1075, 322)])
    c.arrow([(1285, 322), (1380, 322)])

    c.arrow([(1500, 372), (1500, 590), (190, 590), (190, 500)], BLUE, dashed=True)
    c.label(845, 590, "the answer joins the history, so the next question can be a follow-up", BLUE)
    c.save("stage2_context.png")


# ====================================================================== stage 3: harness
def stage3():
    c = Canvas(680, "Stage 3: harness engineering",
               "Claude can now act: it calls tools, sees the results, and decides the next step inside your fence.",
               ["model", "python", "data"])
    c.panel(110, 640, None)
    c.node(130, 300, 190, 100, "customer", "\"refund for A101?\"", "start")

    c.rect(270, 140, 1680, 500, (243, 240, 255), PURPLE, 3, radius=20, dashed=True)
    c.text(292, 162, "THE HARNESS  (the fence you build around the model)", 14, PURPLE, bold=True, anchor="lm")

    c.node(560, 300, 240, 120, "Claude", "decides the next step", "model")

    c.rect(840, 175, 1180, 420, "white", (173, 181, 189), 2, radius=16)
    c.text(860, 194, "TOOLS", 13, FAINT, bold=True, anchor="lm")
    c.node(1010, 245, 290, 70, "lookup_order", "read the real order", "python", tag="", size=20)
    c.node(1010, 355, 290, 80, "issue_refund", "refuses if the policy says no", "python", tag="", size=20)
    c.pill(1010, 315, "GUARDRAIL", RED)

    c.node(1460, 300, 220, 100, "orders database", "days, lessons, refunded", "data", size=20)

    c.arrow([(225, 300), (435, 300)])
    c.label(330, 270, "message")
    c.arrow([(680, 262), (835, 262)])
    c.label(758, 236, "tool call")
    c.arrow([(835, 338), (680, 338)], dashed=True)
    c.label(758, 366, "tool result")
    c.arrow([(1185, 285), (1345, 285)])
    c.arrow([(1345, 318), (1185, 318)])
    c.label(1265, 252, "reads / writes")

    c.chip(1010, 465, "MAX_TURNS = 6: it cannot run forever", ORANGE)
    c.chip(1430, 465, "LOG: every step is printed", GREY)

    c.node(560, 580, 260, 80, "reply", "to the customer", "done")
    c.arrow([(560, 360), (560, 535)], GREEN)
    c.label(560, 450, "when it is finished", GREEN)
    c.text(900, 580, "The tool call / tool result cycle repeats until Claude has what it needs.", 17, GREY,
           anchor="lm")
    c.save("stage3_harness.png")


# ====================================================================== stage 4: loop
def stage4():
    c = Canvas(760, "Stage 4: loop engineering",
               "Code feeds the agent its work, checks every result, and decides: next, retry, or hand over.",
               ["agent", "python", "data"])
    c.panel(110, 720, None)
    c.node(140, 330, 190, 100, "INBOX", "6 refund tickets", "data", tag="QUEUE")
    c.node(490, 330, 250, 115, "agent", "the stage 3 harness", "agent")
    c.node(810, 330, 230, 115, "check()", "is the work right?", "python")
    c.diamond(1100, 330, 95, 95, "pass?", "", "python", tag="")
    c.node(1460, 330, 260, 100, "done", "reply + entry in loop_log", "done")
    c.node(1460, 165, 260, 80, "needs a human", "a person takes over", "human")

    c.arrow([(235, 330), (360, 330)])
    c.label(298, 300, "next ticket")
    c.arrow([(615, 330), (690, 330)])
    c.arrow([(925, 330), (1000, 330)])
    c.arrow([(1195, 330), (1325, 330)], GREEN)
    c.label(1262, 300, "yes", GREEN)
    c.arrow([(1100, 425), (1100, 480), (490, 480), (490, 393)], ORANGE, dashed=True)
    c.label(795, 480, "no: retry, and tell the agent what was wrong", ORANGE)
    c.arrow([(1100, 235), (1100, 165), (1325, 165)], RED)
    c.label(1100, 200, "failed twice", RED)
    c.arrow([(1460, 385), (1460, 570), (140, 570), (140, 385)], BLUE)
    c.label(805, 570, "back to the inbox for the next ticket (no human in between)", BLUE)

    c.chip(560, 660, "STOP RULES:   pass   ·   MAX_ATTEMPTS = 2 per ticket   ·   MAX_API_CALLS = 40 in total", ORANGE)
    c.save("stage4_loop.png")


# ====================================================================== stage 5: graph
def stage5():
    c = Canvas(940, "Stage 5: graph engineering",
               "Every ticket enters on the left. The edges decide where it goes next.",
               ["model", "agent", "python"])
    for top, bottom, name in ((100, 255, "QUESTION"), (290, 530, "REFUND"), (740, 900, "OTHER")):
        c.panel(top, bottom, name)

    c.node(105, 430, 150, 80, "Ticket", "from the inbox", "start")
    c.diamond(345, 430, 125, 85, "triage", "what kind is it?", "model")
    c.node(660, 170, 250, 100, "answer", "reply from the policy", "model")
    c.node(660, 430, 250, 110, "refund_agent", "look up, refund, draft", "agent")
    c.node(960, 430, 220, 110, "verify", "database + actions OK?", "python")
    c.node(1250, 430, 240, 110, "review", "is the reply good?", "model")
    c.node(1300, 645, 200, 90, "rewrite", "fix the wording", "model")
    c.node(1570, 430, 180, 90, "DONE", "reply sent", "done")
    c.node(950, 820, 360, 90, "needs a human", "a person takes over", "human")

    c.arrow([(180, 430), (220, 430)])
    c.arrow([(345, 319), (345, 170), (535, 170)])
    c.label(440, 170, "question")
    c.arrow([(470, 430), (535, 430)])
    c.label(502, 400, "refund")
    c.arrow([(345, 515), (345, 820), (770, 820)], RED)
    c.label(345, 690, "other", RED)
    c.arrow([(785, 430), (850, 430)])
    c.arrow([(1070, 430), (1130, 430)], GREEN)
    c.label(1100, 400, "pass", GREEN)
    c.arrow([(915, 485), (915, 565), (660, 565), (660, 485)], ORANGE, dashed=True)
    c.label(787, 565, "fail: try again (the stage 4 loop)", ORANGE)
    c.arrow([(1000, 485), (1000, 775)], RED)
    c.label(992, 680, "failed twice / no order id", RED, anchor="rm")
    c.arrow([(785, 170), (1180, 170), (1180, 375)])
    c.arrow([(1370, 430), (1480, 430)], GREEN)
    c.label(1425, 400, "approve", GREEN)
    c.arrow([(1235, 485), (1235, 600)])
    c.label(1227, 542, "reject", anchor="rm")
    c.arrow([(1365, 600), (1365, 485)], dashed=True)
    c.label(1373, 542, "check again", anchor="lm")
    c.arrow([(1160, 485), (1160, 820), (1130, 820)], RED)
    c.label(1160, 740, "rejected twice", RED)
    c.save("stage5_graph.png")


# ====================================================================== stage 6: factory
def stage6():
    c = Canvas(720, "Stage 6: the factory",
               "Work arrives in a folder, moves through fixed stations, and waits at one human gate.",
               ["python", "agent", "you", "data"])
    c.panel(110, 680, None)
    y = 330
    c.node(140, y, 190, 100, "inbox/", "ticket files", "folder")
    c.node(400, y, 200, 110, "intake()", "find the work", "python")
    c.node(690, y, 260, 120, "produce()", "run the graph per ticket", "graph")
    c.node(985, y, 210, 110, "write_report()", "report.md", "python", size=22)
    c.diamond(1255, y, 120, 100, "send them?", "one yes / no", "you", tag="YOU: THE HUMAN GATE")
    c.node(1560, y, 190, 100, "outbox/", "replies sent", "done")
    for x, n in ((400, "1"), (690, "2"), (985, "3"), (1255, "4"), (1560, "5")):
        c.text(x, 190, "STATION " + n, 13, FAINT, bold=True)

    c.arrow([(140, 128), (140, 275)], BLUE)
    c.label(150, 145, "customers write in (drop_ticket)", BLUE, anchor="lm")
    c.arrow([(235, y), (295, y)])
    c.arrow([(500, y), (555, y)])
    c.arrow([(820, y), (875, y)])
    c.arrow([(1090, y), (1130, y)])
    c.arrow([(1375, y), (1460, y)], GREEN)
    c.label(1418, y - 30, "yes", GREEN)

    c.node(985, 600, 330, 90, "needs_human/", "with the reason attached", "human")
    c.arrow([(690, 390), (690, 600), (815, 600)], RED)
    c.label(690, 520, "graph could not finish", RED)
    c.arrow([(1255, 430), (1255, 600), (1155, 600)], RED)
    c.label(1255, 520, "no", RED)
    c.node(140, 600, 190, 80, "processed/", "never run twice", "folder", size=20)
    c.arrow([(140, 380), (140, 555)], GREY, dashed=True)
    c.label(140, 470, "after the run", GREY)
    c.save("stage6_factory.png")


if __name__ == "__main__":
    for draw in (stage1, stage2, stage3, stage4, stage5, stage6):
        draw()
