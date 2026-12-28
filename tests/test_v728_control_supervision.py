from jarvis.control_supervision_v728 import status, simulate_state_machine, review_event, requirements_template


def test_status_is_virtual_only():
    s = status()
    assert s["physical_io"] is False
    assert "actuator commands" in s["disabled"]


def test_state_machine_accepts_documented_edges():
    r = simulate_state_machine({"states": ["IDLE", "REVIEW", "DONE"], "initial_state": "IDLE",
                               "transitions": [{"from": "IDLE", "to": "REVIEW"}, {"from": "REVIEW", "to": "DONE"}],
                               "event_sequence": ["REVIEW", "DONE"]})
    assert r["state_history"] == ["IDLE", "REVIEW", "DONE"]
    assert r["physical_execution"] is False


def test_state_machine_rejects_undefined_transition():
    r = simulate_state_machine({"states": ["A", "B"], "initial_state": "A", "transitions": [], "event_sequence": ["B"]})
    assert len(r["rejected_transitions"]) == 1


def test_state_machine_rejects_unknown_state():
    try:
        simulate_state_machine({"states": ["A"], "initial_state": "B"})
    except ValueError:
        pass
    else:
        raise AssertionError("unknown initial state must fail")


def test_event_requires_human_review():
    r = review_event({"event_type": "synthetic_threshold", "title": "Limite demonstrativo", "severity": "review"})
    assert r["requires_human_review"] is True and r["automatic_response"] is False


def test_requirements_template_has_safety_review():
    ids = {x["id"] for x in requirements_template()["sections"]}
    assert {"hazards", "validation", "change"} <= ids
