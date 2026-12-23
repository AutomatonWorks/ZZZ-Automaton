import pytest

from automaton_commons.utils.diagnostics.Logger import Logger
from zzz_automaton.battle import PostBattle as PostBattleModule
from zzz_automaton.battle.PostBattle import PostBattle
from zzz_automaton.Constants import CombatStatus
from zzz_automaton.types.StageTypeDatabase import StageType
from zzz_automaton.types.State import State
from zzz_automaton.ui_navigation.Navigation import Confirm
from zzz_automaton.utils.battery.BatteryCheck import BatteryCheck
from zzz_automaton.utils.reporting.Report import GlobalReport


class FakeResultScreen:
    """Result screen that stays up for `clicksNeeded` Continue clicks; time moves only through Sleep."""

    def __init__(self, monkeypatch, clicksNeeded=1, stageType=StageType.AREA_PATROL):
        self.clicks = []
        self.now = 0
        self.clicksNeeded = clicksNeeded
        self.restoreDialog = False
        self.shown = set()
        monkeypatch.setattr(State.GetInstance(), "GetStageTypeID", lambda: stageType)
        monkeypatch.setattr(PostBattleModule, "Click", self.Click)
        monkeypatch.setattr(PostBattleModule, "Sleep", self.Sleep)
        monkeypatch.setattr(PostBattleModule, "TickCount", lambda: self.now)
        monkeypatch.setattr(PostBattle.RESULT_SCREEN, "Wait", lambda timeout=50, variation=0, log=True: len(self.clicks) < self.clicksNeeded)
        monkeypatch.setattr(BatteryCheck, "IsRestoreDialogShown", lambda: self.restoreDialog)
        for pixel in (Confirm.OPTIONS_2, Confirm.OPTIONS_2_CANCEL, Confirm.OPTIONS_3_2, Confirm.OPTIONS_3_3):
            monkeypatch.setattr(pixel, "Wait", self.Seen(pixel))

    def Seen(self, pixel):
        return lambda timeout=50, variation=0, log=True: pixel in self.shown

    def Click(self, target, delay=0):
        self.clicks.append(target)

    def Sleep(self, ms):
        self.now += ms


@pytest.fixture(autouse=True)
def quiet(monkeypatch):
    monkeypatch.setattr(Logger, "Log", classmethod(lambda cls, message, level: None))


def test_ContinueIsClickedAgainWhileTheResultScreenStaysUp(monkeypatch):
    screen = FakeResultScreen(monkeypatch, clicksNeeded=3)
    PostBattle.ContinueToNextRun()
    assert screen.clicks == [PostBattle.CONTINUE] * 3


def test_ASingleClickThatLeavesTheResultScreenIsNotRepeated(monkeypatch):
    screen = FakeResultScreen(monkeypatch, clicksNeeded=1)
    PostBattle.ContinueToNextRun()
    assert screen.clicks == [PostBattle.CONTINUE]


def test_TheRestoreDialogStopsTheClicks(monkeypatch):
    screen = FakeResultScreen(monkeypatch, clicksNeeded=99)
    screen.restoreDialog = True
    PostBattle.ContinueToNextRun()
    assert screen.clicks == [PostBattle.CONTINUE]


def test_ContinueWorksAgainAsTheRetryAfterARestore(monkeypatch):
    screen = FakeResultScreen(monkeypatch, clicksNeeded=2)
    screen.restoreDialog = True
    PostBattle.ContinueToNextRun()
    screen.restoreDialog = False
    PostBattle.ContinueToNextRun()
    assert screen.clicks == [PostBattle.CONTINUE] * 2


@pytest.mark.parametrize("dialog", [
    (Confirm.OPTIONS_2, Confirm.OPTIONS_2_CANCEL),
    (Confirm.OPTIONS_3_2, Confirm.OPTIONS_3_3),
])
def test_ANotoriousHuntConfirmDialogStopsTheClicks(monkeypatch, dialog):
    screen = FakeResultScreen(monkeypatch, clicksNeeded=99, stageType=StageType.NOTORIOUS_HUNT)
    screen.shown.update(dialog)
    monkeypatch.setattr(Confirm.OPTIONS_2, "Click", lambda *args: screen.clicks.append("confirm"))
    monkeypatch.setattr(PostBattle, "ClickOnPursuit", staticmethod(lambda: screen.clicks.append("pursuit")))
    PostBattle.ContinueToNextRun()
    assert screen.clicks[0] == PostBattle.CONTINUE
    assert PostBattle.CONTINUE not in screen.clicks[1:]


def test_ALoneGreenPixelIsNotAConfirmDialog(monkeypatch):
    screen = FakeResultScreen(monkeypatch, clicksNeeded=3, stageType=StageType.NOTORIOUS_HUNT)
    screen.shown.add(Confirm.OPTIONS_2)
    monkeypatch.setattr(Confirm.OPTIONS_2, "Click", lambda *args: None)
    monkeypatch.setattr(PostBattle, "ClickOnPursuit", staticmethod(lambda: None))
    PostBattle.ContinueToNextRun()
    assert screen.clicks == [PostBattle.CONTINUE] * 3


def test_CompleteIsClickedWhenTheResultScreenComesBackLateAfterACancelledRestore(monkeypatch):
    # seen in game: the screen was still covered 100 ms after Cancel, so Complete was never clicked
    cancelled = []
    clicks = []

    def ResultWait(timeout=50, variation=0, log=True):
        if clicks:
            return False
        return (not cancelled) or (timeout >= 2000)

    def CancelRestore(retry):
        cancelled.append(True)
        return 2

    def ClickWhile(target, whileShown, delay, *args):
        # the wait before it left the screen uncovered
        clicks.append(target)

    waits = []
    monkeypatch.setattr(PostBattle.RESULT_SCREEN, "Wait", lambda *args: waits.append(ResultWait(*args)) or waits[-1])
    monkeypatch.setattr(PostBattleModule, "SetTimer", lambda *args: None)
    monkeypatch.setattr(PostBattleModule, "Sleep", lambda ms: None)
    monkeypatch.setattr(PostBattleModule, "ClickWhile", ClickWhile)
    monkeypatch.setattr(PostBattleModule.Uninterruptible, "IsHeld", lambda: False)
    monkeypatch.setattr(PostBattle, "ContinueToNextRun", lambda: None)
    monkeypatch.setattr(BatteryCheck, "ResolveRestore", CancelRestore)
    monkeypatch.setattr(GlobalReport, "AddCombatRun", lambda: None)
    assert PostBattle.EndBattle(100, 1) == CombatStatus.BATTLE_COMPLETED
    assert waits == [True, True]
    assert clicks == [PostBattle.COMPLETED]


def test_TheClicksGiveUpWithAnErrorWhenTheResultScreenNeverLeaves(monkeypatch):
    screen = FakeResultScreen(monkeypatch, clicksNeeded=10**6)
    with pytest.raises(RuntimeError, match="RESULT_SCREEN still present"):
        PostBattle.ContinueToNextRun()
    assert len(screen.clicks) == (PostBattle.LEAVE_RESULT_TIMEOUT // PostBattle.LEAVE_RESULT_RETRY_MS)
