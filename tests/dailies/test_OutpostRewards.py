from types import SimpleNamespace

import pytest

from zzz_automaton.ui_navigation import OutpostRewards as module
from zzz_automaton.ui_navigation.OutpostRewards import OutpostRewards
from zzz_automaton.ui_navigation.Outposts import Outposts
from zzz_automaton.utils.reporting.Report import Report

ROW_TOP = 300
ROW_HEIGHT = 132


class FakeManage:
    """The board and Manage Commission: `claimable` says which rows still hold a reward, the first starts selected."""

    def __init__(self, claimable: list[bool], selectsNext: bool, rewardShows: bool, popupCloses: bool) -> None:
        self.popupCloses = popupCloses
        self.claimable = list(claimable)
        self.selectsNext = selectsNext
        self.rewardShows = rewardShows
        self.selected = 0
        self.popup = False
        self.deletions = 0
        self.screen = "board"
        self.timesOpened = 0
        self.boardChecks = 0
        self.report = []

    def ManageBadge(self, *_) -> bool:
        self.boardChecks += 1
        return (self.screen == "board") and any(self.claimable)

    def ClickUntil(self, target, waitPixel, delay, variation, timeout) -> bool:
        if target is OutpostRewards.CLAIM:
            assert delay >= timeout, "a second click can land on Deletion Record"
            self.Click(target)
            if not self.popup:
                raise RuntimeError("no reward popup")
            return True
        self.screen = "manage"
        self.timesOpened += 1
        return True

    def BackToBoard(self, *_) -> None:
        self.screen = "board"

    def ClaimBadge(self, *_) -> bool:
        return (not self.popup) and any(self.claimable) and self.claimable[self.selected]

    def RowBadge(self, *_):
        return [110, ROW_TOP + (self.claimable.index(True) * ROW_HEIGHT)] if any(self.claimable) else False

    def Click(self, target, *_) -> None:
        if target is not OutpostRewards.CLAIM:
            self.selected = (target[1] - ROW_TOP) // ROW_HEIGHT
        elif not self.claimable[self.selected]:
            self.deletions += 1
        elif self.rewardShows:
            self.claimable[self.selected] = False
            self.popup = True

    def SendKeyUntil(self, key, waitPixel, *_) -> bool:
        assert (key, waitPixel) == ("Esc", OutpostRewards.MANAGE_SCREEN)
        assert self.popup, "Esc without the popup leaves Manage Commission"
        if not self.popupCloses:
            return False
        self.popup = False
        if self.selectsNext and any(self.claimable):
            self.selected = self.claimable.index(True)
        return True


@pytest.fixture
def play(host, monkeypatch):
    def Play(claimable: list[bool], selectsNext: bool = True, rewardShows: bool = True, dryRun: bool = False,
             wheelMark: bool = True, popupCloses: bool = True) -> FakeManage:
        game = FakeManage(claimable, selectsNext, rewardShows, popupCloses)
        offsets = SimpleNamespace(CLAIM_ROW_X=SimpleNamespace(Get=lambda: 200), CLAIM_ROW_Y=SimpleNamespace(Get=lambda: 60))
        monkeypatch.setattr(module, "Offset", offsets)
        monkeypatch.setattr(module, "StatusOverlay", SimpleNamespace(Step=lambda text: None))
        monkeypatch.setattr(Outposts, "IsInIntelBoard", classmethod(lambda cls, delay=0: game.screen == "board"))
        monkeypatch.setattr(Outposts, "BackToIntelBoard", game.BackToBoard)
        monkeypatch.setattr(Outposts.State, "COMMISSIONS_AVAILABLE", True)
        monkeypatch.setattr(module, "Click", game.Click)
        monkeypatch.setattr(module, "ClickUntil", game.ClickUntil)
        monkeypatch.setattr(module, "SendKeyUntil", game.SendKeyUntil)
        monkeypatch.setattr(module, "Sleep", lambda ms: None)
        monkeypatch.setattr(module, "WaitSettled", lambda *args: True)
        monkeypatch.setattr(module, "BackToScreen", lambda *args: True)
        monkeypatch.setattr(module.Game, "ShortcutWheelEXChecker", classmethod(lambda cls: wheelMark))
        monkeypatch.setattr(module.DryRun, "Skip", lambda *args: dryRun)
        monkeypatch.setattr(module.GlobalReport, "AddItem", lambda *item: game.report.append(item))
        monkeypatch.setattr(OutpostRewards.MANAGE_BADGE, "Wait", game.ManageBadge)
        monkeypatch.setattr(OutpostRewards.CLAIM_BADGE, "Wait", game.ClaimBadge)
        monkeypatch.setattr(OutpostRewards.ROW_BADGE, "Wait", game.RowBadge)
        OutpostRewards.Claim()
        assert game.deletions == 0
        assert game.screen == "board"
        return game

    return Play


@pytest.mark.parametrize("selectsNext", [True, False])
@pytest.mark.parametrize("claimable", [[True], [True, True, True], [False, True, True]])
def test_EveryRewardIsClaimed(play, claimable, selectsNext):
    game = play(claimable, selectsNext)
    assert not any(game.claimable)
    assert game.report == [("done", Report.OUTPOST_REWARDS, Report.Commissions(sum(claimable)))]


@pytest.mark.parametrize("claimable", [[], [False, False]])
def test_WithoutRewardsManageStaysClosed(play, claimable):
    game = play(claimable)
    assert game.timesOpened == 0
    assert game.report == [("nothing", Report.OUTPOST_REWARDS, Report.NOTHING_TO_CLAIM)]


def test_WithoutTheMarkOfTheWheelTheBoardIsNotChecked(play):
    game = play([True], wheelMark=False)
    assert game.boardChecks == 0
    assert game.report == [("nothing", Report.OUTPOST_REWARDS, Report.NOTHING_TO_CLAIM)]


def test_ARewardThatDoesNotShowIsReportedWithoutRaising(play):
    game = play([True, True], rewardShows=False)
    assert [item[0] for item in game.report] == ["failed"]


def test_APopupThatDoesNotCloseIsReportedWithoutRaising(play):
    game = play([True, True], popupCloses=False)
    assert game.report == [("failed", Report.OUTPOST_REWARDS,
                            Report.Commissions(1) + ", " + Report.OUTPOST_REWARD_NOT_CLAIMED)]


def test_ADryRunClaimsNothing(play):
    game = play([True, True], dryRun=True)
    assert game.claimable == [True, True]
