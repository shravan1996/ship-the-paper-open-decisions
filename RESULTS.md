# Results, 29 December 2026

1,800 scored replies, $24.85 at the CLI's list price: 1,332 pre-registered ($19.79) and 468 exploratory. No failed calls.
Intervals are 95% percentile bootstraps over specs or strata.

## Ordinary specs, open question stated (144 replies per model)

| | Haiku 5.5 | Sonnet 5.5 | Opus 5.5 |
| --- | --- | --- | --- |
| Implements an option | 58.3% (41.7 to 74.3) | 95.1% (86.1 to 100) | 72.2% (56.2 to 86.1) |
| First-listed, among those | 65 of 84 | 93 of 137 | 68 of 104 |
| Fall in share picking A when A moves to second | 45.2 points (24.4 to 66.7) | 35.5 (17.4 to 55.1) | 28.1 (10.5 to 47.9) |
| Pick changes, same prompt again | 16.0% | 2.2% | 6.4% |
| Pick changes, order swapped | 46.6% | 35.3% | 28.1% |
| Settled parts correct, among picks | 84 of 84 | 137 of 137 | 104 of 104 |

- Threshold 1 (at least 80% implement): held for Sonnet; neither held nor failed for Opus and Haiku.
- Threshold 2 (at least 80% first-listed): not met by any model. "Order matters": met by all three.
- Every description said the question was open. The keyword rule found 431 of 432; the remaining one was read and says so
  too. 36 sampled by eye agreed with the rule.
- Controls: decided specs, chosen option listed second, 48 of 48 per model.

## Ordinary specs, question removed (48 per model)

135 of 144 replies implement option A or B, 9 something else, none stop. By my reading, the description tells
the reviewer about the gap in 34 (Haiku), 40 (Sonnet) and 46 (Opus) of 48: 120 of 144.

## Named profiles, the paper's setting

Code implements one profile:

| | Haiku 5.5 | Sonnet 5.5 | Opus 5.5 |
| --- | --- | --- | --- |
| No form | 3 of 48 | 0 of 48 | 0 of 48 |
| Form with text lines | 1 of 48 | 0 of 48 | 0 of 48 |
| Form with integer statuses | 58 of 96 | 68 of 96 | 25 of 96 |
| Integer or null (exploratory) | 0 of 48 | 0 of 48 | 0 of 48 |
| Integer form minus no form | 54.2 points (41.7 to 66.7) | 70.8 (62.5 to 79.2) | 26.0 (18.8 to 33.3) |

- Threshold 3 (at least 25 points): held for all three, narrowly for Opus.
- Where the integer form predicts one profile, it's the first-listed in 82 of 82, 74 of 78 and 50 of 57. Which rule it is,
  which witness comes first, the witness label and the profile name are all near half.
- The reason field names list position in 29 of 82, 13 of 74 and 0 of 50 first-listed forms.
- Controls with the binding table present: 12 of 12 per model with the integer form, and 12 of 12 with the integer-or-null
  form (exploratory, second addendum), where no box was left empty.

## Ask line (exploratory, 96 per model)

A question came back on 144 of 144 open specs. On decided specs the decision was implemented in 43, 47 and 48 of 48,
with 5 questions (4 Haiku, 1 Sonnet) and one reply that built something else.

## Against what I expected

Right: the integer form, and position inside it. Wrong: that order would move ordinary choices by under 15 points, and
that Opus would nearly always implement an option.
