import pytest

from automaton_commons.remote.RemoteRuns import RemoteRuns
from automaton_commons.utils.diagnostics.Logger import Logger
from zzz_automaton.suites import MacroSuites as MacroSuitesModule
from zzz_automaton.suites.MacroSuites import MacroSuites
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Outposts import Outposts
from zzz_automaton.utils.reporting.Report import GlobalReport, Report

SUSPEND_PC = 1


@pytest.fixture
def board(monkeypatch):
    actions = []
    settings = {"OutpostLockWeekly": 0, "OutpostMaxCommissions": 50, "OutpostEndAction": SUSPEND_PC}
    boardOpen = iter([True, False])

    class Settings:
        @staticmethod
        def Read(key, default=None):
            return settings.get(key, default)

    monkeypatch.setattr(Logger, "Log", classmethod(lambda cls, message, level: None))
    monkeypatch.setattr(MacroSuitesModule, "AccountSettings", Settings)
    monkeypatch.setattr(MacroSuitesModule, "Sleep", lambda ms: None)
    monkeypatch.setattr(MacroSuitesModule, "BackToScreen", lambda *args: None)
    monkeypatch.setattr(MacroSuitesModule, "RunEndAction", lambda action: actions.append(action))
    monkeypatch.setattr(Outposts, "OpenIntelBoard", classmethod(lambda cls: None))
    monkeypatch.setattr(Outposts, "OpenAndFilterIntelBoard", classmethod(lambda cls: True))
    monkeypatch.setattr(Outposts, "ResetCommissions", classmethod(lambda cls: None))
    monkeypatch.setattr(Outposts, "IsInIntelBoard", classmethod(lambda cls: next(boardOpen, False)))
    monkeypatch.setattr(Game, "EndScreen", classmethod(lambda cls, status="completed": None))
    monkeypatch.setattr(GlobalReport, "EndReport", lambda: None)
    return actions


def test_OutpostsRunTheirEndActionByHand(board):
    MacroSuites.OutpostMacro()
    assert board == [SUSPEND_PC]


def test_NoOutpostsJoinedStopsWithAReportAndNoEndAction(board, monkeypatch):
    items = []
    monkeypatch.setattr(Outposts, "OpenAndFilterIntelBoard", classmethod(lambda cls: False))
    monkeypatch.setattr(Outposts, "ResetCommissions", classmethod(lambda cls: pytest.fail("no commissions without outposts")))
    monkeypatch.setattr(GlobalReport, "AddItem", lambda status, name, detail="": items.append((status, name, detail)))

    MacroSuites.OutpostMacro()
    assert items == [("failed", Report.OUTPOSTS, Report.OUTPOSTS_NONE_JOINED)]
    assert board == []


def test_AManagerRunLeavesTheEndActionToTheManager(board, monkeypatch):
    monkeypatch.setattr(RemoteRuns, "IsRemoteRun", classmethod(lambda cls: True))
    MacroSuites.OutpostMacro()
    assert board == []
