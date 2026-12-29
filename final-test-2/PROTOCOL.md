# Protocol: phase B — end-to-end routes on fresh photos

Written 2026-12-29, committed before any photo was selected or judged. Frozen
at the commit recorded in `PREREGISTRATION.txt`; a Zenodo version follows the
run, as phase A's records did. Follows the shape of `final-test/PROTOCOL.md`
wherever the two overlap.

## Question

Does the two-stage clef-2 route (one full-photo call, escalating unclear
photos to the frozen zoom+judge pipeline) match the frozen route's accuracy
at lower cost, and does escalating still-unclear photos to Opus 5.6 deliver
Opus-class accuracy at lower cost than escalating from the frozen route?

## Motivation on the record

- Phase A (`tuning/ablation-2026-12-29/`): fullphoto cleared 62/75 dog ticks
  with 0 blacklegged cleared at ~1/3 of baseline tokens; the wording-to-fullphoto
  gap is 4 dog ticks, three just below the cutoff. Model alternatives are
  settled: clef-flash and clef-omni lose badly on this task.
- The published final test measured, post hoc, that escalating frozen-route
  unclear photos to Opus reaches Opus-level clears at 32% lower cost. That
  estimate was never pre-registered; phase B registers both cascade routes.
- hwo (main, #182) records this evidence and re-scopes the image-order note;
  furet 0.7.0 ships the keep/drop/escalate pattern this protocol measures.

## Photos

400 fresh photos: 200 blacklegged (*Ixodes scapularis*), 200 American dog
tick (*Dermacentor variabilis*), chosen by an adaptation of
`final-test/select_photos.py` (seed 4211) from iNaturalist research-grade
records on GBIF, first photo per record, CC0/CC BY/CC BY-SA only, Canada and
US, one photo per photographer, all years allowed (2026 target, fall back
progressively as needed to fill 200 per species). Photographers appearing in
the practice set, hidden set, early pilot, or the published final test are
excluded by name. Nobody screens photos for quality.

## Arms

Each photo is judged once per arm by each route. "Cleared" means "not a
blacklegged tick"; everything else goes to a person. Cutoff is 0.60
everywhere. No mirror passes: routes run as deployed, one pass.

| Route | Decision |
|---|---|
| **frozen** (control) | the published method: 9-tile zoom, then judge (`pale_detail` + `stage`); clear iff `p_clear >= 0.60` |
| **fullphoto** | one call, full photo, same two questions; clear iff `p_clear >= 0.60` |
| **twostage** | fullphoto call; if `p_clear >= 0.60` clear, else run the frozen zoom+judge on it and clear iff that `p_clear >= 0.60` (the escalation answer replaces, never ORs) |
| **frozen->opus** | frozen route; photos it leaves unclear go to Opus 5.6 (`medium`, OpenRouter, same crop-and-descriptions convention as the final test); clear iff Opus answers `dog_tick` |
| **twostage->opus** | twostage route; its still-unclear photos go to Opus identically (Opus always sees the frozen zoom crop, which exists for every escalated photo) |

## Measures and gates

- **H1 (primary):** blacklegged ticks wrongly cleared by **twostage**. Passes
  if the upper end of the exact 95% interval is below 5% (at most 3 of 200),
  the final test's own gate.
- **H2:** dog ticks cleared by **twostage**. Passes if the lower end of the
  exact 95% interval is above 50%.
- **H3 (cost):** tokens and USD per photo for twostage below frozen's.
- **H4 (end-to-end accuracy):** dog ticks cleared by **twostage->opus** within
  2 of **frozen->opus**.
- **H5 (end-to-end cost):** USD per photo for twostage->opus below
  frozen->opus.
- Secondary, not gated: fullphoto alone, McNemar pairwise tables, Canada/US
  splits, unclear-set sizes, per-step tokens.

## Rules

- One pass. Only failed calls are retried, never an answer we dislike. A
  photo with no usable answer goes to a person and is counted.
- No photo is removed or replaced after registration. A photo that no longer
  downloads counts as sent to a person.
- Opus spending stops at $10 total. If hit, cascade arms are reported
  incomplete.
- Every wrongly cleared blacklegged tick and every disagreement is reviewed
  by hand and described; the review is done by an AI agent (Claude Opus), the
  same convention and stated departure as the published final test.
- Any departure from this protocol is listed with the results.
- Estimated spend: under $2 (clef-2 ~$0.5; Opus on ~80 unclear photos ~$0.6;
  margin for retries).

## Deliverables

`photos.csv`, `run.py`, `raw.jsonl`, `steps.csv`, `analysis.md` (registered
output), `RESULTS.md` (reading), validation by an agent independent of the
runner, and a hwo/furet note: the measured escalation-band size and margin
distribution feed furet's `min_margin` reporting and hwo's gate margins.
