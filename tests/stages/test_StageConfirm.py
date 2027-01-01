"""The confirmation shows the runs the way the picker does: each stretch of equal runs as "count x battery"."""

import pytest

from zzz_automaton.gui import StageSelectLogic
from zzz_automaton.types.StageTypeDatabase import StageType
from zzz_automaton.types.State import State


@pytest.mark.parametrize(("runs", "shown"), [
    ([40] * 15, "15 (15 x 40)"),
    ([80, 80, 40], "3 (2 x 80, 1 x 40)"),
])
def test_EqualRunsAreGrouped(host, stageDB, monkeypatch, runs, shown):
    confirmed = []
    monkeypatch.setattr(StageSelectLogic.GuiBridge, "Confirm", lambda *args: confirmed.append(args[4]) or True)
    monkeypatch.setattr(StageSelectLogic.ImageLoader, "Get", lambda name: name)
    monkeypatch.setattr(State, "_instance", None)
    gameState = State.GetInstance()
    gameState.SetStageTypeID(StageType.EXPERT_CHALLENGE)
    gameState.SetStageID(1)
    gameState.SetBattery(sum(runs))
    gameState.SetBatteryRuns(runs)

    assert StageSelectLogic.ShowConfirmMsgBox(sum(runs))
    assert confirmed[0]["rows"][-1]["value"].replace("\N{NO-BREAK SPACE}", " ") == shown
