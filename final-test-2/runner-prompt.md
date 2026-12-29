# Runner prompt: phase B

Execute `PROTOCOL.md` exactly. Preconditions, then photo selection, then one
judging pass per route, then outputs and a commit.

## Preconditions

1. `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN`, and an OpenRouter API key
   for the Opus cascade present in the environment (check presence only,
   never print values); `hwo` available. Abort cleanly if any is missing.
2. `final-test-2/PROTOCOL.md`, this file and `scorer-prompt.md` committed on
   `feat/phase-b` before any photo call; `PREREGISTRATION.txt` references
   that commit.

## Procedure

1. Adapt `final-test/select_photos.py` into `final-test-2/select_photos.py`:
   seed 4211, 200 photos per species, Canada and US, the year fallback rule
   and all four photographer-exclusion sets named in the protocol (practice,
   hidden, early pilot, final test). Write `photos.csv`. No photo appears
   twice; one photo per photographer across the whole file.
2. Download photos once; a photo that fails to download is kept as
   "sent to a person" with an `error` record, never replaced.
3. Implement `final-test-2/run.py`: for every photo, run the five routes in
   `PROTOCOL.md` in one pass. clef routes via the `tuning/lib.py` `ask()`
   pattern (content-hash cache under `final-test-2/cache/`, gitignored);
   fullphoto sends the same guard-encoded full photo as phase A's arm
   (<= 8,000 px / 8 MiB only if exceeded, logged); Opus calls reuse
   `final-test/run.py`'s OpenRouter path (model, `medium` effort, crop plus
   descriptions convention), with the cumulative $10 budget guard.
4. Write `raw.jsonl` (one line per photo: per-route decisions, p_clear
   values, tokens, usd, errors) and `steps.csv` (one row per clef call with
   step name and tokens). Retry only failed calls.
5. Write `analysis.md` per `scorer-prompt.md`'s measure definitions: gate
   outcomes with exact 95% intervals, cost per route per photo, secondary
   tables. Then `RESULTS.md`: the reading, hand-review of every wrongly
   cleared blacklegged tick and disagreement, departures.
6. Commit outputs incrementally with
   `git commit -S --signoff -m "feat(phase-b): <what>"`. Never commit caches
   or photos. Do not touch `tuning/`, `final-test/`, or published artifacts.

## Failure handling

Missing credentials, provider failure beyond retries, or any deviation:
stop, record it under Departures in `RESULTS.md`, commit, and report instead
of improvising.
