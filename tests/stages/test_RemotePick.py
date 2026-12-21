"""The manager's stage pick reaches the picker through RemoteRuns, not through the .sav file."""

import pytest

from automaton_commons.remote.RemoteRuns import RemoteRuns, RunStart
from automaton_commons.utils.config import IniValidator as IniValidatorModule
from zzz_automaton.Constants import BatteryDefaults
from zzz_automaton.gui import StageSelectLogic
from zzz_automaton.gui.StageSelectLogic import StageSelectHooks
from zzz_automaton.types.StageDatabase import StageDatabase
from zzz_automaton.types.StageTypeDatabase import StageTypeDatabase
from zzz_automaton.types.State import State

PICK = {"typeId": 1, "stageId": 1, "amount": 160, "espresso": 1}


@pytest.fixture
def remote(host, stageDB, monkeypatch):
    """What the picker processed, and a way to run a function as the run the command line asked for."""
    processed = []

    def ProcessSelection(typeID, stageID, amount, preview=True):
        processed.append((typeID, stageID, amount, preview))
        return True

    monkeypatch.setattr(StageSelectHooks, "ProcessSelection", staticmethod(ProcessSelection))
    monkeypatch.setattr(StageSelectHooks, "remotePick", None)
    monkeypatch.setattr(StageSelectLogic, "ActivateGame", lambda: None)
    monkeypatch.setattr(State, "_instance", None)
    # the databases the game's main assigns to the validators
    monkeypatch.setattr(IniValidatorModule, "StageTypeDatabase", StageTypeDatabase)
    monkeypatch.setattr(IniValidatorModule, "StageDatabase", StageDatabase)
    monkeypatch.setattr(RemoteRuns, "_userMacro", staticmethod(lambda: False))
    RemoteRuns.Reset()

    def RunAs(pick, fn):
        RemoteRuns.RunFromCommandLine(RunStart("macro", "farm_mats", "run-1", pick), fn)

    yield processed, RunAs
    RemoteRuns.Reset()


def _Resolve() -> tuple[bool, bool, bool]:
    first = StageSelectHooks.HasRemotePick()
    second = StageSelectHooks.HasRemotePick()
    return first, second, StageSelectHooks.RunRemotePick()


def test_TheRunsPickIsResolvedOnceWithoutThePreview(remote):
    processed, runAs = remote
    results = []
    runAs(PICK, lambda: results.append(_Resolve()))
    assert results == [(True, True, True)]
    assert processed == [(1, 1, 160, False)]
    assert State.GetInstance().IsEspresso()


def test_ThePickIsGoneOnceTheRunUsedIt(remote):
    processed, runAs = remote
    runAs(PICK, lambda: _Resolve())
    assert StageSelectHooks.HasRemotePick() is False
    assert len(processed) == 1


def test_ARunWithoutAPickAsksTheUser(remote):
    _processed, runAs = remote
    results = []
    runAs(None, lambda: results.append(StageSelectHooks.HasRemotePick()))
    assert results == [False]


def test_ALocalRunAfterARemoteOneNeverSeesItsPick(remote):
    _processed, runAs = remote
    runAs(PICK, lambda: None)
    assert StageSelectHooks.HasRemotePick() is False


def test_ValuesOutsideTheGamesStagesFallBackToTheValidators(remote):
    processed, runAs = remote
    runAs({"typeId": 999, "stageId": 999, "amount": 0, "espresso": 0}, lambda: _Resolve())
    assert processed == [(1, 1, BatteryDefaults.AMOUNT, False)]
    assert not State.GetInstance().IsEspresso()


def test_AMissingKeyTakesTheOldDefaults(remote):
    processed, runAs = remote
    runAs({"typeId": 1}, lambda: _Resolve())
    assert processed == [(1, 1, BatteryDefaults.AMOUNT, False)]
    assert not State.GetInstance().IsEspresso()
