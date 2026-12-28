# JARVIS 5.5

- Added a no-cost, no-mutation self-host deployment planner.
- Added `POST /api/v4/deployment/host-plan` with validation for device, OS, and connection inventory.
- Explicitly reports `waiting_for_host` when no separate always-on equipment exists.
- Added practical hardware planning guidance and CGNAT caveat.
- Added cost guard: no paid services, account creation, or billing.
- Added mutation guarantees: no network scan, router/firewall changes, installation, VPN start, or credential generation.
- Preserved existing JARVIS modules and APIs; updated version identity to 5.5.
