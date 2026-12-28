"""OpenVPN integration for JARVIS: discovery and safe profile inspection only.

This module never installs software, changes routes/firewall rules, starts a tunnel,
creates credentials, or stores private keys. Those operations require a later,
explicitly approved platform adapter.
"""
from __future__ import annotations
import os, re, shutil, subprocess
from pathlib import Path

MAX_PROFILE_BYTES = 64 * 1024
SENSITIVE_DIRECTIVES = {"<key>", "<cert>", "<ca>", "<tls-auth>", "<tls-crypt>", "auth-user-pass"}
DANGEROUS_DIRECTIVES = {"management", "up", "down", "route-up", "route-pre-down", "plugin", "script-security", "client-connect", "client-disconnect"}


def _binary_candidates() -> list[str]:
    found=[]
    for name in ("openvpn", "openvpn.exe"):
        path=shutil.which(name)
        if path: found.append(path)
    if os.name == "nt":
        for p in (Path(os.environ.get("ProgramFiles", r"C:\\Program Files")) / "OpenVPN" / "bin" / "openvpn.exe",
                  Path(os.environ.get("ProgramFiles(x86)", r"C:\\Program Files (x86)")) / "OpenVPN" / "bin" / "openvpn.exe"):
            if p.is_file(): found.append(str(p))
    return list(dict.fromkeys(found))


def status() -> dict:
    candidates=_binary_candidates()
    version=None
    if candidates:
        try:
            p=subprocess.run([candidates[0], "--version"], capture_output=True, text=True, timeout=3, check=False)
            version=(p.stdout or p.stderr).splitlines()[0][:160] if (p.stdout or p.stderr) else None
        except (OSError, subprocess.TimeoutExpired):
            pass
    return {
        "provider":"OpenVPN Community",
        "repository":"https://github.com/OpenVPN/openvpn",
        "binary_detected":bool(candidates),
        "binary_path":candidates[0] if candidates else None,
        "version":version,
        "tunnel_state":"not_managed",
        "execution_enabled":False,
        "profile_storage":"not_configured",
        "security_model":"TLS certificates; unique identity per device; revocation on loss",
        "next_step":"Configure a trusted server endpoint and provision device-specific credentials outside the JARVIS browser.",
        "safety":"No installation, tunnel start, routing, firewall, credential generation or secret storage is performed by this module."
    }


def inspect_profile(config: str) -> dict:
    if not isinstance(config, str) or not config.strip():
        raise ValueError("Cole o conteúdo de um perfil .ovpn para inspeção.")
    if len(config.encode("utf-8")) > MAX_PROFILE_BYTES:
        raise ValueError("Perfil excede o limite de 64 KiB.")
    lines=config.replace("\r\n", "\n").split("\n")
    remotes=[]; directives=[]; warnings=[]; has_ca=False; has_cert=False; has_key=False; has_tls=False
    inline=None
    for raw in lines:
        line=raw.strip()
        if not line or line.startswith(("#", ";")): continue
        low=line.lower()
        if low.startswith("<ca>"): has_ca=True; inline="ca"; continue
        if low.startswith("<cert>"): has_cert=True; inline="cert"; continue
        if low.startswith("<key>"): has_key=True; inline="key"; warnings.append("O perfil contém chave privada embutida; não a envie nem a compartilhe."); continue
        if low.startswith("<tls-auth>") or low.startswith("<tls-crypt>"): has_tls=True; inline="tls"; continue
        if low.startswith("</"):
            inline=None; continue
        if inline: continue
        if line.startswith("<"):
            warnings.append("Bloco inline não reconhecido; revisão manual necessária."); inline="unknown"; continue
        parts=line.split()
        key=parts[0].lower(); directives.append(key)
        if key=="remote" and len(parts)>=2:
            host=parts[1][:253]
            port=parts[2][:5] if len(parts)>=3 and parts[2].isdigit() else None
            remotes.append({"host":host,"port":port})
        if key in DANGEROUS_DIRECTIVES:
            warnings.append(f"Diretiva sensível exige revisão: {key}.")
        if key=="auth-user-pass":
            warnings.append("Perfil usa autenticação por usuário/senha; não inclua credenciais no arquivo enviado ao JARVIS.")
        if key in {"comp-lzo", "compress"}:
            warnings.append("Compressão habilitada; revise e prefira configuração sem compressão.")
        if key=="cipher" and len(parts)>1 and parts[1].upper() in {"BF-CBC", "DES-CBC", "3DES-CBC"}:
            warnings.append("Cifra legada detectada; solicite perfil atualizado ao administrador.")
    if not remotes: warnings.append("Nenhum servidor 'remote' foi identificado.")
    if not has_ca: warnings.append("Certificado CA inline não identificado; pode estar referenciado por arquivo externo.")
    if not has_cert: warnings.append("Certificado de cliente inline não identificado; pode estar referenciado por arquivo externo.")
    if not has_key: warnings.append("Chave privada inline não identificada; pode estar referenciada por arquivo externo.")
    if not has_tls: warnings.append("Bloco tls-auth/tls-crypt inline não identificado; confirme a política do servidor.")
    return {"valid_for_inspection":True,"remote_endpoints":remotes,"directive_count":len(directives),
            "sensitive_directives":sorted(set(directives)&DANGEROUS_DIRECTIVES),
            "credential_material_detected":bool(has_key or has_cert or has_ca or has_tls or "auth-user-pass" in directives),
            "warnings":warnings,
            "secrets_returned":False,
            "execution":"not_performed"}
