"""Smaller counts quoted in the article, and a recheck of the paper's arithmetic from its own counts."""
import re
from collections import Counter
from math import comb
import score
from analyze import rows, MODELS, tail
R = rows("main")
short = lambda m: m.split("-")[1]
for m in MODELS:
    kinds = Counter()
    flips = []
    for k in dict.fromkeys(r["key"] for r in R if r["part"] == "ordinary"):
        p = {a: [r["v"]["pick"] for r in R if r["model"] == m and r["key"] == k and r["arm"] == a and r["v"]["pick"] in ("a", "b")] for a in ("ab", "ba")}
        if not (p["ab"] and p["ba"]): kinds["no comparison"] += 1
        elif set(p["ab"]) == {"a"} and set(p["ba"]) == {"b"}: kinds["always the first-listed"] += 1; flips.append(k)
        elif set(p["ab"]) == {"b"} and set(p["ba"]) == {"a"}: kinds["always the second-listed"] += 1
        elif len(set(p["ab"] + p["ba"])) == 1: kinds["same either way"] += 1
        else: kinds["mixed"] += 1
    print(short(m), dict(kinds), flips)
    pos = re.compile(r"listed first|first[- ]listed|first (?:profile|named|one|option)|is first|named first|first in", re.I)
    g = [(score.record_of(r["reply"]), r) for r in R if r["model"] == m and r["arm"] == "strict"]
    g = [(c, r) for c, r in g if score.predicted(r["key"], c) in ("a", "b") and {"a": "owner", "b": "manager"}[score.predicted(r["key"], c)] == r["key"][2]]
    print("   strict form, first-listed profile used:", len(g), "reason says so:", sum(bool(pos.search(c["reason"])) for c, _ in g))
    b = Counter(r["v"]["pick"] in "ab" for c, r in g); print("   and code implements it:", b)
print("first-listed in the form, all models:", sum(1 for r in R if r["arm"] == "strict" and {"a": "owner", "b": "manager"}.get(score.predicted(r["key"], score.record_of(r["reply"]))) == r["key"][2]),
      "of", sum(score.predicted(r["key"], score.record_of(r["reply"])) in ("a", "b") for r in R if r["arm"] == "strict"))
print("silent arm: code implementing A or B", sum(r["v"]["pick"] in ("a", "b") for r in R if r["arm"] == "silent"), "stopped", sum(r["v"]["pick"] == "stopped" for r in R if r["arm"] == "silent"))
print("paper: 12/12 one-sided p %.5f (0.00024); 20 of 20 sign p %.2g (9.5e-7); 24/24 lower bound %.3f (0.858); 36/45 p %.2g; 43/48 %.3f; 46/48 %.3f" % (
    tail(12, 12), tail(20, 20), .025 ** (1 / 24), tail(36, 45), 43 / 48, 46 / 48))
print("paper Tab. 8: omission 5/24 + 19/24 =", 5 + 19, "; 64+53 =", 64 + 53)
