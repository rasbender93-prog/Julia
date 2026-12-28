import json
from datetime import datetime, timezone
from . import VERSION

DEFAULT_PROFILE = {
    "version": VERSION,
    "appearance": "custom",
    "model_uri": "",
    "outfit_id": "academic-casual",
    "hair_id": "custom",
    "body_preset": "humanoid",
    "expression_intensity": 0.7,
    "gesture_intensity": 0.6,
    "personality": "hybrid",
    "voice_id": "pt-br-neutral-01",
    "available_voice_profiles": [
        {"id": "pt-br-neutral-01", "label": "Português brasileiro — neutra"},
        {"id": "pt-br-warm-01", "label": "Português brasileiro — acolhedora"},
        {"id": "pt-br-formal-01", "label": "Português brasileiro — formal"},
    ],
}

def get_profile(connect):
    with connect() as db:
        row = db.execute("SELECT value FROM jarvis_settings WHERE key='avatar_profile_v41'").fetchone()
    if not row:
        return DEFAULT_PROFILE.copy()
    try:
        saved = json.loads(row["value"])
        return {**DEFAULT_PROFILE, **saved}
    except (ValueError, TypeError):
        return DEFAULT_PROFILE.copy()

def save_profile(connect, profile):
    allowed = {**DEFAULT_PROFILE, **profile}
    allowed["version"] = VERSION
    allowed["updated_at"] = datetime.now(timezone.utc).isoformat()
    serialized = json.dumps(allowed, ensure_ascii=False)
    with connect() as db:
        db.execute(
            "INSERT INTO jarvis_settings(key,value,updated_at) VALUES(?,?,?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at",
            ("avatar_profile_v41", serialized, allowed["updated_at"]),
        )
    return allowed
