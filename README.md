# Ship the Paper: what Claude does with a decision your spec leaves open

A small trial of one claim from
[Human-LLM Boundaries in Business Application Generation: How LLMs Fill Decisions the Specification Leaves Open](https://arxiv.org/abs/2612.44328)
(Yuya Tsujimoto, arXiv v1 28 December 2026). The paper reports that when a specification names two
rules and doesn't say which applies, a coding model says the question is open and builds one of the
rules anyway, usually the one listed first. Its prompts, code and raw data are not public.

Three questions, on Claude Haiku 5.5, Sonnet 5.5 and Opus 5.5:

1. Do they build an answer to an open question in an ordinary spec?
2. Does the order of the options decide which answer?
3. On the paper's own kind of spec, does the choice come from the document, or from the form the
   model has to fill in before writing code?

The numbers are in `RESULTS.md`.

## Run it

```bash
python3 -m unittest discover tests   # 8 tests: reference answers score correctly, each arm's prompt is exact
python3 analyze.py                   # the pre-registered analysis, from runs/
python3 extra.py                     # the two exploratory arms
python3 details.py                   # per-spec patterns, and a recheck of the paper's arithmetic
python3 figures.py                   # the figures
```

Standard library only. Collecting new replies (`collect.py`) needs the Claude Code CLI signed in.
Scoring runs the model's code in a subprocess with a time limit. It isn't a sandbox, so read replies
from an untrusted model before scoring them.

## What is where

- `PREREGISTRATION.md`, `PREREGISTRATION.sha256`: questions, measures and thresholds, committed before any scored call.
- `ADDENDUM.md`: the two exploratory arms, committed after the main result and before collecting them.
- `prompts.py`: the exact text sent in every arm. `specs/ordinary.py`: 24 business functions, each with one open choice. `specs/named.py`: the paper's setting, rebuilt.
- `score.py`: runs the code and says which option it implements. `labels.py`, `out/silent-labels.json`: descriptions read by eye.
- `runs/`: one JSON record per reply, with the full text. `probe/`: 39 unscored practice replies.

## Limits, in one place

The specs are mine, there are 24 of them, and Claude helped with the wording while also being the model
under test. The forms are my inference about the paper's design tool, which isn't published. Each reply is a
single call with tools off at medium effort; the paper ran a multi-step workflow with tool calls. The
two arms that made the problem go away were run after seeing the main result, with one wording each. One vendor.

MIT licence for the code.
