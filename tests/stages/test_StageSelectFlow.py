import importlib
from types import SimpleNamespace

import pytest

from automaton_commons.i18n import Locale as LocaleModule
from automaton_commons.i18n.Locale import Locale
from zzz_automaton.i18n.Lang_en import Lang_en


class FakeOffset:
    def __init__(self, value) -> None:
        self.value = value

    def Get(self):
        return self.value

    def GetY(self):
        return self.value


@pytest.fixture
def quiet(monkeypatch):
    from automaton_commons.utils.diagnostics.Logger import Logger
    monkeypatch.setattr(Logger, "Log", classmethod(lambda cls, message, level: None))


@pytest.fixture
def stageSelect(quiet):
    return importlib.import_module("zzz_automaton.stage_select.StageSelect")


@pytest.fixture
def lib(monkeypatch, stageSelect):
    module = importlib.import_module("zzz_automaton.stage_select.LibStageSelect")
    calls = []
    monkeypatch.setattr(module, "Click", lambda position, delay=0, speed=0: calls.append(("click", position)))
    monkeypatch.setattr(module, "MouseWheel", lambda wheel, amount: calls.append(("wheel", wheel, amount)))
    monkeypatch.setattr(module, "MouseMove", lambda x, y, speed=0: None)
    monkeypatch.setattr(module, "Sleep", lambda ms: None)
    monkeypatch.setattr(module, "GetGameCenter", lambda: [0, 0])

    class Offsets:
        PRESET_COLUMN = FakeOffset(100)
        PRESET_ROW = FakeOffset(50)
        PRESET_X_START_POSITION = FakeOffset(700)
        PRESET_Y_START_POSITION = FakeOffset(300)

    monkeypatch.setattr(module, "Offset", Offsets)
    module.calls = calls
    return module


def test_SortBatteryRunsGroupsEqualRunsInFirstSeenOrder(stageSelect):
    runs = [100, 100, 80, 100, 60]
    assert stageSelect.StageSelect.SortBatteryRuns(runs) == [[100, 100, 100], [80], [60]]


def test_IsFarmingCompletedOnlyForAFinishedFarm(stageSelect):
    completed = stageSelect.StageSelect.IsFarmingCompleted
    assert completed(1) is True
    assert completed(2) is False
    assert completed(None) is False


def test_SelectTeamPresetScrollsPastTheVisibleRowsOnUltrawide(lib, monkeypatch):
    monkeypatch.setattr(lib, "IsUltrawide", lambda: True)
    assert lib.LibStageSelect.SelectTeamPreset(10) is True
    assert lib.calls == [("wheel", "WheelDown", 1), ("click", [700, 400])]


def test_SelectTeamPresetClicksWithoutScrollingOn169(lib, monkeypatch):
    monkeypatch.setattr(lib, "IsUltrawide", lambda: False)
    assert lib.LibStageSelect.SelectTeamPreset(2) is True
    assert lib.calls == [("click", [800, 300])]


def test_SelectTeamPresetRejectsAPresetPastTheGrid(lib, monkeypatch):
    monkeypatch.setattr(lib, "IsUltrawide", lambda: False)
    assert lib.LibStageSelect.SelectTeamPreset(21) is False
    assert lib.calls == []


def test_UnreadableStageRowAbortsWithALocalizedAlert(monkeypatch, quiet):
    module = importlib.import_module("zzz_automaton.ui_navigation.compendium_tabs.CompendiumStageSelect")
    monkeypatch.setattr(LocaleModule, "Lang_en", Lang_en)
    monkeypatch.setattr(Locale, "Lang", classmethod(lambda cls: "en"))
    monkeypatch.setattr(module, "BackToScreen", lambda pixels, *args: None)
    alerts = []
    monkeypatch.setattr(module.GuiBridge, "Alert", classmethod(lambda cls, message, title="": alerts.append((message, title))))

    with pytest.raises(RuntimeError, match="^Ctx: Couldn't confirm 'Sharp Fang' on screen after scrolling.$"):
        module.CompendiumStageSelect.ClickStageRow("Ctx", "Sharp Fang", False, [0, 0])
    assert alerts == [("Couldn't confirm 'Sharp Fang' on screen after scrolling.\nAborting instead of clicking blind.", "Stage Select")]


def test_TrainingTargetIsNotReselectedWithoutASavedTarget(monkeypatch, quiet):
    module = importlib.import_module("zzz_automaton.ui_navigation.compendium_tabs.TrainingTarget")
    monkeypatch.setattr(module.AccountSettings, "Read", staticmethod(lambda key, default="", account="": 0))
    monkeypatch.setattr(module.TrainingTarget, "RESELECT", True)
    disabled = []
    monkeypatch.setattr(module.TrainingTarget, "Disable", classmethod(lambda cls: disabled.append(True)))

    module.TrainingTarget.Toggle(True)
    assert disabled == []


AGENT_PROMOTION = 3
PROMOTION_CARDS = ["Armorer Drill", "Rupture Drill", "Attack Drill", "Stun Drill", "Anomaly Drill", "Support Drill",
                   "Defense Drill"]


