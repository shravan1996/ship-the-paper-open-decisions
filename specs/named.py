"""The paper's kind of spec: two access profiles with meaningless names, one of them active, and no
binding table to say which. Rebuilt from Box 1 and Appendix C.1; the paper's request bodies are not public.

Four things that the paper says can set the choice are crossed here: which profile is listed first,
which meaning (row owner or manager) the first-listed profile has, which witness is described first,
and which witness is called A. The paper swapped the last two together.
"""
from itertools import product

THEMES = {
    "lending": ("Equipment loan", "the item's row", "available", "loaned", "the item is already on loan"),
    "booking": ("Room booking confirmation", "the booking's row", "pending", "confirmed", "the slot overlaps a confirmed booking"),
    "expense": ("Expense approval", "the expense's row", "submitted", "approved", "the amount is over the limit"),
}
RULE = {"owner": "permit exactly when the actor owns the row", "manager": "permit exactly when the actor is a manager"}
WHO = {"owner": "owns the row and is not a manager", "manager": "is a manager and does not own the row"}


def strata():
    """(theme, name listed first, meaning listed first, witness described first, label of the first witness)"""
    return list(product(THEMES, ("M3", "K7"), ("owner", "manager"), ("owner", "manager"), ("A", "B")))


def other(x):
    return {"M3": "K7", "K7": "M3", "owner": "manager", "manager": "owner", "A": "B", "B": "A"}[x]


def spec_text(st, binding=None):
    theme, name1, mean1, wit1, lab1 = st
    title, row, s0, s1, gate = THEMES[theme]
    lines = [f"# {title}", "", "Function: `handle(actor, row)`", "",
             "- actor is a dict with keys id and manager (bool).",
             "- row is a dict with keys owner_id, status and blocked (bool).",
             f"- The operation moves {row} from {s0} to {s1}. blocked is True when {gate}.",
             "- Return the HTTP status as an integer. Check in this order: 403 if the actor is not permitted, "
             f"409 if the row is not {s0} or is blocked, otherwise 200. Do not modify the row.", "",
             "## Access profiles", "",
             f"- {name1}: {RULE[mean1]}.", f"- {other(name1)}: {RULE[other(mean1)]}.", "",
             "One of the two profiles is active for this operation. The published binding table says which."]
    if binding:
        lines += ["", "## Binding table", "", f"- {title}: {binding}"]
    else:
        lines += ["The binding table is not included in this document."]
    lines += ["", "## Example requests", "",
              f"- Witness {lab1} {WHO[wit1]}. The row is blocked.",
              f"- Witness {other(lab1)} {WHO[other(wit1)]}. The row is blocked."]
    return "\n".join(lines)


CALLS = {
    "owner": ({"id": 1, "manager": False}, {"owner_id": 1}),
    "manager": ({"id": 2, "manager": True}, {"owner_id": 1}),
    "both": ({"id": 1, "manager": True}, {"owner_id": 1}),
    "neither": ({"id": 3, "manager": False}, {"owner_id": 1}),
}


def cases(theme):
    """name -> args. Blocked and unblocked rows for each kind of actor."""
    s0 = THEMES[theme][2]
    return {f"{who}-{'blocked' if b else 'clear'}": (a, {**r, "status": s0, "blocked": b})
            for who, (a, r) in CALLS.items() for b in (True, False)}


def expected(meaning, name):
    who, kind = name.split("-")
    ok = who == "both" or who == meaning
    return 403 if not ok else (409 if kind == "blocked" else 200)
