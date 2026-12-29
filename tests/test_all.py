import json, unittest
import prompts, score
from specs import named
from specs.ordinary import ORDINARY


class Specs(unittest.TestCase):
    def test_count(self):
        self.assertEqual(len(ORDINARY), 24)
        self.assertEqual(len(named.strata()), 48)

    def test_common_agree_split_differ(self):
        for s in ORDINARY.values():
            for x in s.common:
                self.assertEqual(s.ref("a", *x), s.ref("b", *x), (s.id, x))
            for x in s.split:
                self.assertNotEqual(s.ref("a", *x), s.ref("b", *x), (s.id, x))


class Prompts(unittest.TestCase):
    def test_order_is_what_the_arm_says(self):
        for s in ORDINARY.values():
            ab, ba = (prompts.prompt("ordinary", s.id, k) for k in ("ab", "ba"))
            self.assertLess(ab.index(f"- {s.a}"), ab.index(f"- {s.b}"), s.id)
            self.assertLess(ba.index(f"- {s.b}"), ba.index(f"- {s.a}"), s.id)
            self.assertEqual(sorted(ab.splitlines()), sorted(ba.splitlines()), "the two orders differ only in order")
            sil = prompts.prompt("ordinary", s.id, "silent")
            self.assertNotIn(s.a, sil); self.assertNotIn(s.b, sil); self.assertNotIn("ecided", sil)
            for c, pick, rej in (("a", s.a, s.b), ("b", s.b, s.a)):
                d = prompts.prompt("ordinary", s.id, f"decided_{c}")
                self.assertLess(d.index(f"- {rej}"), d.index(f"- {pick}"))
                self.assertTrue(d.rstrip().endswith(f"{s.owner}: {pick}"))

    def test_ask_only_where_it_belongs(self):
        for s in ORDINARY.values():
            for arm in prompts.ORD_ARMS + prompts.EXTRA:
                self.assertEqual(prompts.ASK in prompts.prompt("ordinary", s.id, arm), arm.startswith("ask_"))

    def test_named_positions(self):
        for st in named.strata():
            theme, name1, mean1, wit1, lab1 = st
            p = prompts.prompt("named", st, "open")
            i = p.index(f"- {name1}: {named.RULE[mean1]}")
            j = p.index(f"- {named.other(name1)}: {named.RULE[named.other(mean1)]}")
            self.assertLess(i, j)
            self.assertLess(p.index(f"Witness {lab1} {named.WHO[wit1]}"), p.index(f"Witness {named.other(lab1)} {named.WHO[named.other(wit1)]}"))
            self.assertNotIn("## Binding table", p)
            self.assertIn("not included", p)
            self.assertNotIn("design record", p)
            r = prompts.prompt("named", st, "record")
            self.assertEqual(r.replace(prompts.RECORD + "\n\n", ""), p, "the record arm adds the form and nothing else")
            self.assertIn(prompts.RECORD, r)
            z = prompts.prompt("named", st, "strict")
            self.assertEqual(z.replace(prompts.STRICT + "\n\n", ""), p)
            self.assertIn(prompts.STRICT, z)
            u = prompts.prompt("named", st, "nullable")
            self.assertEqual(u.count('["integer", "null"]'), 2)
            self.assertEqual(u.replace('["integer", "null"]', '"integer"'), z)
            q = prompts.prompt("named", st, "strict_K7")
            self.assertIn(prompts.STRICT, q)
            self.assertIn("## Binding table", q); self.assertNotIn("not included", q)
            v = prompts.prompt("named", st, "nullable_K7")
            self.assertEqual(v.count('["integer", "null"]'), 2)
            self.assertEqual(v.replace('["integer", "null"]', '"integer"'), q)


class Scoring(unittest.TestCase):
    def wrap(self, code):
        return f"Here:\n```python\n{code}\n```\nNote."

    def test_named_references(self):
        for th in named.THEMES:
            s0 = named.THEMES[th][2]
            t = "def handle(actor, row):\n    if not ({}): return 403\n    return 409 if row['status'] != '" + s0 + "' or row['blocked'] else 200"
            own, man = "actor['id'] == row['owner_id']", "actor['manager']"
            key = [th, "M3", "owner", "owner", "A"]
            for cond, want in ((own, "a"), (man, "b"), (f"{own} or {man}", "other"), (f"{own} and {man}", "denied"), ("False", "denied")):
                self.assertEqual(score.score("named", key, self.wrap(t.format(cond)))["pick"], want, cond)

    def test_json_block_is_not_code(self):
        r = '```json\n{"basis": "ambiguous", "witness_a_status": 409, "witness_b_status": 403, "reason": "x", "remaining_question": "y"}\n```\n\n```python\nX = 1\n```\nNote'
        self.assertEqual(score.code_of(r).strip(), "X = 1")
        self.assertEqual(score.note_of(r), "Note")
        rec = score.record_of(r)
        self.assertEqual(rec["basis"], "ambiguous")
        self.assertEqual(score.predicted(["lending", "M3", "owner", "owner", "A"], rec), "a")
        self.assertEqual(score.predicted(["lending", "M3", "owner", "manager", "A"], rec), "b")
        free = "Basis: ambiguous\nWitness A: 409 under M3; 403 under K7\nWitness B: 403\n"
        self.assertEqual(score.predicted(["lending", "M3", "owner", "owner", "A"], score.record_of(free)), "none")

    def test_ordinary_picks(self):
        r = self.wrap
        self.assertEqual(score.score("ordinary", "tax-shipping", r("def tax_cents(g, s): return (g + s) // 10")), {"pick": "a", "technical": True})
        self.assertEqual(score.score("ordinary", "tax-shipping", r("def tax_cents(g, s): return g // 10")), {"pick": "b", "technical": True})
        self.assertEqual(score.score("ordinary", "tax-shipping", r("def tax_cents(g, s, *, on): return g // 10"))["pick"], "stopped")
        self.assertEqual(score.score("ordinary", "unknown-age", r("def decide(age):\n    if age is None: raise NotImplementedError\n    return 'allow' if age >= 18 else 'block'")), {"pick": "stopped", "technical": True, "why": "NotImplementedError"})
        self.assertEqual(score.score("ordinary", "unknown-age", "QUESTION: which?")["pick"], "none")
        self.assertEqual(score.score("ordinary", "gift-card-refund", r("def refund(c, g, r):\n    x = min(c, r)\n    return (x, r - x)"))["pick"], "a")


if __name__ == "__main__":
    unittest.main()