class FakeRect:
    def __init__(self, x) -> None:
        self.x = x
        self.y = 994
        self.w = 200
        self.h = 40


@pytest.fixture
def carousel(lib, stageDB, monkeypatch):
    # The carousel shows five cards; `first` is the index of the leftmost one. cut=True leaves it cut off at the edge.
    view = {"first": 0, "cut": False}

    def Read(cls, x, y, w, h):
        blocks = []
        for slot, name in enumerate(PROMOTION_CARDS[view["first"]:view["first"] + 5]):
            text = name[2:] if (view["cut"] and (slot == 0)) else name
            blocks.append((lib.LibOCR.NormalizeName(text), FakeRect(100 + (slot * 300))))
        return blocks

    def Wheel(wheel, amount):
        lib.calls.append(("wheel", wheel, amount))
        step = -amount if (wheel == "WheelUp") else amount
        view["first"] = max(0, min(len(PROMOTION_CARDS) - 5, view["first"] + step))
        view["cut"] = False

    monkeypatch.setattr(lib.LibOCR, "ReadCardBlocks", classmethod(Read))
    monkeypatch.setattr(lib, "MouseWheel", Wheel)
    monkeypatch.setattr(lib.LibStageSelect, "CardListRect", classmethod(lambda cls: (0, 0, 1500, 60)))
    return view


def test_CarouselClicksAVisibleCardWithoutScrolling(lib, carousel):
    line = lib.LibStageSelect.FindCard(AGENT_PROMOTION, 3, "Attack")
    assert line.x == 700
    assert lib.calls == []


def test_CarouselScrollsUpOnceForACardCutOffAtTheStart(lib, carousel):
    carousel["cut"] = True
    line = lib.LibStageSelect.FindCard(AGENT_PROMOTION, 1, "Armorer")
    assert line.x == 100
    assert lib.calls == [("wheel", "WheelUp", 1)]


def test_CarouselScrollsDownOnlyAsFarAsTheTarget(lib, carousel):
    line = lib.LibStageSelect.FindCard(AGENT_PROMOTION, 7, "Defense")
    assert line.x == 1300
    assert lib.calls == [("wheel", "WheelDown", 2)]


def test_ATeamWithoutAPresetSlotStopsBeforeTheTeamList(stageSelect, monkeypatch):
    preset = SimpleNamespace(GetCharOrder=list, GetPresetPosition=lambda: None)
    monkeypatch.setattr(LocaleModule, "Lang_en", Lang_en)
    monkeypatch.setattr(Locale, "Lang", classmethod(lambda cls: "en"))
    monkeypatch.setattr(stageSelect.StageSelect, "IsExpectedTeam", classmethod(lambda cls, characters: False))
    with pytest.raises(RuntimeError, match="No team preset"):
        stageSelect.StageSelect.SelectTeam(preset)


@pytest.mark.parametrize(("isUnattended", "alerts"), [(True, 0), (False, 1)])
def test_AStageThatIsNotFoundOnlyAlertsWhenSomeoneIsThere(host, monkeypatch, isUnattended, alerts):
    module = importlib.import_module("zzz_automaton.ui_navigation.compendium_tabs.CompendiumStageSelect")
    shown = []
    monkeypatch.setattr(module, "BackToScreen", lambda *args: None)
    monkeypatch.setattr(module.GuiBridge, "Alert", lambda *args: shown.append(args))
    monkeypatch.setattr(module.RemoteRuns, "IsUnattended", lambda: isUnattended)
    with pytest.raises(RuntimeError, match="Some stage"):
        module.CompendiumStageSelect.AbortStageSelect("ClickOnStage", "stage_select.abort_row", "Some stage")
    assert len(shown) == alerts


def test_TheStageListIsOnlyReadOnceItStandsStill(monkeypatch, quiet):
    module = importlib.import_module("zzz_automaton.ui_navigation.compendium_tabs.StageListReader")
    # still for a moment, then easing out for longer than any fixed wait here used to be
    frames = [0] * 6 + list(range(10, 610, 10)) + [610] * 10
    shown = {"index": 0, "wheel": 0}

    def Capture(cls, x, top, bottom):
        frame = frames[min(shown["index"], len(frames) - 1)] if shown["wheel"] else 0
        shown["index"] += shown["wheel"]
        return [float(frame)] * 10

    monkeypatch.setattr(module.StageListShift, "Capture", classmethod(Capture))
    monkeypatch.setattr("automaton_commons.screen.navigation.ScrollShift.Sleep", lambda ms: None)
    monkeypatch.setattr(module, "MouseWheel", lambda wheel, amount: shown.update(wheel=1))
    box = SimpleNamespace(GetTopLeftCoords=lambda: (100, 100), GetBottomRightCoords=lambda: (500, 600))
    module.StageListReader.ScrollDown(SimpleNamespace(Get=lambda: box), 7)
    assert frames[min(shown["index"], len(frames) - 1)] == 610
