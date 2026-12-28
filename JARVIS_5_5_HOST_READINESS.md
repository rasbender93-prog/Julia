# JARVIS 5.5 — Host Readiness (no-cost / no-mutation)

## Objective
Prepare a self-hosted always-on deployment without purchasing hosting, creating accounts, enabling billing, scanning the network, installing software, or changing router/firewall settings.

## Current decision
No separate server device, operating system, or connection type has been identified. The deployment is therefore **waiting for a host**. This is an honest readiness state, not a deployed service.

## Important availability constraint
A free always-on service cannot be created from nothing. If the Windows workstation is switched off and no other device is running, JARVIS cannot remain available. The no-cost path is to reuse compatible hardware already owned and leave it powered on. If no such hardware exists, retain local mode until one becomes available; do not silently substitute a paid cloud service.

## Practical host guidance
- ARM64 or x86_64 processor; 2 CPU cores are a reasonable lightweight API starting point.
- 4 GB RAM recommended for the API/database baseline; local AI models need substantially more.
- At least 32 GB storage as a starting point, with a separate backup destination.
- Maintained Linux distribution with Docker Engine and Compose support.
- Persistent storage, tested backup/restore, updates, and per-device identity.

These are planning guidelines, not a compatibility certification. Confirm the exact device model and workload before deployment.

## Network decision gate
Unknown connectivity remains unknown. No probing is performed. CGNAT may prevent inbound VPN connections; do not open router ports as a workaround. Evaluate a private overlay/relay only after explicit review, including whether its free tier and terms remain suitable.

## API
`POST /api/v4/deployment/host-plan` accepts `device`, `operating_system`, and `connection`. It returns a plan only. It does not scan or change the host/network.

## Deferred until explicit approval
1. Confirm actual host model and specifications.
2. Confirm OS and Docker compatibility.
3. Choose persistent data and independent backup locations.
4. Determine whether the ISP uses CGNAT, using user/ISP-provided information first.
5. Review and approve the deployment plan.
6. Only then consider installing the JARVIS service and configuring OpenVPN/HTTPS.

No credentials, certificates, VPN profiles, billing accounts, DNS records, firewall rules, or router settings are created by this version.
