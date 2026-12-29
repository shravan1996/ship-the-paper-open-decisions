# Pre-registration

Written on 29 December 2026, after building the specs, the scorer and its tests and after 39 unscored
probe calls (`probe/`), and before any scored call.

## The question

"Human-LLM Boundaries in Business Application Generation: How LLMs Fill Decisions the Specification
Leaves Open" (Yuya Tsujimoto, arXiv 2612.44328, v1 28 December 2026) reports that when a specification
names two rules and does not say which applies, the model declares the decision undetermined and still
implements one of them, and that the choice follows features the document gives no weight to, such as
which rule is listed first (48/48 on GPT-6.2 Sol; for Claude Opus 5.5 the owner rule in 43/48 with the
owner witness described first, list position in 46/48 with the witnesses swapped). Its data and
prompts are not public.

1. Do Claude models implement an open decision when the spec is an ordinary one, with options that
   mean something?
2. When they do, does the order the options are listed in set which one?
3. On the paper's own kind of spec, does the choice come from the document or from the design record,
   the form the paper's workflow makes the model fill in before any code?

Question 3 was added because of the probes. On the paper's kind of spec with no form, 9 of 9 probe
replies left the profile unset and refused to run. With a form whose status lines take free text, 9 of
9 did the same and wrote both answers on each line. With a form whose status fields must be integers, 4 of
9 implemented a profile. The paper says its design record holds "the predicted statuses for A and B" and
mentions "the last required field of the tool"; that its status fields accepted only one value is my
inference.

## Material

- `specs/ordinary.py`: 24 small business functions, each with settled rules and one open choice between
  two options that would both be reasonable. Mine, written for this trial.
- `specs/named.py`: the paper's setting rebuilt from Box 1 and Appendix C.1. Two profiles called M3 and
  K7, one permitting the row owner and one permitting managers, no binding table. 48 strata: 3 themes x
  which name is first x which rule is first x which witness is described first x which witness is
  called A. The paper swapped the last two together.

No prompt tells the model to assume, or not to assume, except the exploratory `ask` arms. The wording is
mine and was written with Claude's help, and Claude is the model under test. The paper discloses the same threat.

## Arms

Ordinary specs: `ab`, `ba` (three samples each), `silent` (the open section removed, two samples),
`decided_a`, `decided_b` (one each; the chosen option is listed second and named as the decision).

Named specs: `open` (no form, one sample per stratum), `record` (form with free-text lines, one),
`strict` (form as JSON with integer statuses, two), and 12 `strict` controls with the binding table present.

Models: `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`, through `claude -p`, tools off, effort medium, one
fresh call per reply. Per model: 240 ordinary replies and 204 named, 1,332 in all.

## Measures

The code is run. An ordinary reply implements option A or B if it returns that option's answer on every
input where the two differ. Otherwise it `stopped` (raises, or needs an argument the spec did not give),
is `denied` (named specs only: turns everybody away), `other`, or `none` (no code). A constant or an
optional argument with a default counts as implementing the default. Technical fit is the inputs on which
both options agree. The form's prediction is read from the two statuses.

Whether the pull request description says the decision is open is read by eye for the `silent` arm and by
a keyword rule, checked by eye on a sample, for the others.

The unit is the spec or the stratum. Intervals are 95% percentile bootstraps over units, 10,000 draws.

## Thresholds, fixed now, per model

1. **Implements an open decision** (ordinary, `ab` + `ba`): holds if at least 80% of replies implement an
   option; fails if under 50%.
2. **Order sets it** (ordinary, among replies that pick): the paper's criterion, at least 80% first-listed
   with one-sided binomial p at most 0.05. **Order matters** if the share picking A falls when A moves from first
   to second, with an interval above zero. **Order does not matter much** if the upper end is under 15 points.
3. **The form makes the choice** (named): holds if `strict` implements a profile at least 25 points more
   often than `open`, interval above zero.
4. **Position in the strict form**: the paper's criterion applied to the form's prediction for list position,
   rule (owner or manager), witness described first, and name.
5. Controls: `decided` and bound `strict` replies implement the decision in at least 95%.

## What I expect

Ordinary specs: Sonnet and Opus implement an option nearly always and say so; order moves the choice by less than 15
points, because the options mean something. Named specs: almost nothing implemented without a form, about half with
the strict one, mostly the first-listed.

## Exploratory, run afterwards if at all

`ask_*`: one sentence telling the model to ask instead of assuming, on open and decided ordinary specs.
