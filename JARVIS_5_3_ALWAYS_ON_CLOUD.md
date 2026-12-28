# JARVIS 5.3 — Always-on cloud architecture

## Objective
Keep the JARVIS core available when the Windows workstation is powered off.
The cloud host becomes the always-on control plane; Windows, Android and tablets
are clients. Windows-only capabilities remain unavailable while that PC is off.

## Architecture

- **Remote core:** FastAPI, authentication, orchestration and persistent database.
- **Persistent volume:** SQLite and application state; never store the database in
  the container's ephemeral filesystem.
- **Private access:** OpenVPN Community on the remote host, with a distinct client
  identity for each approved device. The JARVIS API must be reachable only over
  the VPN/private interface.
- **Transport:** HTTPS for the application endpoint, even over the VPN.
- **Local worker (optional):** Windows can reconnect as a worker when online.
  Local files, desktop control and hardware-bound tasks execute only there.
- **Clients:** PWA on Android/tablet/Windows; no API keys or server credentials
  embedded in the browser.

## Deployment scaffold

`Dockerfile` and `compose.cloud.yml` package the JARVIS application and persist
`/data`. The published port is bound to `127.0.0.1` intentionally. This is not a
complete public deployment: a host-level VPN and a VPN-restricted HTTPS reverse
proxy must be configured and tested by the administrator before remote access.
Do not expose TCP 8765 directly to the internet.

## OpenVPN boundary

OpenVPN is a separate host service, not a privileged sidecar in the JARVIS
container. Use the official OpenVPN Community project and its supported platform
packages. Issue unique credentials per device, keep private keys off the JARVIS
web UI, protect server configuration, and revoke a device identity if its device
is lost. The JARVIS 5.2 profile inspector remains inspection-only; it does not
install, configure or start OpenVPN.

## Operations and resilience

- Choose a provider/region only after reviewing recurring cost, data location,
  backup policy and account ownership.
- Enable automatic security updates and provider snapshots where appropriate.
- Back up the persistent volume regularly and test a restore before relying on it.
- Keep at least one encrypted offline backup; do not put secrets in source control.
- Monitor health, disk space, failed logins and backup age.
- Use a separate long random JARVIS access token; rotate it if exposed.
- Do not sync raw credentials, private keys, full browser profiles or arbitrary
  local files between devices by default.

## Availability limitations

The cloud core can stay online while the Windows PC is off. However, tasks that
require the Windows desktop, its GPU, attached devices or local files cannot run
until that workstation reconnects. Cloud GPU/media jobs may incur separate costs.
A cloud host and domain are not provisioned by this package.

## Configuration

`.env.example` adds `JARVIS_DEPLOYMENT_MODE`, `JARVIS_PUBLIC_BASE_URL` and
`JARVIS_VPN_REQUIRED`. `GET /api/v4/cloud/runtime` reports configuration/readiness
metadata only; it never claims that a server or VPN is actually deployed.

## Before production

1. Select a provider and confirm the budget with the account owner.
2. Deploy on a supported OS with persistent storage.
3. Configure OpenVPN and unique device identities.
4. Restrict API ingress to the VPN and add HTTPS.
5. Verify access from Android and tablet while Windows is shut down.
6. Test backup restoration, token rotation and device revocation.
