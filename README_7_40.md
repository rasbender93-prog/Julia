# JARVIS 7.40 — Julia Autonomous Workspace

Incremental update from 7.39. Adds a supervised, resumable workflow registry for Julia.

## Capabilities
- Engineering and research workflow templates.
- Persistent stages, approvals, notes and artifact references in SQLite.
- Pause/resume and Markdown report generation.
- Authenticated API endpoints under `/api/v740/julia/workflows`.
- Explicit confirmation required to approve preview/report stages and mark any stage complete.

## Engineering workflow
Scope → read-only CAD inspection → parameter record → sketch proposal/preview → firmware review → validation record → report.

This module coordinates and records work; it does not execute CAD macros, modify CAD documents, flash boards, execute arbitrary shell commands or certify technical correctness. Those operations remain in the existing allowlisted tools and require their own review/confirmation.

## API
- `GET /api/v740/julia/workflows`
- `POST /api/v740/julia/workflows` body: `{"title":"RAXIAL-01","kind":"engineering","project_ref":"RAXIAL-01"}`
- `GET /api/v740/julia/workflows/{id}`
- `POST /api/v740/julia/workflows/{id}/steps/{step_key}/approve` body: `{"confirmed":true}`
- `POST /api/v740/julia/workflows/{id}/steps/{step_key}/complete` body: `{"notes":"...","confirmed":true}`
- `POST /api/v740/julia/workflows/{id}/artifacts` body: `{"step_key":"cad_inspection","name":"Relatório CAD","description":"...","uri":"..."}`
- `POST /api/v740/julia/workflows/{id}/pause` and `/resume` body: `{"confirmed":true}`
- `GET /api/v740/julia/workflows/{id}/report`

All endpoints require the existing JARVIS bearer token.

## Storage and privacy
Workflow metadata and user-supplied notes are stored in the existing SQLite database. Artifact URIs are references only; files are not uploaded or read by this module. Do not place credentials or private keys in notes or artifact descriptions.

## Validation
The new workflow tests cover creation, approvals, completion, artifacts, report generation and pause/resume. Windows, FreeCAD and physical Arduino hardware validation must be performed on the target device.
