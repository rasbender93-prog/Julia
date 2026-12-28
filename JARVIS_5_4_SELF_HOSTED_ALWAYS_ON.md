# JARVIS 5.4 — Self-hosted always-on node (free-first)

## Key constraint
Self-hosting does not make a powered-off computer available. To use JARVIS while the Windows workstation is off, a **different device must remain powered on** and connected to the internet. Suitable examples include an existing mini-PC, NAS with Docker support, or a supported single-board computer. No hardware or hosting is included.

## Free-first architecture
- Separate always-on Linux node: JARVIS API, orchestration and persistent database.
- OpenVPN Community on the same host or a dedicated network appliance.
- Android/tablet/Windows clients connect through the private VPN and HTTPS.
- Windows workstation is an optional worker; desktop, local files and GPU tasks are unavailable while it is off.
- SQLite volume persists at `/data`; backups must be copied to separate encrypted storage.

## Network feasibility
A free self-hosted setup can still incur electricity and internet costs. Remote inbound access may require a public IPv4/IPv6 address and router configuration. If the ISP uses CGNAT, direct inbound OpenVPN may not work; do not bypass ISP/router controls. An independently hosted relay may add cost and is not provisioned here. A private VPN does not eliminate the need for an always-on host.

## Deployment scaffold
1. Use a separate always-on Linux device, not the Windows workstation that will be shut down.
2. Install Docker Engine and Compose using the official instructions for that Linux distribution.
3. Copy `.env.example` to `.env`; set `JARVIS_DEPLOYMENT_MODE=self_hosted`, `JARVIS_SELF_HOST_ROLE=always_on_node`, a strong unique `JARVIS_API_TOKEN`, and an HTTPS base URL only after the endpoint is configured.
4. Start the JARVIS service with `docker compose -f compose.selfhost.yml up -d --build`.
5. Configure OpenVPN separately using the official OpenVPN Community documentation and the reviewed template at `openvpn/server.conf.example`. Certificate/key generation and firewall/router changes are deliberately manual and require the network owner's approval.
6. Configure a VPN-restricted HTTPS reverse proxy. Keep port 8765 bound to loopback; never publish it directly to the internet.
7. Test from a mobile device with Windows shut down; then test backup restoration and certificate revocation.

## Security and operational boundaries
- Do not put private keys, certificates, passwords or `.ovpn` credentials in the browser, repository or chat.
- Use a distinct client identity per device; revoke lost devices.
- Do not enable management interfaces on public network interfaces.
- Keep the host patched; restrict SSH to trusted administration; enable disk and backup protection.
- No DNS, router, firewall, VPN, account, subscription or billing changes are performed by this package.
- This is a deployment scaffold, not a verified live deployment.

## OpenVPN reference
Repository: https://github.com/OpenVPN/openvpn
Use the current official documentation for installation, PKI and platform-specific service management.
