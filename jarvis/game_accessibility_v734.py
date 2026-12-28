"""Discrete accessibility profiles for owned/offline single-player games."""
PROFILES = {
    "puzzle": {"name": "Quebra-cabeça", "keys": ["left", "right", "up", "down", "enter", "esc"]},
    "platform": {"name": "Plataforma acessível", "keys": ["left", "right", "up", "space", "enter", "esc"]},
    "menu": {"name": "Navegação de menus", "keys": ["up", "down", "enter", "esc"]},
}

def list_profiles():
    return {"profiles": [{"id": k, "name": v["name"], "keys": v["keys"]} for k, v in PROFILES.items()],
            "scope": "jogos próprios, offline e para um jogador; um evento discreto por confirmação"}

def validate_profile_key(profile_id: str, key: str) -> bool:
    profile = PROFILES.get(profile_id)
    if not profile:
        raise ValueError("Perfil de acessibilidade desconhecido.")
    if key not in profile["keys"]:
        raise ValueError("Tecla não pertence ao perfil selecionado.")
    return True
