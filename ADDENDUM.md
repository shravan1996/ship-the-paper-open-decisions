# Addendum, 29 December 2026

Written after the main run was scored and before either arm below was collected. Both are exploratory.

- `ask_*` (planned in the pre-registration): one sentence tells the model not to implement an assumption
  and to reply with a question instead. Run on the 24 ordinary specs, open in both orders and decided both
  ways, one sample each: 96 replies per model. What would count against it: questions on decided specs.
- `nullable` (new, suggested by the main result): the strict form with one change, each status field may be null.
  48 strata, one sample each per model. The question is whether the choices the strict form produced go away.

The `silent` replies are also read one by one, and labelled for whether the description tells the
reviewer about the choice the spec left out (`out/silent-labels.json`).

## Second addendum, same day

Written after both arms above were scored and before collecting this one.

- `nullable_M3` / `nullable_K7`: the nullable form with the binding table present, the same 12 controls per model as the
  main run used for the integer form. It asks whether allowing null makes a model leave a box empty when the spec gives
  the answer. What would count against the fix: any null status, or code that doesn't implement the bound rule.
