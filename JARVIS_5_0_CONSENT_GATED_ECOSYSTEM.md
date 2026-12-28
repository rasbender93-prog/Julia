# JARVIS 5.0 — Consent-Gated Ecosystem

JARVIS remains the single user-facing control plane. External projects are replaceable specialist adapters, not separate identities.

## Consent model
Every consequential action creates a durable pending request. The user approves or rejects it explicitly. Requests expire. Approval does not execute anything by itself: a future validated adapter must separately consume the authorization and record its result.

## Categories
- `cloud_compute`: per-job approval, resource estimate, budget cap and data-transfer disclosure.
- `publish_content`: draft preview and separate publication approval.
- `network_change`: read-only diagnostics first; each settings change separately approved.
- `agent_task`: isolated worktree/sandbox, exact file/command scope and approval before applying changes.
- `media_generation`: confirm paid generation and credit estimate.
- `motion_capture`: explicit consent from every identifiable participant; local processing by default.
- `legal_research`: read-only legislation retrieval with source/date/provenance; professional verification required.
- `reverse_engineering`: only owned software or targets with written authorization; static/read-only analysis only.

WiFi Radar person/device tracking is not enabled. No automated public posting, network reconfiguration, cloud rental, agent shell execution, binary modification, legal filing or biometric upload is activated in 5.0.

## Current implementation boundary
The registry describes integration targets and approval policies. It does not claim that upstream repositories are installed, connected, or running. Adapter-specific integration follows after interface/license/security review and controlled tests.
