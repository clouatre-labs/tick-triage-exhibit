# Runner prompt: clef ablation, phase A

Execute `protocol.md` exactly. You are the runner for this phase; the scorer
works from your outputs (`scorer-prompt.md`).

## Preconditions (check, then run)

1. Environment: `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN` set; abort
   cleanly with a message if either is missing. `hwo` 0.7.0 on PATH.
2. Repo state: this protocol, `runner-prompt.md` and `scorer-prompt.md` are
   committed on the phase branch before the first model call.
3. Photos: download practice photos with `tuning/fetch.py` if not present
   locally; do not modify `tuning/photos.csv`.

## Procedure

1. Implement each arm as `tuning/methods/<slug>/predict.py`, mirroring the
   interface of `tuning/methods/wording/predict.py` (module consumed by
   `tuning/score.py`, CUTOFF constant, same output record shape). Shared
   helpers go in the arm file itself or extend `tuning/lib.py` additively;
   never change existing method behaviour.
2. Arms `nativeres`, `wording-male` and `tilemargin` reuse the arm-0 zoom
   request byte-for-byte so the content-hash cache in `tuning/lib.py` is hit.
3. `zoom4-flash` sets the model via the existing `ask(..., model=...)` path.
4. `zoom4-omni` calls the Workers AI REST endpoint for
   `@cf/cloudflare/clef-omni` with `{state, questions, images[]}` and reads
   the wrapped `result`; label the call site with a comment referencing the
   protocol. Same retry discipline as `tuning/lib.py` (3 attempts).
5. Run `PYTHONPATH=tuning uv run --with pillow --with numpy python
   tuning/score.py tuning/methods/<slug>/predict.py practice` for every arm,
   one pass each, sequentially. Only failed calls are retried (existing
   `tuning/lib.py` retry logic). Record error counts per arm.
6. Write each arm's `report.json` (variants, error counts, tokens, and for
   `tilemargin` the full margin list) and `tuning/ablation-2026-12-29/
   results.md` with the score table, finalist per the protocol decision rule,
   and cost per arm from recorded `usage.input_tokens`.
7. Commit outputs on the phase branch. Do not touch the hidden set, the
   frozen method, `final-test/`, or any published artifact.

## Failure handling

- Missing credentials, repeated provider failure, or any protocol deviation:
  stop, write what happened to `results.md` under "Departures", commit, and
  report back instead of improvising.
