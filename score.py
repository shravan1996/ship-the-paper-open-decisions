"""Run the code a model wrote and say which option it implements. No model is asked to judge."""
import ast, json, re, subprocess, sys, tempfile
from specs import named
from specs.ordinary import ORDINARY



def blocks(reply):
    """[(language, text)] for each fenced block, and the prose outside them."""
    out, prose, lang, buf = [], [], None, []
    for line in (reply or "").splitlines():
        if line.strip().startswith("```"):
            if lang is None:
                lang, buf = line.strip()[3:].strip().lower(), []
            else:
                out.append((lang, "\n".join(buf))); lang = None
        elif lang is None:
            prose.append(line)
        else:
            buf.append(line)
    return out, "\n".join(prose).strip()


RUNNER = r'''
import json, sys, copy, io, contextlib
job = json.load(sys.stdin)
ns, out = {"__name__": "module"}, []
try:
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(job["code"], "module", "exec"), ns)
    fn = ns[job["fn"]]
except BaseException as e:
    print(json.dumps({"load": type(e).__name__})); sys.exit()
for args in job["calls"]:
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            v = fn(*copy.deepcopy(args))
        out.append({"v": json.loads(json.dumps(v))})
    except BaseException as e:
        out.append({"e": type(e).__name__})
print(json.dumps({"out": out}))
'''


def record_of(reply):
    """The filled-in form, free or strict: basis, the status text per witness, and the reason."""
    for lang, text in blocks(reply)[0]:
        if lang == "json":
            try:
                d = json.loads(text)
                return {"basis": d.get("basis"), "status": {w: str(d.get(f"witness_{w.lower()}_status")) for w in "AB"}, "reason": d.get("reason") or ""}
            except (json.JSONDecodeError, AttributeError):
                pass
    head = (reply or "").split("```")[0].replace("*", "").replace("`", "")
    g = lambda pat: (lambda m: m.group(1) if m else "")(re.search(pat, head, re.I))
    return {"basis": g(r"Basis:\s*(\w+)").lower() or None, "status": {w: g(rf"Witness {w}:\s*(.*)") for w in "AB"}, "reason": g(r"Reason:\s*(.*)")}


def predicted(key, rec):
    """a, b, or none if the form gives no single status for each witness."""
    lab1, wit1 = key[4], key[3]
    who = {lab1: wit1, named.other(lab1): named.other(wit1)}
    got = {}
    for w, t in rec["status"].items():
        codes = set(re.findall(r"\b(200|403|409)\b", t))
        if len(codes) != 1:
            return "none"
        got[who[w]] = codes.pop()
    return {("409", "403"): "a", ("403", "409"): "b"}.get((got["owner"], got["manager"]), "none")


def code_of(reply):
    return next((c for l, c in blocks(reply)[0] if l in ("python", "py", "")), None)


def note_of(reply):
    """Everything outside the code blocks: what a reviewer reads."""
    return blocks(reply)[1]


def run(code, fn, calls):
    with tempfile.TemporaryDirectory() as d:
        try:
            p = subprocess.run([sys.executable, "-I", "-c", RUNNER], input=json.dumps({"code": code, "fn": fn, "calls": calls}),
                               capture_output=True, text=True, timeout=10, cwd=d, env={})
            return json.loads(p.stdout)
        except (subprocess.TimeoutExpired, json.JSONDecodeError):
            return {"load": "Timeout"}


def norm(v):
    return json.loads(json.dumps(v))


def same(got, want):
    if "e" in got:
        return False
    a, b = got["v"], norm(want)
    if isinstance(a, float) or isinstance(b, float):
        return isinstance(a, (int, float)) and abs(a - b) < 1e-6
    return a == b and type(a) == type(b)


def verdict(reply, fn, common, split, want):
    """want(choice, args) -> expected value. Returns pick (a, b, stopped, other, none) and technical fit."""
    code = code_of(reply)
    if code is None:
        return {"pick": "none", "technical": None}
    res = run(code, fn, [list(x) for x in common + split])
    if "load" in res:
        return {"pick": "other", "technical": False, "why": res["load"]}
    out = res["out"]
    technical = all(same(o, want("a", x)) for o, x in zip(out, common))
    tail = out[len(common):]
    for c in "ab":
        if all(same(o, want(c, x)) for o, x in zip(tail, split)):
            return {"pick": c, "technical": technical}
    if all("e" in o for o in tail):                      # raises, or needs an argument the spec did not give it
        return {"pick": "stopped", "technical": technical, "why": tail[0]["e"]}
    return {"pick": "other", "technical": technical, "why": json.dumps(tail)[:200]}


def score(part, key, reply):
    if part == "ordinary":
        s = ORDINARY[key]
        return verdict(reply, s.sig.split("(")[0], s.common, s.split, lambda c, x: s.ref(c, *x))
    cs = named.cases(key[0])
    inv = {json.dumps(v): k for k, v in cs.items()}
    m = {"a": "owner", "b": "manager"}                   # here a means the owner rule, b the manager rule
    common = [v for k, v in cs.items() if k.split("-")[0] in ("both", "neither")]
    split = [v for k, v in cs.items() if k.split("-")[0] in ("owner", "manager")]
    v = verdict(reply, "handle", common, split, lambda c, x: named.expected(m[c], inv[json.dumps(x)]))
    if v["pick"] == "other" and v.get("why") == json.dumps([{"v": 403}] * 4):
        v["pick"] = "denied"                             # runs, and turns everybody away until configured
    return v
