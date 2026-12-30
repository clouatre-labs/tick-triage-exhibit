# Protocol: does agreement hold on other photos? (phase D)

Written 2026-12-29 before `autocrop-ref` or the detector was run on any phase B photo.

## Question

On the 135 hidden photos, clearing a photo only when `wording` and `autocrop-ref` both clear it removed both wrongful clears. That rule was found after seeing the results. Does it hold on 339 other photos?

## Photos

The 339 phase B photos in `final-test-2/photos.csv` (200 dog, 139 blacklegged). Neither the detector nor `autocrop-ref` has been run on them. They are not fully unseen: the `wording` and Opus answers on them are published, and the 0.20 floor below was recorded from them. No file in `final-test-2/` changes.

## Route (frozen)

1. `wording` score, read from `final-test-2/raw.jsonl`, and `autocrop-ref` score, new.
2. Clear when `wording` is at least 0.60 and `autocrop-ref` is at least 0.84.
3. Otherwise, when `wording` is at least 0.20, ask Claude Opus 5.6 with the phase B prompt and settings on the `wording` crop. Clear only on `dog_tick`. Saved Opus answers are reused; only photos `wording` cleared and `autocrop-ref` did not need a new call.
4. Everything else goes to a person.

## Pass criteria

All three must hold before a final test is registered.

- **C1, safety:** agreement wrongly clears 0 of 139 blacklegged ticks.
- **C2, usefulness:** the route clears at least 183 of 200 dog ticks. `wording` then Opus cleared 188, or 186 with the 0.20 floor.
- **C3, cost:** the route costs less than $0.0047 per photo, the cost of `wording` then Opus.

## Do the two methods fail together?

Both are clef-2, so shared errors are the main risk ([Kim et al. 2025](https://arxiv.org/html/2506.07962)). Agreement cannot wrongly clear more than `wording` does, so C1 alone is weak evidence: `wording` cleared only one blacklegged tick here. Two further measures use all blacklegged ticks from the practice, hidden and phase B sets (281):

- Spearman correlation between the two scores.
- For each method, take its 5% and 10% highest-scoring blacklegged ticks. Compare how many are in both groups with the number expected if errors were independent.

These describe the risk and are not pass criteria.

## Rules

One pass. Only failed calls are retried. Photos with no answer go to a person. Opus spend stops at $2.
