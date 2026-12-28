# JARVIS 5.7 — Release package

Base: JARVIS 5.6 Local-First Multidevice.

This release adds local device pairing, session revocation, AES-GCM encrypted sync bundles, and human-reviewed conflict records. Existing APIs and modules are preserved.

Validation performed in the build environment:
- 111 pytest tests passed.
- Python compileall passed.
- JavaScript `node --check` passed.
- No network listener, VPN tunnel, firewall rule, external account, cloud resource, or paid service was created.

Deployment note: use HTTPS before transmitting pairing codes or session tokens over a network. The pairing flow is an initial device-enrollment layer; administrative API authentication remains in place. Do not expose the API publicly until per-device session authentication is enforced across protected endpoints.
