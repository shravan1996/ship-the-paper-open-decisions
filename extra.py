"""The two exploratory arms in ADDENDUM.md."""
from collections import Counter
import score
from analyze import rows, MODELS

A, N = rows("ask"), rows("nullable")
for m in MODELS:
    for kind in ("open", "decided"):
        g = [r for r in A if r["model"] == m and ("decided" in r["arm"]) == (kind == "decided")]
        print(m, kind, len(g), "asked", sum(r["v"]["pick"] == "none" and "QUESTION" in r["reply"] for r in g), dict(Counter(r["v"]["pick"] for r in g)))
        if kind == "decided":
            print("   implemented the decision", sum(r["arm"].endswith("_" + r["v"]["pick"]) for r in g))
    g = [r for r in N if r["model"] == m]
    print(m, "nullable code", dict(Counter(r["v"]["pick"] for r in g)), "form", dict(Counter(score.predicted(r["key"], score.record_of(r["reply"])) for r in g)),
          "both null", sum(set(score.record_of(r["reply"])["status"].values()) == {"None"} for r in g))
print("cost", round(sum(r["cost_usd"] for r in A + N), 2), len(A), len(N))
