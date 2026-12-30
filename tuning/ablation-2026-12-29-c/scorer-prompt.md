# Scorer prompt: phase C

Recompute cleared, missed and AUC for each arm from `tuning/methods/<slug>/predict.*.json` without using `score.py`. Check that labels match `tuning/photos.csv`, that cutoffs match `protocol.md`, and that `results.md` reports every arm. Compare the finalist with the baseline and with Opus using exact McNemar tests.
