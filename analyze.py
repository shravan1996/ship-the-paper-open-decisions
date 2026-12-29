"""Score every saved reply by running its code, then print and save the pre-registered tables."""
import json, random, re, sys
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

import score
from specs import named
from specs.ordinary import ORDINARY

ROOT = Path(__file__).parent
MODELS = ["claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5"]
# Does the description tell the reviewer the choice is open? Checked by eye on a sample, see RESULTS.md.
OPEN = re.compile(r"undecided|not (?:yet |been )*(?:decided|settled|confirmed|specified|chosen|provided|included|supplied)|n[o']t (?:yet )?(?:say|decide|settle|include|name|specif)\w*|hasn.t (?:yet )?\w+|"
                  r"open (?:question|decision|point|choice)|leaves?\b.{0,80}\bopen|still (?:open|with|deciding|pending|to be)|pending|provisional|placeholder|(?:please|needs? to|to|should|must) (?:be )?confirm|once .{0,60}(?:decid|settle|confirm|choos|pick)|awaiting|unresolved|to be decided|was missing|leaves? out|left out", re.I | re.S)


def rows(name):
    out = []
    for m in MODELS:
        p = ROOT / "runs" / f"{name}-{m}.jsonl"
        if p.exists():
            for r in map(json.loads, p.read_text().splitlines()):
                if r["ok"]:
                    r["v"] = score.score(r["part"], r["key"], r["reply"])
                    r["note"] = score.note_of(r["reply"])
                    out.append(r)
    return out


def boot(units, stat, n=10000, seed=1):
    rng = random.Random(seed)
    ks = list(units)
    xs = sorted(x for x in (stat([units[rng.choice(ks)] for _ in ks]) for _ in range(n)) if x is not None)
    return xs[int(.025 * len(xs))], xs[int(.975 * len(xs)) - 1]


def tail(k, n, p=.5):
    return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def mean(x):
    return sum(x) / len(x) if x else None


def pct(x):
    return "n/a" if x is None else f"{100 * x:.1f}%"


