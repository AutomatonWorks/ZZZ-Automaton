import pytest

from automaton_commons import LibCommon
from automaton_commons.utils.diagnostics.Logger import Logger
from automaton_commons.utils.macros.DryRun import DryRun
from yorha import Navigation
from zzz_automaton.hollow_zero import HollowZero as HollowZeroModule
from zzz_automaton.hollow_zero.HollowZero import HollowZero
from zzz_automaton.hollow_zero.HollowZeroAgentWait import HollowZeroAgentWait
from zzz_automaton.hollow_zero.HollowZeroSquad import HollowZeroSquad
from zzz_automaton.hollow_zero.maze.MazeBoardMarker import MazeBoardMarker
from zzz_automaton.hollow_zero.maze.MazeVisionWalk import MazeVisionWalk
from zzz_automaton.ui_navigation.Navigation import Confirm
from zzz_automaton.utils.locks.Lock import Lock
from zzz_automaton.utils.reporting.Report import Report

MARKERS = {
    "map": HollowZero.STAGE_MAP,
    "list": HollowZero.POINTS_2500_CLEARED,
    "squad": HollowZeroSquad.SCREEN,
    "popup": Confirm.OPTIONS_2,
    "reward": Confirm.OPTION_1,
    "board": MazeBoardMarker,
    "cards": HollowZero.RUN_HUD,
}


class Menus:
    """The menus from the map to the run, each dropping the first `lostClicks` clicks it gets."""

    def __init__(self, lostClicks, firstScreen) -> None:
        self.lostClicks = lostClicks
        self.firstScreen = firstScreen
        self.lost = 0
        self.screen = "map"
        self.selected = False
        self.clicks = []

    def Click(self, position, delay=0, speed=None, *, postDelay=100):
        name = position if isinstance(position, str) else position.name
        self.clicks.append((self.screen, name))
        if self.lost < self.lostClicks:
            self.lost += 1
            return
        self.lost = 0
        if (self.screen == "map") and (name == HollowZero.ZONE_1.name):
            self.screen = "list"
        elif (self.screen == "list") and (name == HollowZero.POINTS_2500.name):
            self.selected = True
        elif (self.screen == "list") and (name == HollowZero.NEXT.name):
            self.screen = "squad"
        elif (self.screen == "squad") and (name == HollowZero.NEXT.name):
            self.screen = "popup"
        elif (self.screen == "popup") and (name == Confirm.OPTIONS_2.name):
            self.screen = "intro"
        elif (self.screen == "intro") and (name == HollowZero.SKIP_INTRO.name):
            self.screen = self.firstScreen

    def Shows(self, pixelDef):
        if pixelDef is HollowZero.POINTS_2500_SELECTED:
            return (self.screen == "list") and self.selected
        return MARKERS.get(self.screen) is pixelDef


@pytest.fixture
def menus(monkeypatch):
    def Build(lostClicks, squadFailure=None, firstScreen="board"):
        fake = Menus(lostClicks, firstScreen)
        monkeypatch.setattr(Logger, "Log", classmethod(lambda cls, message, level: None))
        monkeypatch.setattr(LibCommon, "Click", fake.Click)
        monkeypatch.setattr(Navigation, "Sleep", lambda ms: None)
        monkeypatch.setattr(Navigation, "WaitGone", lambda pixels, timeout, variation=0: not fake.Shows(pixels))
        monkeypatch.setattr(DryRun, "active", False)
        for pixelDef in [*MARKERS.values(), HollowZero.POINTS_2500_SELECTED]:
            monkeypatch.setattr(pixelDef, "Wait", lambda timeout=50, variation=0, log=True, shown=pixelDef: fake.Shows(shown))
        for button in (HollowZero.ZONE_1, HollowZero.POINTS_2500, HollowZero.NEXT, Confirm.OPTIONS_2, HollowZero.SKIP_INTRO):
            monkeypatch.setattr(button, "ResolveClick", lambda timeout=1, variation=0, name=button.name: name)
        monkeypatch.setattr(HollowZeroSquad, "Check", classmethod(lambda cls: squadFailure))
        return fake
    return Build


@pytest.mark.parametrize("firstScreen", ["board", "reward"])
@pytest.mark.parametrize("lostClicks", [0, 1, 2])
def test_LostClicksAreRepeatedUntilTheRunStarts(menus, lostClicks, firstScreen):
    fake = menus(lostClicks, firstScreen=firstScreen)
    assert HollowZero.SelectHZStage() is None
    assert fake.screen == firstScreen


@pytest.mark.parametrize("lostClicks", [0, 1, 2])
def test_ARejectedSquadIsNeverDeployed(menus, lostClicks):
    fake = menus(lostClicks, Report.HOLLOW_ZERO_NOT_ONE_AGENT)
    assert HollowZero.SelectHZStage() == Report.HOLLOW_ZERO_NOT_ONE_AGENT
    assert fake.screen == "squad"
    assert ("squad", HollowZero.NEXT.name) not in fake.clicks


def test_ARunDeployedByHandIsNotDeployedAgain(menus, monkeypatch):
    fake = menus(0, Report.HOLLOW_ZERO_NOT_ONE_AGENT)

    def DeployedByHand(cls, failure, isRunShown):
        fake.screen = "cards"
        assert isRunShown()
        return HollowZeroAgentWait.IN_RUN

    monkeypatch.setattr(HollowZeroAgentWait, "Run", classmethod(DeployedByHand))
    assert HollowZero.SelectHZStage() is None
    assert all(screen != "cards" for screen, _ in fake.clicks)


@pytest.mark.parametrize("failure, goesBack", [
    (Report.HOLLOW_ZERO_DEPLOYED_BY_HAND, False),
    (Report.HOLLOW_ZERO_NOBODY_CHOSE, True),
])
def test_ARunThePlayerStartedIsLeftAlone(host, monkeypatch, failure, goesBack):
    escapes = []
    monkeypatch.setattr(HollowZeroModule, "BackToScreen", lambda *args: escapes.append(args))
    monkeypatch.setattr(Lock, "IsLocked", staticmethod(lambda lock: False))
    monkeypatch.setattr(MazeVisionWalk, "Prepare", classmethod(lambda cls: None))
    monkeypatch.setattr(MazeVisionWalk, "Release", classmethod(lambda cls: None))
    monkeypatch.setattr(HollowZero, "NavigateToHZ", classmethod(lambda cls: None))
    monkeypatch.setattr(HollowZero, "SelectHZStage", classmethod(lambda cls: failure))
    assert HollowZero.Run(1, withEndScreen=False) is False
    assert bool(escapes) is goesBack
