# JARVIS 7.16 — Carbon Genomics Research Map

## Added
- Conceptual catalog connecting carbon-based material classes with genomics and multi-omics research domains.
- Distinction among elemental-carbon allotropes, bio-derived carbon, biological polymers, and inorganic carbonate minerals.
- Research maps, question prompts, evidence-level notes, and local SQLite persistence.
- Authenticated API endpoints under `/api/v716/carbon-genomics`.
- Workspace panel for filtering the catalog, opening a conceptual map, and recording research notes.

## Scientific scope
Genomics can characterize carbon metabolism, extracellular matrices, biofilms, redox/electron-transfer biology, and biomineralization. It does not directly encode graphene sheets, nanotube geometry, or allotrope structure. Genomic associations are not causal proof and are not synthesis instructions.

## Safety and privacy
- Literature/public-data conceptual research only.
- No wet-lab procedures, organism engineering, gene-editing design, construct design, or biological synthesis protocols.
- No user sequence or raw genomic data are collected by this module.
- Research notes are local; only user-authored questions, interpretations, evidence labels, and HTTPS source URLs are stored.

## Validation
- `python -m compileall -q jarvis`: passed.
- `node --check jarvis/static/carbon_genomics_v716.js`: passed.
- `python -m pytest -q tests`: 227 passed.
- Two pre-existing Biopython warnings remain in legacy v7.12 parser tests (malformed GenBank LOCUS fixture and FASTA leading-comment deprecation).

## Research references
- Shen et al. (2023), *Microbe-Mediated Biosynthesis of Multidimensional Carbon-Based Materials for Energy Storage Applications*, DOI: 10.1002/aenm.202204259.
- *Engineered Living Materials: Prospects and Challenges for Using Biological Systems to Direct the Assembly of Smart Materials* (review): https://pmc.ncbi.nlm.nih.gov/articles/PMC6309613/
- Görgen et al., *The diversity of molecular mechanisms of carbonate biomineralization by bacteria*: https://link.springer.com/article/10.1007/s43939-020-00001-9
- *Genome Engineering for Materials Synthesis* (DOE workshop report): https://www.genomicscience.energy.gov/wp-content/uploads/2021/09/GEMS_Report_2019.pdf