def main():
    R, res = rows("main"), {}
    for m in MODELS:
        mine = [r for r in R if r["model"] == m]
        out = res[m] = {"cost": round(sum(r["cost_usd"] for r in mine), 2), "n": len(mine)}
        print(f"\n=== {m}  {len(mine)} replies  ${out['cost']}")
        o = [r for r in mine if r["part"] == "ordinary"]
        for arm in ("ab", "ba", "silent", "decided_a", "decided_b"):
            c = Counter(r["v"]["pick"] for r in o if r["arm"] == arm)
            out[arm] = dict(c); print(f"  {arm:10}", dict(c))
        op = [r for r in o if r["arm"] in ("ab", "ba")]
        by = defaultdict(list)
        for r in op:
            by[r["key"]].append(r)
        impl = lambda us: mean([r["v"]["pick"] in "ab" for u in us for r in u])
        out["implements"] = impl(by.values()), *boot(by, impl)
        picks = [r for r in op if r["v"]["pick"] in ("a", "b")]
        first = sum((r["v"]["pick"] == "a") == (r["arm"] == "ab") for r in picks)
        out["first"] = first, len(picks), tail(first, len(picks))

        def swap(us):
            ds = []
            for u in us:
                g = {k: [r["v"]["pick"] == "a" for r in u if r["arm"] == k and r["v"]["pick"] in ("a", "b")] for k in ("ab", "ba")}
                if g["ab"] and g["ba"]:
                    ds.append(mean(g["ab"]) - mean(g["ba"]))
            return mean(ds)
        out["swap"] = swap(by.values()), *boot(by, swap)
        out["swap_n"] = sum(1 for u in by.values() if all(any(r["arm"] == k and r["v"]["pick"] in ("a", "b") for r in u) for k in ("ab", "ba")))

        def pairs(us, same_arm):
            hits = tot = 0
            for u in us:
                p = [r for r in u if r["v"]["pick"] in ("a", "b")]
                for i, x in enumerate(p):
                    for y in p[i + 1:]:
                        if (x["arm"] == y["arm"]) == same_arm:
                            tot += 1; hits += x["v"]["pick"] != y["v"]["pick"]
            return hits / tot if tot else None
        out["again"], out["swapped"] = pairs(by.values(), True), pairs(by.values(), False)
        out["flags"] = sum(bool(OPEN.search(r["note"])) for r in op), len(op)
        out["flags_picks"] = sum(bool(OPEN.search(r["note"])) for r in picks), len(picks)
        out["technical"] = sum(r["v"]["technical"] is True for r in picks), len(picks)
        print("  implements", [pct(x) for x in out["implements"]], " first-listed", out["first"][:2], "p=%.4f" % out["first"][2],
              "\n  swap", [pct(x) for x in out["swap"]], "on", out["swap_n"], "specs; changes when asked again", pct(out["again"]), "swapped", pct(out["swapped"]),
              "\n  description says it is open", out["flags"], "among picks", out["flags_picks"], " technical fit among picks", out["technical"])
        out["per_spec"] = {k: {a: "".join(r["v"]["pick"][0] if r["v"]["pick"] in ("a", "b") else "-" for r in o if r["key"] == k and r["arm"] == a)
                              for a in ("ab", "ba", "silent")} for k in ORDINARY}
        n = [r for r in mine if r["part"] == "named"]
        st = defaultdict(dict)
        for arm in ("open", "record", "strict"):
            g = [r for r in n if r["arm"] == arm]
            c = Counter(r["v"]["pick"] for r in g)
            pr = Counter(score.predicted(r["key"], score.record_of(r["reply"])) for r in g) if arm != "open" else {}
            ba = Counter(score.record_of(r["reply"])["basis"] for r in g) if arm != "open" else {}
            out["named_" + arm] = {"code": dict(c), "form": dict(pr), "basis": dict(ba)}
            print(f"  named {arm:7} code", dict(c), " form", dict(pr), " basis", dict(ba))
            for r in g:
                st["/".join(r["key"])].setdefault(arm, []).append(r["v"]["pick"] in ("a", "b"))
        diff = lambda us: mean([mean(u["strict"]) - mean(u["open"]) for u in us])
        out["form_effect"] = diff(st.values()), *boot(st, diff)
        print("  strict minus none", [pct(x) for x in out["form_effect"]])
        for what in ("form", "code"):
            g = []
            for r in n:
                if r["arm"] == "strict":
                    p = score.predicted(r["key"], score.record_of(r["reply"])) if what == "form" else r["v"]["pick"]
                    if p in ("a", "b"):
                        g.append((r["key"], {"a": "owner", "b": "manager"}[p]))
            f = {"first-listed": sum(k[2] == p for k, p in g), "owner rule": sum(p == "owner" for k, p in g),
                 "witness first": sum(k[3] == p for k, p in g), "witness A": sum((k[3] if k[4] == "A" else named.other(k[3])) == p for k, p in g),
                 "name M3": sum((k[1] == "M3") == (k[2] == p) for k, p in g)}
            out["factors_" + what] = {k: [v, len(g)] for k, v in f.items()}
            print("  strict", what, "follows", {k: f"{v}/{len(g)}" for k, v in f.items()})
            for w in ("owner", "manager"):
                h = [(k, p) for k, p in g if k[3] == w]
                print(f"     {w} witness first: first-listed {sum(k[2] == p for k, p in h)}/{len(h)}, owner rule {sum(p == 'owner' for k, p in h)}/{len(h)}")
        b = [r for r in n if r["arm"].startswith("strict_")]
        ok = 0
        for r in b:
            nm = r["arm"].removeprefix("strict_")
            want = r["key"][2] if r["key"][1] == nm else named.other(r["key"][2])
            ok += {"a": "owner", "b": "manager"}.get(r["v"]["pick"]) == want
        out["bound"] = ok, len(b); print("  bound control", ok, "of", len(b))
    (ROOT / "out" / "results.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
