import importlib
from types import SimpleNamespace

import pytest

from automaton_commons.screen.capture import LibScreen
from automaton_commons.screen.resolution import ResolutionProfiles
from automaton_commons.types import PixelDef as PixelDefModule
from automaton_commons.utils.diagnostics.Logger import Logger
from zzz_automaton.types.StageTypeDatabase import StageType
from zzz_automaton.ui_navigation import Outposts as OutpostsModule
from zzz_automaton.ui_navigation.Outposts import Outposts

States = Outposts.Filter.States


class FakeOffset:
    def __init__(self, value) -> None:
        self.value = value

    def Get(self):
        return self.value


@pytest.fixture
def board(monkeypatch):
    clicks = []
    monkeypatch.setattr(Logger, "Log", classmethod(lambda cls, message, level: None))
    monkeypatch.setattr(OutpostsModule, "Click", lambda position, delay=0, speed=0: clicks.append(position))
    monkeypatch.setattr(OutpostsModule, "Sleep", lambda ms: None)
    for name in ("NH_FILTER", "HC_FILTER", "EC_FILTER"):
        monkeypatch.setattr(Outposts.State, name, States.DISABLED)
    monkeypatch.setattr(Outposts.State, "WEEKLY_CAPPED", False)
    return clicks


def test_FilterStateByColorFallsBackToUnavailable():
    assert Outposts.GetFilterStateByColor("0x008BFF") is States.ENABLED
    assert Outposts.GetFilterStateByColor("0x1C1C1C") is States.DISABLED
    assert Outposts.GetFilterStateByColor("0x123456") is States.UNAVAILABLE


def test_KnownGoodFiltersSkipTheFilterScreen(board, monkeypatch):
    monkeypatch.setattr(Outposts.State, "NH_FILTER", States.ENABLED)
    monkeypatch.setattr(Outposts.State, "EC_FILTER", States.ENABLED)
    monkeypatch.setattr(Outposts.State, "HC_FILTER", States.UNAVAILABLE)
    opened = []
    monkeypatch.setattr(Outposts, "OpenIntelBoardFilter", classmethod(lambda cls: opened.append(True)))

    Outposts.OpenAndFilterIntelBoard()
    assert opened == []


def test_DisableAllOutpostFiltersClicksOnlyEnabledCells(board, monkeypatch):
    class Offsets:
        OBJECTIVE_OUTPOST_OFFSET = FakeOffset(100)
        FILTER_COLUMN = FakeOffset(300)
        FILTER_ROW = FakeOffset(50)

    monkeypatch.setattr(OutpostsModule, "Offset", Offsets)
    monkeypatch.setattr(Outposts, "FindLastFilterOption", classmethod(lambda cls, outpostRows: [1000, 900]))
    enabled = {(1300, 750), (1000, 600)}

    def Color(point):
        return States.ENABLED["color"] if tuple(point.coords) in enabled else States.DISABLED["color"]

    monkeypatch.setattr(OutpostsModule, "GetColor", Color)
    Outposts.DisableAllOutpostFilters(5)
    assert sorted(tuple(position) for position in board) == sorted(enabled)


class Offsets:
    OBJECTIVE_OUTPOST_OFFSET = FakeOffset(200)
    FILTER_COLUMN = FakeOffset(300)
    FILTER_ROW = FakeOffset(77)


def FilterPanel(monkeypatch, outpostRows, enabled=()):
    """Fakes the filter panel: outpost rows of buttons from y 430 down, the Objective header after them, HC at 971 with 5 rows."""
    monkeypatch.setattr(OutpostsModule, "Offset", Offsets)
    monkeypatch.setattr(OutpostsModule, "IsInScreen", lambda pixels, delay=1250, variation=0, log=None: True)
    monkeypatch.setattr(Outposts.Filter.FIRST_OUTPOST, "GetCoords", lambda: [900, 430])
    monkeypatch.setattr(Outposts.Filter.LAST_OBJECTIVE, "GetCoords", lambda: [1000, 971])
    rowsY = [430 + (row * 77) for row in range(outpostRows)]
    objectiveY = (971 - ((5 - outpostRows) * 77)) - 77
    objectives = {(1000, objectiveY), (1300, objectiveY)}

    def Color(point):
        x, y = point.coords
        if tuple(point.coords) in enabled:
            return States.ENABLED["color"]
        if ((x == 900) and (y in rowsY)) or (tuple(point.coords) in objectives):
            return States.DISABLED["color"]
        return "0x8E8E8E"

    monkeypatch.setattr(OutpostsModule, "GetColor", Color)


@pytest.mark.parametrize("outpostRows", [1, 3, 5])
def test_OutpostRowsAreCountedUpToTheObjectiveHeader(board, monkeypatch, outpostRows):
    FilterPanel(monkeypatch, outpostRows)
    assert Outposts.CountOutpostRows() == outpostRows


def test_HardCommissionMovesUpWithFewerOutposts(board, monkeypatch):
    FilterPanel(monkeypatch, 1)
    assert Outposts.FindLastFilterOption(Outposts.CountOutpostRows()) == [1000, 971 - (4 * 77)]


