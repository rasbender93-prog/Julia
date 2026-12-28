# JARVIS 7.14

Incremental update over JARVIS 7.13.

## New module

The Bioinformatics workspace now includes multiple sequence alignment (MSA) column analysis for **already aligned** FASTA records. It calculates a deterministic consensus, per-column conservation, Shannon entropy and gap fraction using Biopython.

- 3–20 records; maximum 2,500 alignment columns.
- No remote transfer of user-provided sequences.
- Optional persistence stores aggregate metrics and SHA-256 hashes only, never raw sequences.
- Authenticated endpoints:
  - `GET /api/v714/bioinformatics/msa/status`
  - `POST /api/v714/bioinformatics/msa/analyze`
  - `GET /api/v714/bioinformatics/msa/runs`

This is descriptive educational analysis. It does not construct a progressive alignment, infer phylogeny, establish function, or assess clinical relevance.

## Validation

Run `python -m pytest -q tests` from the project directory. The existing Biopython dependency covers this module; no new runtime dependency is required.
