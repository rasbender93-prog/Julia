# JARVIS 5.4

- Added free-first self-hosted always-on node deployment profile.
- Added `compose.selfhost.yml` with persistent data volume and loopback-only API binding.
- Added reviewed OpenVPN Community server configuration template without keys/certificates.
- Added explicit CGNAT/public-address, power, network and availability constraints.
- Extended `/api/v4/cloud/runtime` readiness metadata for `self_hosted` mode.
- No host provisioning, VPN installation, certificate generation, firewall/router changes, account creation or paid service activation.
