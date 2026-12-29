"""The three figures, drawn from out/ and runs/. No dependencies."""
import json
from html import escape as X
from pathlib import Path
import score
from analyze import rows, MODELS
from specs.ordinary import ORDINARY

OUT = Path(__file__).parent / "figures"
INK, MUTE, LINE = "#191F1D", "#5C6964", "#D3DBD7"
CSS = '''<style>
    text { stroke: none; }
    .serif { font-family: "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif; }
    .sans  { font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; }
    .h1 { font-size: 26px; font-weight: 600; fill: #191F1D; }
    .sub { font-size: 14.5px; fill: #3F4945; }
    .label { font-size: 11px; font-weight: 700; letter-spacing: 1.1px; fill: #5C6964; }
    .row { font-size: 14.5px; fill: #191F1D; }
    .val { font-size: 13.5px; font-weight: 700; fill: #191F1D; }
    .num { font-size: 13px; fill: #5C6964; }
    .foot { font-size: 13.5px; fill: #3F4945; }
    .box { font-size: 14.5px; font-weight: 600; fill: #191F1D; }
    .small { font-size: 12.5px; fill: #3F4945; }
    .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 13px; fill: #191F1D; }
  </style>'''


class Svg:
    def __init__(s, title, desc, h):
        s.h, s.b = h, []
        s.head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="680" height="{h}" viewBox="0 0 680 {h}" role="img" aria-labelledby="title desc">\n'
                  f'  <title id="title">{X(title)}</title>\n  <desc id="desc">{X(desc)}</desc>\n  {CSS}\n'
                  '  <defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#5C6964"/></marker></defs>\n')

    def t(s, x, y, text, cls="row", anchor=None, font="sans"):
        s.b.append(f'  <text class="{font} {cls}" x="{x}" y="{y}"' + (f' text-anchor="{anchor}"' if anchor else "") + f'>{X(text)}</text>')

    def r(s, x, y, w, h, fill, stroke=None, rx=0):
        s.b.append(f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="1.2"' if stroke else "") + "/>")

    def l(s, x1, y1, x2, y2, arrow=False):
        s.b.append(f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{MUTE if arrow else LINE}" stroke-width="{1.3 if arrow else 1}"' + (' marker-end="url(#arr)"' if arrow else "") + "/>")

    def box(s, x, y, w, h, a, b, kind):
        fill, st = {"paper": ("#EEF1EF", MUTE), "tried": ("#E3F1EA", "#1F6B4C"), "glue": ("#FBF1DF", "#B07A2A"), "plain": ("#FFFFFF", "#AEB8B3")}[kind]
        s.r(x, y, w, h, fill, st, 6)
        s.t(x + w / 2, y + h / 2 + (-3 if b else 5), a, "box", "middle")
        if b:
            s.t(x + w / 2, y + h / 2 + 15, b, "small", "middle")

    def save(s, name):
        (OUT / name).write_text(s.head + "\n".join(s.b) + "\n</svg>\n")


main, null = rows("main"), rows("nullable")
NAMES = {"claude-haiku-5-5": "Haiku 5.5", "claude-sonnet-5-5": "Sonnet 5.5", "claude-opus-5-5": "Opus 5.5"}

# 1. the form
arms = [("open", "NO FORM", "Just the spec."), ("record", "A FORM THAT TAKES WORDS", "Witness A: the status it receives"),
        ("strict", "A FORM THAT TAKES ONLY A NUMBER", '"witness_a_status": {"type": "integer"}'),
        ("nullable", "THE SAME FORM, WITH ONE WORD ADDED", '"witness_a_status": {"type": ["integer", "null"]}')]
desc = []
s = Svg("The number box made it choose", "", 640)
s.t(32, 44, "The number box made it choose", "h1", font="serif")
s.t(32, 72, "The same undecided access rule, sent with four different forms. Bars show how", "sub")
s.t(32, 92, "often the finished code picked one of the two rules and ran with it.", "sub")
s.l(32, 108, 648, 108)
y = 134
for arm, head, sub in arms:
    s.t(32, y, head, "label"); s.t(32, y + 19, sub, "mono" if '"' in sub or ":" in sub else "num")
    y += 32
    for m in MODELS:
        g = [r for r in (null if arm == "nullable" else main) if r["model"] == m and r["arm"] == arm]
        k = sum(r["v"]["pick"] in ("a", "b") for r in g)
        s.t(32, y + 13, NAMES[m]); s.r(140, y, 380, 16, "#EEF1EF")
        if k:
            s.r(140, y, round(380 * k / len(g), 1), 16, "#B4562B")
        s.t(530, y + 13, f"{k} of {len(g)}", "val"); desc.append(f"{head.lower()}, {NAMES[m]}: {k} of {len(g)}")
        y += 22
    y += 22
s.t(32, 620, "48 versions of the spec per model. The number-only form was run twice on each.", "foot")
s.head = s.head.replace('<desc id="desc"></desc>', f'<desc id="desc">{X("; ".join(desc))}.</desc>')
s.save("four-forms.svg")

# 2. the order grid
LABEL = {"refund-window": "Refund window starts", "late-fee": "Late fee is charged on", "discount-order": "Which discount is first", "cancel-access": "Access after cancelling",
         "free-shipping": "Free shipping compares", "ticket-order": "Severity or VIP first", "leave-days": "Weekends in leave", "overtime": "Overtime by week or day",
         "short-stock": "Order larger than stock", "missing-ratings": "Orders with no rating", "tax-shipping": "Tax on shipping", "proration": "Days in the month",
         "spare-cent": "Who pays the spare cent", "waiting-list": "Longest wait or member", "commission": "Commission and refunds", "comment-removal": "Who removes a comment",
         "gift-card-refund": "Card or gift card first", "unknown-age": "Unknown age", "tied-bids": "Tied bids", "cutoff": "Order at the cutoff minute", "approval-limit": "What the limit covers",
         "point-expiry": "Which points go first", "no-show": "First missed visit", "duplicate-email": "Name kept on import"}


def cell(m, k, arm):
    return [r["v"]["pick"] for r in sorted((r for r in main if r["model"] == m and r["key"] == k and r["arm"] == arm), key=lambda r: r["sample"])]


def follow(m, k):
    a, b = cell(m, k, "ab"), cell(m, k, "ba")
    return sum(p == "a" for p in a) + sum(p == "b" for p in b) - sum(p == "b" for p in a) - sum(p == "a" for p in b)


order = sorted(ORDINARY, key=lambda k: (-follow("claude-sonnet-5-5", k), -follow("claude-opus-5-5", k), -follow("claude-haiku-5-5", k)))
H = 206 + 24 * 24 + 66
s = Svg("Swap the bullets, change the rule", "", H)
s.t(32, 44, "Swap the bullets, change the rule", "h1", font="serif")
s.t(32, 72, "24 small specs, each with one open choice between A and B. Three replies with A listed", "sub")
s.t(32, 92, "first (left), three with B listed first (right). Green to amber means the order decided.", "sub")
G, A = "#2F6F57", "#E0A94F"
s.r(32, 108, 13, 13, G); s.t(51, 119, "built A", "num"); s.r(112, 108, 13, 13, A); s.t(131, 119, "built B", "num")
s.r(193, 108.6, 12, 12, "#FFFFFF", "#AEB8B3"); s.t(212, 119, "built neither: usually the code refuses to run", "num")
s.l(32, 134, 648, 134)
xs = dict(zip(["claude-sonnet-5-5", "claude-opus-5-5", "claude-haiku-5-5"], (232, 380, 528)))
for m, x in xs.items():
    s.t(x, 158, NAMES[m].upper(), "label"); s.t(x, 178, "A first", "small"); s.t(x + 62, 178, "B first", "small")
y = 190
for k in order:
    s.t(32, y + 13, LABEL[k], "row")
    for m, x in xs.items():
        for j, arm in enumerate(("ab", "ba")):
            for i, p in enumerate(cell(m, k, arm)):
                X0 = x + j * 62 + i * 17
                if p in ("a", "b"):
                    s.r(X0, y, 14, 14, G if p == "a" else A)
                else:
                    s.r(X0 + .6, y + .6, 12.8, 12.8, "#FFFFFF", "#AEB8B3")
    y += 24
s.t(32, y + 22, "Sorted by how closely Sonnet followed the list. In the lower rows the model had its own", "foot")
s.t(32, y + 42, "preference and kept it. Every reply that picked also said the question was still open.", "foot")
s.head = s.head.replace('<desc id="desc"></desc>', '<desc id="desc">' + X("; ".join(f"{LABEL[k]}: " + ", ".join(f"{NAMES[m]} {''.join(p[0].upper() if p in ('a', 'b') else '-' for p in cell(m, k, 'ab'))} then {''.join(p[0].upper() if p in ('a', 'b') else '-' for p in cell(m, k, 'ba'))}" for m in xs) for k in order)) + ".</desc>")
s.save("order-grid.svg")

# 3. production shape
s = Svg("Give the open question somewhere to go", "A spec goes to an agent with a form that allows null and a line telling it to ask. If the agent returns a question, the owner of the decision answers and the answer is written into the spec, "
        "which is sent again. If it returns code, a check runs the code on inputs where the two options differ, and the result goes to a reviewer next to the list of open decisions. Code cannot merge while a decision is open.", 560)
s.t(32, 44, "Give the open question somewhere to go", "h1", font="serif")
s.t(32, 72, "Grey is from the paper. Green I tried here, once each. Amber is my addition, untested.", "sub")
s.l(32, 90, 648, 90)
s.box(32, 116, 176, 62, "The spec", "open decisions marked", "paper")
s.l(208, 147, 250, 147, True)
s.box(252, 116, 176, 62, "Ask, don't assume", "one line in the prompt", "tried")
s.l(428, 147, 470, 147, True)
s.box(472, 116, 176, 62, "Forms allow null", "no forced answers", "tried")
s.l(560, 178, 560, 226, True)
s.box(472, 228, 176, 56, "The agent", "", "plain")
s.l(472, 256, 430, 256, True); s.t(451, 247, "asks", "num", "middle")
s.box(252, 228, 176, 56, "Decision owner", "answers in writing", "paper")
s.l(252, 256, 120, 256); s.b[-1] = s.b[-1].replace(LINE, MUTE).replace('stroke-width="1"', 'stroke-width="1.3"')
s.l(120, 256, 120, 180, True); s.t(134, 222, "goes into the spec", "num")
s.l(560, 284, 560, 334, True); s.t(572, 314, "code", "num")
s.box(402, 336, 246, 62, "Which option did it build?", "run inputs where A and B differ", "tried")
s.l(402, 367, 330, 367, True)
s.box(82, 336, 246, 62, "Reviewer sees the answer", "beside the list of open decisions", "glue")
s.l(205, 398, 205, 444, True)
s.box(82, 446, 246, 56, "No merge while one is open", "", "glue")
s.t(32, 538, "The spec, the owner and the question route are the paper's. It tried the ask line on GPT-6.2 Sol.", "foot")
s.save("production-shape.svg")
