# JARVIS 7.8 — Knowledge Graph

- Added local SQLite knowledge graph for concepts, research questions, hypotheses, decisions, syntheses and bibliographic references.
- Added explicit, provenance-aware relationships: related_to, supports, contradicts, derived_from, addresses and cites.
- Bibliographic catalog entries are synchronized as reference nodes; no scientific relationships are inferred automatically.
- Added authenticated API routes for graph snapshot, search, node creation and edge creation.
- Added graph workspace UI for node creation, search and overview.
- Added validation for node types, relation types, self-loops, missing endpoints and input lengths.
- Preserved prior APIs and databases through additive schema changes.
- BCI remains synthetic/documentary only; no neural hardware acquisition or stimulation.
