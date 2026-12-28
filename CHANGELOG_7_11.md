# JARVIS 7.11 — Machine Learning Research Lab

- Added a deterministic, synthetic-only classification dataset derived from DSP features.
- Added stratified train/validation/test partitions.
- Added training-only z-score normalization to avoid data leakage.
- Added k-nearest-neighbors (k=3) and nearest-centroid baselines.
- Added accuracy, macro-F1, per-class precision/recall/F1, confusion matrices and a cautious generalization-gap indicator.
- Added leave-one-out estimates for training metrics.
- Added persistent experiment records and authenticated API endpoints.
- No real EEG acquisition, clinical inference, device integration, or neural stimulation.

All results are educational demonstrations on artificial signals and must not be interpreted as clinical performance.
