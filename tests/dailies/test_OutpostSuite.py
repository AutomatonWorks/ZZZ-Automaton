from types import SimpleNamespace

import pytest

from automaton_commons.remote.RemoteRuns import RemoteRuns
from automaton_commons.utils.diagnostics.Logger import Logger
from zzz_automaton.suites import OutpostSuite as module
from zzz_automaton.suites.OutpostSuite import OutpostSuite
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.OutpostRewards import OutpostRewards
from zzz_automaton.ui_navigation.Outposts import Outposts
from zzz_automaton.utils.locks.Lock import Lock
from zzz_automaton.utils.reporting.Report import GlobalReport, Report

SUSPEND_PC = 1
Outcome = Outposts.CommissionOutcome


class FakeBoard:
    """`outcomes` is how each commission on the board ends; `events` is what the run did, in order."""

    def __init__(self) -> None:
        self.settings = {"OutpostLockWeekly": 0, "OutpostMaxCommissions": 50, "OutpostEndAction": SUSPEND_PC}
        self.outcomes = []
        self.events = []
        self.items = []
        self.actions = []

    def Fight(self, *_) -> str:
        self.events.append("fight")
        return self.outcomes.pop(0)


@pytest.fixture
def board(monkeypatch):
    game = FakeBoard()

    def Set(name, result):
        monkeypatch.setattr(Outposts, name, lambda *args: result)

    monkeypatch.setattr(Logger, "Log", classmethod(lambda cls, message, level: None))
    monkeypatch.setattr(module, "StatusOverlay", SimpleNamespace(Step=lambda text: None, SetLock=lambda text: None))
    monkeypatch.setattr(module, "AccountSettings", SimpleNamespace(Read=lambda key, default=None: game.settings.get(key, default)))
    monkeypatch.setattr(module, "Sleep", lambda ms: None)
    monkeypatch.setattr(module, "BattleMaster", SimpleNamespace(PRESET=1, HasTeam=lambda teamID: True))
    monkeypatch.setattr(module, "BackToScreen", lambda *args: game.events.append("leave"))
    monkeypatch.setattr(module, "RunEndAction", game.actions.append)
    for name, result in (("OpenIntelBoard", None), ("OpenAndFilterIntelBoard", True), ("ResetCommissions", None),
                         ("IsInIntelBoard", True), ("BackToIntelBoard", None), ("DetectEnemy", {"id": 1}),
                         ("DismissWeeklyCapPopup", False)):
        Set(name, result)
    monkeypatch.setattr(Outposts, "ClickOnFirstCommission", lambda: bool(game.outcomes))
    monkeypatch.setattr(Outposts, "TakeCommission", game.Fight)
    monkeypatch.setattr(OutpostRewards, "ClaimPending", lambda self: game.events.append("claim"))
    monkeypatch.setattr(OutpostRewards, "AddToReport", lambda self: None)
    monkeypatch.setattr(Game, "EndScreen", classmethod(lambda cls, status="completed": None))
    monkeypatch.setattr(GlobalReport, "AddItem", lambda *item: game.items.append(item))
    monkeypatch.setattr(GlobalReport, "EndReport", lambda: None)
    return game


def test_RewardsAreClaimedBeforeBetweenAndAfterTheFights(board):
    board.outcomes = [Outcome.CLAIMED, Outcome.CLAIMED]
    OutpostSuite.Run()
    assert board.events == ["claim", "fight", "claim", "fight", "claim", "claim", "leave"]
    assert board.items == [("done", Report.OUTPOSTS, Report.Commissions(2))]


def test_TheCommissionLimitStillClaimsBeforeLeaving(board):
    board.settings["OutpostMaxCommissions"] = 1
    board.outcomes = [Outcome.CLAIMED, Outcome.CLAIMED]
    OutpostSuite.Run()
    assert board.events == ["claim", "fight", "claim", "leave"]


def test_GivingUpStillClaimsBeforeLeaving(board):
    board.outcomes = [Outcome.GAVE_UP, Outcome.CLAIMED]
    OutpostSuite.Run()
    assert board.events == ["claim", "fight", "claim", "leave"]
    assert [item[0] for item in board.items] == ["failed"]


