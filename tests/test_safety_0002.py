import pytest

from rpa_0002.models import Mode, PolicyBlockedError
from rpa_0002.safety import BlockedActionAdapter, NoOpActionAdapter, enforce_mode_policy


def test_validate_and_simulate_are_permitted():
    enforce_mode_policy(["validate", "simulate"], Mode.VALIDATE)
    enforce_mode_policy(["validate", "simulate"], Mode.SIMULATE)


def test_semiautomatic_and_production_are_blocked():
    with pytest.raises(PolicyBlockedError):
        enforce_mode_policy(["validate", "simulate"], Mode.SEMIAUTOMATICO)

    with pytest.raises(PolicyBlockedError):
        enforce_mode_policy(["validate", "simulate"], Mode.PRODUCCION)


def test_noop_adapter_never_executes_physical_action():
    adapter = NoOpActionAdapter()
    adapter.request("fixture_enter")
    assert adapter.requested_actions == ["fixture_enter"]


def test_blocked_adapter_rejects_action():
    with pytest.raises(PolicyBlockedError):
        BlockedActionAdapter().request("fixture_enter")
