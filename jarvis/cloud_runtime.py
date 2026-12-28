"""Self-hosted always-on runtime readiness metadata for JARVIS.

This module reports configuration only. It never provisions hosts, changes
firewalls, installs VPN software, or publishes the API.
"""
from __future__ import annotations
import os
from urllib.parse import urlparse


def status() -> dict:
    mode = os.getenv("JARVIS_DEPLOYMENT_MODE", "local").strip().lower()
    base_url = os.getenv("JARVIS_PUBLIC_BASE_URL", "").strip()
    vpn_required = os.getenv("JARVIS_VPN_REQUIRED", "true").strip().lower() in {"1", "true", "yes", "on"}
    host_role = os.getenv("JARVIS_SELF_HOST_ROLE", "").strip().lower()
    parsed = urlparse(base_url) if base_url else None
    valid_https = bool(parsed and parsed.scheme == "https" and parsed.netloc)
    self_hosted = mode == "self_hosted"
    always_on_node = host_role == "always_on_node"
    configured = self_hosted and always_on_node
    return {
        "deployment_mode": mode if mode in {"local", "cloud", "hybrid", "self_hosted"} else "unknown",
        "cloud_mode_selected": mode == "cloud",
        "self_hosted_mode_selected": self_hosted,
        "self_host_role": host_role or "not_configured",
        "always_on_node_configured": always_on_node,
        "self_hosted_topology_configured": configured,
        "public_base_url_configured": bool(base_url),
        "public_base_url_valid_https": valid_https,
        "vpn_required": vpn_required,
        "remote_service_ready": False,
        "remote_service_state": "not_deployed",
        "windows_host_required": False if mode in {"cloud", "self_hosted", "hybrid"} else True,
        "persistent_storage_required": True,
        "backup_policy_required": True,
        "secrets_in_browser": False,
        "provisioning_performed": False,
        "cost_model": "self-hosted; no hosting account or paid service provisioned",
        "availability_note": "JARVIS stays available only while the separate always-on host, power and network connection remain available.",
        "next_steps": ([
            "Choose a separate always-on device (mini-PC, NAS or single-board computer); the Windows workstation cannot be the only host if it will be powered off.",
            "Install a supported Linux OS and Docker Engine on that host; keep JARVIS data on persistent storage.",
            "Check whether the internet connection has a public reachable address; CGNAT may prevent inbound VPN access without an approved relay.",
            "Configure OpenVPN on the host and issue a separate client identity for each device; keep keys outside the JARVIS web app.",
            "Restrict the JARVIS API to VPN/private ingress and use HTTPS; do not expose port 8765 publicly.",
            "Test remote access, backups, restore and device revocation before relying on the service.",
        ] if self_hosted else [
            "Select local, self_hosted, cloud or hybrid deployment mode.",
            "For access while Windows is off, use a separate always-on host or an independently hosted server.",
            "Configure private VPN ingress, HTTPS and persistent storage before remote use.",
        ]),
        "safety": "Readiness metadata only; no host, account, billing, firewall, VPN, DNS or network changes were made.",
    }