def test_AFailedCommissionIsNotCountedAndTheNextOneIsTaken(board):
    board.outcomes = [Outcome.FAILED, Outcome.CLAIMED]
    OutpostSuite.Run()
    assert board.events.count("fight") == 2
    assert board.items == [("done", Report.OUTPOSTS, Report.Commissions(1))]


def test_CommissionsThatKeepFailingEndTheRun(board):
    board.outcomes = [Outcome.CLAIMED] + ([Outcome.FAILED] * 9)
    OutpostSuite.Run()
    assert board.events.count("fight") == 1 + module.MAX_FAILURES
    assert [item[0] for item in board.items] == ["failed"]


def test_TheWeeklyCapLocksAndStillClaimsBeforeLeaving(board, monkeypatch):
    locked = []
    board.settings["OutpostLockWeekly"] = 1
    board.outcomes = [Outcome.CLAIMED, Outcome.CLAIMED]
    monkeypatch.setattr(Lock, "IsLocked", lambda lock: False)
    monkeypatch.setattr(Lock, "UpdateLock", locked.append)
    monkeypatch.setattr(Outposts, "DismissWeeklyCapPopup", lambda: setattr(Outposts.State, "WEEKLY_CAPPED", True))
    OutpostSuite.Run()
    assert board.events == ["claim", "fight", "claim", "leave"]
    assert locked == [Lock.OUTPOSTS]
    assert board.items == [("done", Report.OUTPOSTS, Report.Commissions(1) + ", " + Report.OUTPOSTS_CAPPED)]


def test_AHeldWeeklyLockOnlyClaims(board, monkeypatch):
    board.settings["OutpostLockWeekly"] = 1
    board.outcomes = [Outcome.CLAIMED]
    monkeypatch.setattr(Lock, "IsLocked", lambda lock: True)
    OutpostSuite.Run()
    assert board.events == ["claim", "leave"]
    assert board.items == [("locked", Report.OUTPOSTS, Report.OUTPOSTS_LOCKED)]
    assert board.actions == []


def test_WithoutATeamItOnlyClaims(board, monkeypatch):
    board.outcomes = [Outcome.CLAIMED]
    monkeypatch.setattr(module.BattleMaster, "HasTeam", lambda teamID: False)
    OutpostSuite.Run()
    assert board.events == ["claim", "leave"]
    assert board.items == [("nothing", Report.OUTPOSTS, Report.NO_TEAM)]
    assert board.actions == [SUSPEND_PC]


def test_TurnedOffCommissionsOnlyEndTheRun(board):
    board.outcomes = [Outcome.CLAIMED]
    OutpostSuite.Run(False)
    assert board.events == ["leave"]
    assert board.items == []
    assert board.actions == [SUSPEND_PC]


def test_OutpostsRunTheirEndActionByHand(board):
    OutpostSuite.Run()
    assert board.actions == [SUSPEND_PC]


@pytest.mark.parametrize("withCommissions", [True, False])
def test_TheWeeklyLockMeansNoEndAction(board, monkeypatch, withCommissions):
    board.settings["OutpostLockWeekly"] = 1
    monkeypatch.setattr(Lock, "IsLocked", lambda lock: False)
    OutpostSuite.Run(withCommissions)
    assert [action for action in board.actions if action] == []


def test_NoOutpostsJoinedStopsWithAReportAndNoEndAction(board, monkeypatch):
    monkeypatch.setattr(Outposts, "OpenAndFilterIntelBoard", lambda: False)
    monkeypatch.setattr(Outposts, "ResetCommissions", lambda: pytest.fail("no commissions without outposts"))
    OutpostSuite.Run()
    assert board.items == [("failed", Report.OUTPOSTS, Report.OUTPOSTS_NONE_JOINED)]
    assert board.actions == []


def test_AManagerRunLeavesTheEndActionToTheManager(board, monkeypatch):
    monkeypatch.setattr(RemoteRuns, "IsRemoteRun", classmethod(lambda cls: True))
    OutpostSuite.Run()
    assert board.actions == []


@pytest.mark.parametrize(("accountFollows", "actions"), [(False, [SUSPEND_PC]), (True, [])])
def test_TheEndActionWaitsForTheLastAccount(board, monkeypatch, accountFollows, actions):
    monkeypatch.setattr(RemoteRuns, "accountFollows", accountFollows)
    OutpostSuite.Run()
    assert board.actions == actions