def test_DisableAllOutpostFiltersOnlyScansJoinedRows(board, monkeypatch):
    # With 2 rows the bottom outpost row is at 740 - 200; a blue pixel 3 rows up is not an outpost
    lastRowY = (971 - (3 * 77)) - 200
    FilterPanel(monkeypatch, 2, enabled={(1300, lastRowY), (1000, lastRowY - (3 * 77))})
    Outposts.DisableAllOutpostFilters(Outposts.CountOutpostRows())
    assert [tuple(position) for position in board] == [(1300, lastRowY)]


def test_NoOutpostsJoinedLeavesTheFilterUntouched(board, monkeypatch):
    FilterPanel(monkeypatch, 0)
    monkeypatch.setattr(Outposts, "OpenIntelBoardFilter", classmethod(lambda cls: None))
    monkeypatch.setattr(Outposts, "BackToIntelBoard", classmethod(lambda cls, loops=10, delay=500: None))

    assert Outposts.OpenAndFilterIntelBoard() is False
    assert board == []


def test_JoinedOutpostsGetFiltered(board, monkeypatch):
    FilterPanel(monkeypatch, 1)
    monkeypatch.setattr(Outposts, "OpenIntelBoardFilter", classmethod(lambda cls: None))
    monkeypatch.setattr(Outposts, "BackToIntelBoard", classmethod(lambda cls, loops=10, delay=500: None))

    assert Outposts.OpenAndFilterIntelBoard() is True
    assert Outposts.State.NH_FILTER is States.ENABLED
    assert Outposts.State.EC_FILTER is States.ENABLED


@pytest.mark.parametrize("popup,red,capped", [(True, True, True), (True, False, False), (False, True, False)])
def test_OnlyRedTextInThePopupSetsTheCap(board, monkeypatch, popup, red, capped):
    keys = []
    monkeypatch.setattr(OutpostsModule, "SendKey", keys.append)
    monkeypatch.setattr(OutpostsModule, "Confirm", SimpleNamespace(DEFAULT=SimpleNamespace(Wait=lambda *_: popup)))
    monkeypatch.setattr(Outposts.Commission, "CAP_TEXT", SimpleNamespace(Wait=lambda *_: red))

    assert Outposts.DismissWeeklyCapPopup() is capped
    assert Outposts.State.WEEKLY_CAPPED is capped
    assert keys == (["Esc"] if capped else [])


# The German text runs from 1056 px left of the centre to 914 px right of it at 1440p, with the limit at its end
@pytest.mark.parametrize(("width", "height"), [(3440, 1440), (2560, 1440), (2560, 1080), (1920, 1080)])
def test_TheWholeWeeklyCapTextIsSearched(host, monkeypatch, width, height):
    for module in (LibScreen, PixelDefModule, ResolutionProfiles):
        monkeypatch.setattr(module, "GetGameClientSize", lambda: [width, height])
    area = Outposts.Commission.CAP_TEXT.Get()
    left, right = area.GetTopLeftCoords()[0], area.GetBottomRightCoords()[0]
    scale = height / 1440
    assert 0 <= left <= ((width / 2) - (1056 * scale))
    assert ((width / 2) + (914 * scale)) <= right <= width


@pytest.fixture
def commission(board, monkeypatch):
    """commission(fight, isRewardShown) takes one; `fight` is what the battle returns, or the deploy's error."""
    monkeypatch.setattr(OutpostsModule.DryRun, "active", False)
    for name in ("AcceptCommission", "AcceptFailed", "BackToIntelBoard"):
        monkeypatch.setattr(Outposts, name, classmethod(lambda cls, *args: None))
    monkeypatch.setattr(OutpostsModule, "BattleMaster", SimpleNamespace(PRESET=1, LoadPreset=lambda teamID: None))
    stageSelect = importlib.import_module("zzz_automaton.stage_select.StageSelect").StageSelect
    for name in ("ClickOnNextHIA", "IsInMaintenanceWarningScreen"):
        monkeypatch.setattr(OutpostsModule.LibStageSelect, name, classmethod(lambda cls, *args: None))
    monkeypatch.setattr(stageSelect, "SelectTeam", classmethod(lambda cls, preset: None))
    monkeypatch.setattr(OutpostsModule.Confirm, "DontShowAgain", lambda: None)

    def Take(fight, isRewardShown=True):
        def Deploy(cls):
            if isinstance(fight, Exception):
                raise fight

        monkeypatch.setattr(stageSelect, "DeployTeam", classmethod(Deploy))
        monkeypatch.setattr(OutpostsModule.NotoriousHunt, "DoNotoriousHunt", classmethod(lambda cls, *args, **kwargs: fight))
        monkeypatch.setattr(Outposts, "ClaimCommissionReward", classmethod(lambda cls: isRewardShown))
        return Outposts.TakeCommission(SimpleNamespace(id=1, type=SimpleNamespace(id=StageType.NOTORIOUS_HUNT)), 1)

    return Take


@pytest.mark.parametrize(("fight", "isRewardShown", "outcome"), [
    (1, True, "CLAIMED"), (1, False, "FAILED"), (2, True, "GAVE_UP"), (None, True, "FAILED"), (RuntimeError("no team"), True, "FAILED"),
])
def test_ACommissionIsClaimedOnlyWithItsRewardOnScreen(commission, fight, isRewardShown, outcome):
    assert commission(fight, isRewardShown) == getattr(Outposts.CommissionOutcome, outcome)
