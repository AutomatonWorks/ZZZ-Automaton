import pytest

from automaton_commons.utils.diagnostics.Logger import Logger
from automaton_commons.utils.macros.DryRun import DryRun
from zzz_automaton.hollow_zero import HollowZero as HollowZeroModule
from zzz_automaton.hollow_zero.HollowZero import HollowZero
from zzz_automaton.utils.reporting.Report import Report


class Screen:
    """What is on screen: the stage list with 2500 cleared or not, the Quick Complete popup once opened."""

    def __init__(self, cleared, hasServiceCard) -> None:
        self.cleared = cleared
        self.hasServiceCard = hasServiceCard
        self.popupOpen = False
        self.clicks = []

    def Click(self, position, delay=0, speed=None):
        self.clicks.append(position.name)
        if (position is HollowZero.QUICK_COMPLETE) and self.hasServiceCard:
            self.popupOpen = True
        if (position is HollowZero.QUICK_COMPLETE_CONFIRM) and self.popupOpen:
            self.popupOpen = False
            self.cleared = True

    def Shows(self, pixelDef):
        return {
            HollowZero.POINTS_2500_CLEARED: self.cleared and not self.popupOpen,
            HollowZero.QUICK_COMPLETE: not self.cleared,
            HollowZero.QUICK_COMPLETE_POPUP: self.popupOpen,
            HollowZero.STAGE_MAP: False,
        }[pixelDef]


@pytest.fixture
def screen(monkeypatch):
    def Build(cleared, hasServiceCard=True):
        fake = Screen(cleared, hasServiceCard)
        monkeypatch.setattr(Logger, "Log", classmethod(lambda cls, message, level: None))
        monkeypatch.setattr(HollowZeroModule, "Click", fake.Click)
        monkeypatch.setattr(HollowZeroModule, "Sleep", lambda ms: None)
        monkeypatch.setattr(HollowZeroModule, "SendKey", lambda key: None)
        for pixelDef in (HollowZero.POINTS_2500_CLEARED, HollowZero.QUICK_COMPLETE, HollowZero.QUICK_COMPLETE_POPUP, HollowZero.STAGE_MAP):
            monkeypatch.setattr(pixelDef, "Wait", lambda timeout=50, variation=0, log=True, shown=pixelDef: fake.Shows(shown))
        monkeypatch.setattr(DryRun, "active", False)
        return fake
    return Build


def test_AClearedStageNeedsNothing(screen):
    fake = screen(cleared=True)
    assert HollowZero.EnsureStage2500Cleared() is None
    assert fake.clicks == []


def test_AnUnclearedStageIsQuickCompleted(screen):
    fake = screen(cleared=False)
    assert HollowZero.EnsureStage2500Cleared() is None
    assert fake.clicks == [HollowZero.QUICK_COMPLETE.name, HollowZero.QUICK_COMPLETE_CONFIRM.name]
    assert fake.cleared


def test_NoServiceCardReportsWhy(screen):
    fake = screen(cleared=False, hasServiceCard=False)
    assert HollowZero.EnsureStage2500Cleared() == Report.HOLLOW_ZERO_NOT_CLEARED
    assert fake.clicks == [HollowZero.QUICK_COMPLETE.name]


def test_ADryRunSpendsNoServiceCard(screen, monkeypatch):
    fake = screen(cleared=False)
    monkeypatch.setattr(DryRun, "Skip", classmethod(lambda cls, what, button=None, verifyMs=0: True))
    assert HollowZero.EnsureStage2500Cleared() is None
    assert fake.clicks == []
