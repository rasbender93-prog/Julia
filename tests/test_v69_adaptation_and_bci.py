from jarvis.conversation_adaptation import analyze_message, build_response_guidance
from jarvis.ai_conversation_bridge import prepare_import, list_providers
from jarvis.bci_sandbox import status, validate_command

def test_sarcasm_is_only_low_confidence_hint():
    result = analyze_message("Que maravilha, só que não")
    assert result["possible_irony_or_sarcasm"] is True
    assert result["confidence"] == "low"

def test_guidance_is_contextual_and_non_anthropomorphic():
    result = build_response_guidance("Estou frustrado com o erro", "tentativa anterior")
    assert result["context_available"] is True
    assert any("não alegue sentir emoções" in x for x in result["guidance"])

def test_ai_import_requires_explicit_confirmation():
    try:
        prepare_import("chatgpt", "Conversa", "conteúdo", False)
        assert False
    except PermissionError:
        pass
    assert prepare_import("chatgpt", "Conversa", "conteúdo", True)["status"] == "awaiting_user_review"

def test_bci_is_synthetic_and_disabled_by_default():
    assert status()["enabled"] is False
    assert status()["hardware_connected"] is False
    assert validate_command("select", .95, .96)["requires_confirmation"] is True
    assert validate_command("select", .60, .96)["accepted"] is False
    assert validate_command("launch_shell", .99, .99)["accepted"] is False
