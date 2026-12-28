# JARVIS 7.11 — Machine Learning Research Lab

## API
- `POST /api/v711/ml-lab/experiments` — run an experiment (`name`, `samples_per_class` 12–100, `seed`).
- `GET /api/v711/ml-lab/experiments` — list saved experiments.
- `GET /api/v711/ml-lab/experiments/{id}` — retrieve one experiment.

## Method
Three artificial signal classes (`sine`, `square`, `synthetic_eeg`) are converted to five DSP features. A deterministic stratified split creates train, validation and test partitions. Z-score parameters are fitted on training data only. Two baseline classifiers are compared: kNN (k=3) and nearest centroid. Training metrics use leave-one-out estimates. Reports include accuracy, macro-F1, per-class metrics, confusion matrices and a descriptive generalization gap.

This is a learning sandbox, not a clinical or neurophysiological system. No hardware acquisition or human data are supported.
