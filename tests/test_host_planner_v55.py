import pytest
from jarvis import host_planner


def test_no_equipment_is_honest_about_always_on_availability():
    plan = host_planner.build_plan()
    assert plan['readiness'] == 'waiting_for_host'
    assert plan['always_on_available'] is False
    assert plan['free_path'] == 'reuse_existing_hardware_only'
    assert plan['cost_guard']['paid_services_allowed'] is False


def test_planner_never_mutates_network_or_installs_software():
    plan = host_planner.build_plan('mini_pc', 'linux', 'cgnat')
    assert plan['readiness'] == 'inventory_needed'
    assert plan['network_note'].startswith('CGNAT')
    assert all(value is False for value in plan['mutations'].values())


def test_invalid_inventory_is_rejected():
    with pytest.raises(ValueError):
        host_planner.build_plan('unknown_device', 'linux', 'unknown')
