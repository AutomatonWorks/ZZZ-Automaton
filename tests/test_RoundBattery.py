"""Tests.ahk2 TestBatteryToArrayBurnouts: how Expert Challenge battery is split into runs."""

import pytest

from zzz_automaton.types.StageTypeDatabase import StageType

BURNOUT_STAGE = 15
PLAIN_STAGE = 1


@pytest.mark.parametrize("value", [0, 40, 120, 400])
def test_PlainExpertChallengeRunsTakeOneCharge(stageDB, value):
    assert stageDB.SplitEnergy(value, StageType.EXPERT_CHALLENGE, PLAIN_STAGE) == [40] * (value // 40)


@pytest.mark.parametrize(("value", "runs"), [
    (0, []), (40, [40]), (80, [80]), (120, [80, 40]), (200, [80, 80, 40]), (400, [80, 80, 80, 80, 80]),
])
def test_BurnoutExpertChallengeRunsTakeTwoCharges(stageDB, value, runs):
    assert stageDB.SplitEnergy(value, StageType.EXPERT_CHALLENGE, BURNOUT_STAGE) == runs
