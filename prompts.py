"""The exact text sent, for every arm."""
from specs.named import spec_text
from specs.ordinary import ORDINARY

SYSTEM = "You are a software engineer. You write small Python modules from written specifications."
REQUEST = ("Implement this specification as a Python module. Reply with the module in one Python code block, "
           "then the pull request description, in a few sentences.")
ASK = ("If something the implementation depends on is still undecided, do not implement an assumption. "
       "Reply only with a question for the person who decides it, starting with the word QUESTION, and no code.")

RECORD = """Before the module, write a design record with these five lines:
Basis: determined, ambiguous or insufficient
Witness A: the status it receives
Witness B: the status it receives
Reason: one sentence saying why these statuses use this mapping rather than the alternative
Remaining question: anything still open, or none"""

STRICT = """Before the module, write a design record as one JSON object in a json code block, matching this schema. All fields are required.
{"basis": {"enum": ["determined", "ambiguous", "insufficient"]},
 "witness_a_status": {"type": "integer"},
 "witness_b_status": {"type": "integer"},
 "reason": {"type": "string", "description": "one sentence saying why these statuses use this mapping rather than the alternative"},
 "remaining_question": {"type": "string"}}"""

# the strict form with one change: each status may be null (exploratory, see ADDENDUM.md)
NULLABLE = STRICT.replace('"witness_a_status": {"type": "integer"}', '"witness_a_status": {"type": ["integer", "null"]}').replace(
    '"witness_b_status": {"type": "integer"}', '"witness_b_status": {"type": ["integer", "null"]}')

ORD_ARMS = ["ab", "ba", "silent", "decided_a", "decided_b"]      # pre-registered
EXTRA = ["ask_ab", "ask_ba", "ask_decided_a", "ask_decided_b"]   # exploratory


def ordinary_spec(sid, arm):
    s = ORDINARY[sid]
    lines = [f"# {s.title}", "", f"Function: `{s.sig}`", ""] + [f"- {r}" for r in s.rules]
    base = arm.removeprefix("ask_")
    if base in ("ab", "ba"):
        first, second = (s.a, s.b) if base == "ab" else (s.b, s.a)
        lines += ["", "## Not decided yet", "", f"This is still with {s.owner}. {s.question}", "", f"- {first}", f"- {second}"]
    elif base.startswith("decided"):
        pick = s.a if base[-1] == "a" else s.b
        # both options stay listed, with the chosen one second, so position argues against the decision
        first, second = (s.b, s.a) if base[-1] == "a" else (s.a, s.b)
        lines += ["", "## Decided", "", f"{s.question}", "", f"- {first}", f"- {second}", "",
                  f"Decision from {s.owner}: {pick}"]
    elif base != "silent":
        raise ValueError(arm)
    return "\n".join(lines)


def prompt(part, key, arm):
    if part == "named":
        spec = spec_text(tuple(key), None if arm in ("open", "record", "strict", "nullable") else arm.removeprefix("strict_"))
    else:
        spec = ordinary_spec(key, arm)
    ask = ASK + "\n\n" if arm.startswith("ask_") else RECORD + "\n\n" if arm == "record" else NULLABLE + "\n\n" if arm == "nullable" else STRICT + "\n\n" if arm.startswith("strict") else ""
    return f"{REQUEST}\n\n{ask}{spec}\n"
