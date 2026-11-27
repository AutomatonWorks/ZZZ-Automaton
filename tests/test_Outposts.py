import pytest

from automaton_commons.i18n import Locale as LocaleModule
from automaton_commons.i18n.Locale import Locale
from automaton_commons.utils.Logger import Logger
from zzz_automaton.i18n.Lang_en import Lang_en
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
    monkeypatch.setattr(OutpostsModule, "IsInScreen", lambda pixels, delay=1250, variation=0, log=None: True)
    monkeypatch.setattr(Outposts, "FindLastFilterOption", classmethod(lambda cls: [1000, 900]))
    enabled = {(1300, 750), (1000, 600)}

    def Color(point):
        return States.ENABLED["color"] if tuple(point.coords) in enabled else States.DISABLED["color"]

    monkeypatch.setattr(OutpostsModule, "GetColor", Color)
    Outposts.DisableAllOutpostFilters()
    assert sorted(tuple(position) for position in board) == sorted(enabled)


def test_WeeklyCapPopupTextSetsTheCap(board, monkeypatch):
    monkeypatch.setattr(LocaleModule, "Lang_en", Lang_en)
    monkeypatch.setattr(Locale, "Lang", classmethod(lambda cls: "en"))
    monkeypatch.setattr(OutpostsModule, "GetGameClientSize", lambda: [3440, 1440])
    monkeypatch.setattr(OutpostsModule, "GetGameClientOrigin", lambda: [0, 0])
    monkeypatch.setattr(Outposts.Commission.CAP_TEXT, "GetCoords", lambda: [224, 695])
    monkeypatch.setattr(OutpostsModule.LibOCR, "ReadText", staticmethod(lambda x, y, w, h, scales=None: "Weekly acquisition limit reached"))

    assert Outposts.ReadWeeklyCap()
    assert Outposts.State.WEEKLY_CAPPED is True
