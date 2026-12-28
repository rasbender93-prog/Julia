import math
from jarvis.biomechanics import joint_angle
from jarvis.robotics import simulate_step, capabilities
from jarvis.academic import research_map
from jarvis.cyber_defense import incident_guidance
from jarvis.game_tools import run_input_test
import pytest
from jarvis.database import init_db

init_db()


def test_right_angle():
    result = joint_angle([0, 0], [1, 0], [1, 1])
    assert result["angle_degrees"] == 90.0


def test_simulation_is_bounded_and_nonphysical():
    result = simulate_step(98, 0, 10, 0)
    assert result["position"]["x"] == 100
    assert result["physical_device_controlled"] is False
    assert capabilities()["mode"] == "simulation_only"


def test_research_scope_and_incident_plan():
    plan = research_map()
    assert "neurociencias" in plan["domains"]
    incident = incident_guidance("Alerta de login desconhecido")
    assert incident["automatic_changes"] is False


def test_game_input_requires_nonviolent_scope():
    with pytest.raises(PermissionError):
        run_input_test(["w"], 1, True, True, False)
