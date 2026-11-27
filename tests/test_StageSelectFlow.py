import importlib

import pytest

from automaton_commons.i18n import Locale as LocaleModule
from automaton_commons.i18n.Locale import Locale
from zzz_automaton.i18n.Lang_en import Lang_en
from zzz_automaton.screen import Offset


class FakeOffset:
    def __init__(self, value) -> None:
        self.value = value

    def Get(self):
        return self.value

    def GetY(self):
        return self.value


@pytest.fixture
def quiet(monkeypatch):
    from automaton_commons.utils.Logger import Logger
    monkeypatch.setattr(Logger, "Log", classmethod(lambda cls, message, level: None))


@pytest.fixture
def stageSelect(monkeypatch, quiet):
    # The class body reads Offset.CARD_SCREEN_RATIO, which asks the game window for its ratio.
    monkeypatch.setattr(Offset, "IsUltrawide", lambda: True)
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
    monkeypatch.setattr(module.StageListReader, "LocateStageListLine", classmethod(lambda cls, name, area: False))
    monkeypatch.setattr(module, "BackToScreen", lambda pixels, *args: None)
    alerts = []
    monkeypatch.setattr(module.GuiBridge, "Alert", classmethod(lambda cls, message, title="": alerts.append((message, title))))

    with pytest.raises(RuntimeError, match="^Ctx: Couldn't confirm 'Sharp Fang' on screen after scrolling.$"):
        module.CompendiumStageSelect.ClickStageRow("Ctx", "Sharp Fang", None, [0, 0])
    assert alerts == [("Couldn't confirm 'Sharp Fang' on screen after scrolling.\nAborting instead of clicking blind.", "Stage Select")]


def test_TrainingTargetIsNotReselectedWithoutASavedTarget(monkeypatch, quiet):
    module = importlib.import_module("zzz_automaton.ui_navigation.compendium_tabs.TrainingTarget")
    monkeypatch.setattr(module.AccountSettings, "Read", staticmethod(lambda key, default="", account="": 0))
    monkeypatch.setattr(module.TrainingTarget, "RESELECT", True)
    disabled = []
    monkeypatch.setattr(module.TrainingTarget, "Disable", classmethod(lambda cls: disabled.append(True)))

    module.TrainingTarget.Toggle(True)
    assert disabled == []
