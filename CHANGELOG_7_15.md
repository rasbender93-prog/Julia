# JARVIS 7.15

- Added local descriptive protein sequence analysis with Biopython ProteinAnalysis.
- Added validation for a single FASTA record or raw sequence and canonical amino-acid alphabet.
- Added theoretical molecular weight, isoelectric point, aromaticity, instability index, GRAVY, amino-acid composition and empirical secondary-structure propensities.
- Added authenticated status, analyze and history endpoints.
- Added local workspace interface.
- Persist only metrics and SHA-256; never persist or transmit raw sequence.
- Added tests for normal input, invalid/ambiguous residues, multiple records, length bounds and sequence privacy.
