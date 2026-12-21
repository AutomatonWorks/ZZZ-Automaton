"""Notorious Hunt refill: the picker asks for every run as a Pursuit of the Depths run."""

import pytest

from zzz_automaton.gui import RefillModal, StageSelectLogic
from zzz_automaton.types.StageTypeDatabase import StageType
from zzz_automaton.types.State import State

PICKER_BATTERY = 240


@pytest.fixture
def asked(monkeypatch):
    targets = []

    def AskRefill(roundBattery):
        targets.append(State.GetInstance().GetBattery())
        return True

    monkeypatch.setattr(StageSelectLogic, "AskRefill", AskRefill)
    State.GetInstance().SetBattery(PICKER_BATTERY)
    return targets


def test_EveryRunIsPlannedAsAPursuitRun(asked):
    assert StageSelectLogic.AskPursuitRefill(3)
    assert asked == [180]


def test_ThePickerBatteryIsKeptAfterAsking(asked):
    StageSelectLogic.AskPursuitRefill(2)
    assert State.GetInstance().GetBattery() == PICKER_BATTERY


def test_NotoriousHuntRunCostIsOnePursuit():
    State.GetInstance().SetStageTypeID(StageType.NOTORIOUS_HUNT)
    assert RefillModal.RunCost(120) == 60
    assert RefillModal.RunCost(0) == 0
