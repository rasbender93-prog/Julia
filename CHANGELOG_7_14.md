# JARVIS 7.14 — Multiple Sequence Alignment & Conservation

- Added local analysis of already-aligned FASTA records using Biopython `MultipleSeqAlignment`.
- Added per-column consensus, conservation fraction, Shannon entropy and gap fraction.
- Added authenticated API routes under `/api/v714/bioinformatics/msa/`.
- Added workspace panel and analysis history.
- Persists only aggregate metrics and SHA-256 hashes when explicitly requested; raw sequences are not stored or transmitted.
- Requires 3–20 pre-aligned records and limits alignments to 2,500 columns.
- Explicitly does not infer phylogeny, biological function, pathogenicity or clinical relevance.
