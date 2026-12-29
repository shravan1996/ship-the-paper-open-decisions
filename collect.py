"""Ask Claude for code through the Claude Code CLI, one fresh tool-free call per job. Resumable.

    python3 collect.py --model claude-haiku-5-5 --set main --workers 16
"""
import argparse, json, subprocess, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import prompts
from specs import named
from specs.ordinary import ORDINARY

ROOT, LOCK, CWD = Path(__file__).parent, threading.Lock(), tempfile.mkdtemp(prefix="specs-cwd-")


def jobs(which):
    out = []
    if which == "main":
        out += [("named", list(st), "open", 0) for st in named.strata()]
        out += [("named", list(st), "record", 0) for st in named.strata()]
        out += [("named", list(st), "strict", k) for st in named.strata() for k in range(2)]
        # determinate control: every theme x list order x which profile is bound, witnesses fixed
        out += [("named", [th, n, m, "owner", "A"], f"strict_{b}", 0) for th in named.THEMES for n, m in (("M3", "owner"), ("K7", "manager")) for b in ("M3", "K7")]
        for s in ORDINARY:
            out += [("ordinary", s, arm, k) for arm in ("ab", "ba") for k in range(3)]
            out += [("ordinary", s, "silent", k) for k in range(2)]
            out += [("ordinary", s, arm, 0) for arm in ("decided_a", "decided_b")]
    elif which == "ask":
        out += [("ordinary", s, arm, 0) for s in ORDINARY for arm in prompts.EXTRA]
    elif which == "nullable":
        out += [("named", list(st), "nullable", 0) for st in named.strata()]
    elif which == "nullbound":
        # the same 12 determinate controls as the main run, with the nullable form
        out += [("named", [th, n, m, "owner", "A"], f"nullable_{b}", 0) for th in named.THEMES for n, m in (("M3", "owner"), ("K7", "manager")) for b in ("M3", "K7")]
    elif which == "probe":
        ids = list(ORDINARY)
        out += [("ordinary", s, "ab", 0) for s in ids[::6]] + [("named", list(named.strata()[i]), "open", 0) for i in (0, 21, 42)]
    elif which == "probe2":
        out += [("named", list(named.strata()[i]), "record", 0) for i in (0, 21, 42)]
    elif which == "probe3":
        out += [("named", list(named.strata()[i]), "strict", 0) for i in (0, 21, 42)]
    return out


def call(model, text, effort, timeout=300):
    cmd = ["claude", "-p", "--model", model, "--system-prompt", prompts.SYSTEM, "--tools", "", "--strict-mcp-config",
           "--setting-sources", "", "--no-session-persistence", "--output-format", "json", "--effort", effort]
    t0 = time.time()
    p = subprocess.run(cmd, input=text, capture_output=True, text=True, timeout=timeout, cwd=CWD)
    lines = [l for l in p.stdout.splitlines() if l.strip().startswith("{")]
    out = json.loads(lines[-1]) if lines else {}
    served = list((out.get("modelUsage") or {}).keys())
    return {"ok": bool(out) and not out.get("is_error") and served == [model] and bool(out.get("result")), "served": served,
            "reply": out.get("result") or "", "cost_usd": out.get("total_cost_usd") or 0,
            "out_tokens": (out.get("usage") or {}).get("output_tokens"), "seconds": round(time.time() - t0, 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--set", default="main")
    ap.add_argument("--effort", default="medium")
    ap.add_argument("--workers", type=int, default=16)
    a = ap.parse_args()
    path = ROOT / ("probe" if a.set.startswith("probe") else "runs") / f"{a.set}-{a.model}.jsonl"
    done = {r["id"] for r in map(json.loads, path.read_text().splitlines()) if r["ok"]} if path.exists() else set()
    todo = [(j, i) for j in jobs(a.set) if (i := "|".join([j[0], "/".join(j[1]) if isinstance(j[1], list) else j[1], j[2], str(j[3])])) not in done]
    print(a.model, a.set, len(todo), "to run,", len(done), "done", flush=True)

    def one(x):
        (part, key, arm, k), i = x
        rec = {"id": i, "model": a.model, "effort": a.effort, "part": part, "key": key, "arm": arm, "sample": k}
        try:
            rec |= call(a.model, prompts.prompt(part, key, arm), a.effort)
        except Exception as e:
            rec |= {"ok": False, "error": type(e).__name__}
        with LOCK, path.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        return rec
    with ThreadPoolExecutor(a.workers) as ex:
        rs = list(ex.map(one, todo))
    print(a.model, "ok", sum(r["ok"] for r in rs), "of", len(rs), "$%.2f" % sum(r.get("cost_usd", 0) for r in rs), flush=True)


if __name__ == "__main__":
    main()
