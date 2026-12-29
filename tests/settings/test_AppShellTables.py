"""The ZZZ stage tables, launch options, manifest and energy math the app shell builds its payloads from."""

import pytest

from automaton_commons.gui import ConfigPayloadCore
from automaton_gui.runtime.Energy import SPLIT_EVEN, SPLIT_FILL, RoundEnergy, SplitEnergy
from zzz_automaton.gui.MacroMenu import MacroMenu
from zzz_automaton.types import StageDatabase as StageDatabaseModule
from zzz_automaton.types.LaunchOption import LaunchOption
from zzz_automaton.types.StageDatabase import StageDatabase
from zzz_automaton.types.StageTypeDatabase import StageType, StageTypeDatabase
from zzz_automaton.utils.battery.Burnout import Burnout


@pytest.fixture
def burnoutOn14And15(monkeypatch):
    monkeypatch.setattr(Burnout, "LiveStages", staticmethod(lambda: {14, 15}))


def test_LaunchOptionsResolveOnlyKeys():
    assert LaunchOption.Resolve("outposts") == LaunchOption.OUTPOST
    assert LaunchOption.Resolve("launch_menu") == LaunchOption.LAUNCH_GUI
    assert LaunchOption.Resolve("7") == ""
    assert LaunchOption.Resolve("unknown") == ""


def test_LaunchOptionTablesFollowTheMenuOrder():
    assert [pair[0] for pair in LaunchOption.Choices()] == list(LaunchOption.BUTTONS)
    assert next(iter(LaunchOption.BUTTONS)) == LaunchOption.LAUNCH
    assert [key for key in LaunchOption.BUTTONS if LaunchOption.NeedsStage(key)] == [
        LaunchOption.DAILIES_ENERGY, LaunchOption.EVERYTHING]


def test_TheManagerIsNotOfferedTheModeThatAsksForAccounts():
    assert LaunchOption.EVERYTHING_ALL in LaunchOption.BUTTONS
    assert LaunchOption.EVERYTHING_ALL not in [mode["key"] for mode in LaunchOption.ManifestJson()]


def test_ManifestTablesListTheLaunchModesAndMacros():
    assert LaunchOption.ManifestJson()[0] == {"key": "open_game", "label": "Open the game",
                                              "needs_stage": False, "ends_in_game": True}
    farm = next(macro for macro in MacroMenu.ManifestJson() if macro["id"] == "farm_mats")
    assert farm == {"id": "farm_mats", "label": "Farm Mats", "section": "Individual macros",
                    "needs_gui": True, "stage_picker": "combat"}


def test_ExpertChallengeListsBurnoutStagesFirstNewestFirst(stageDB, burnoutOn14And15):
    names = stageDB.GetAllNamesByTypeID(StageType.EXPERT_CHALLENGE)

    assert names[:3] == ["[Burnout] Airspace Sentinel", "[Burnout] Sacrifice - Covenant Guardian", "Rewritten - Blasphemer"]
    assert stageDB.GetByNameAndType(names[0], StageType.EXPERT_CHALLENGE).id == 15


def test_StageLookups(stageDB, burnoutOn14And15):
    assert stageDB.CountByTypeID(StageType.AREA_PATROL) == 16
    assert stageDB.GetOcrNameByID(StageType.BASIC_MATERIAL, 1) == "Investigation"
    assert stageDB.GetImageByIDs(StageType.NOTORIOUS_HUNT, 4) == "NotoH-004"
    assert stageDB.GetNotFound().type.id == -1
    assert stageDB.GetMaxUnitsPerRun(StageType.EXPERT_CHALLENGE, 14) == 2


def test_StageTablesCarryTheEnergyNumbers(stageDB, burnoutOn14And15, monkeypatch):
    monkeypatch.setattr(ConfigPayloadCore, "StageTypeDatabase", StageTypeDatabase)
    monkeypatch.setattr(ConfigPayloadCore, "StageDatabase", StageDatabase)
    monkeypatch.setattr(ConfigPayloadCore, "StageIcon", lambda image: "")
    monkeypatch.setattr(StageDatabaseModule.State, "GetInstance", classmethod(lambda cls: _FakeState()))

    tables = ConfigPayloadCore.StageTablesJson()

    assert sorted(entry["id"] for entry in tables["types"]) == list(range(1, 8))
    hunt = next(entry for entry in tables["types"] if (entry["id"] == StageType.NOTORIOUS_HUNT))
    assert (hunt["unit"], hunt["minAmount"], hunt["maxAmount"], hunt["bonusMode"]) == ("count", 1, 9, "hidden")
    burnout = tables["stages"][str(StageType.EXPERT_CHALLENGE)][0]
    assert (burnout["id"], burnout["maxUnits"]) == (15, 2)


def test_PresetPickerOffersOnlyTheTypesThePresetRunFarms(stageDB, monkeypatch):
    monkeypatch.setattr(ConfigPayloadCore, "StageTypeDatabase", StageTypeDatabase)
    monkeypatch.setattr(ConfigPayloadCore, "StageDatabase", StageDatabase)
    monkeypatch.setattr(ConfigPayloadCore, "StageIcon", lambda image: "")
    monkeypatch.setattr(StageDatabaseModule.State, "GetInstance", classmethod(lambda cls: _FakeState()))

    tables = ConfigPayloadCore.StageTablesJson()

    blocked = sorted(entry["id"] for entry in tables["types"] if (not entry["presetAllowed"]))
    assert blocked == [StageType.NOTORIOUS_HUNT, StageType.EXPERT_CHALLENGE]


class _FakeState:
    @staticmethod
    def GetNotoriousRuns():
        return 3

    @staticmethod
    def GetBattery():
        return 0


@pytest.mark.parametrize("typeID", [StageType.AREA_PATROL, StageType.BASIC_MATERIAL, StageType.EXPERT_CHALLENGE])
@pytest.mark.parametrize("amount", [0, 19, 60, 75, 161, 240, 10000])
@pytest.mark.parametrize("bonus", [0, 60, 80])
def test_RoundEnergyAgreesWithThePicker(stageDB, typeID, amount, bonus):
    step = stageDB.GetEnergyStepByType(typeID)
    maxAmount = stageDB.GetEnergyRange(typeID)[1]

    assert stageDB.RoundEnergy(amount, typeID, bonus) == RoundEnergy(
        amount, step, maxAmount, bonus, stageDB.BonusStep(typeID))


@pytest.mark.parametrize("total", [0, 20, 60, 100, 160, 180, 240, 1000])
@pytest.mark.parametrize("split", [SPLIT_EVEN, SPLIT_FILL])
def test_SplitEnergyAgreesWithThePicker(stageDB, monkeypatch, total, split):
    monkeypatch.setattr(StageDatabase, "RunSplit", split)
    typeID = StageType.AGENT_SKILL

    assert stageDB.SplitEnergy(total, typeID) == SplitEnergy(
        total, stageDB.GetEnergyStepByType(typeID), stageDB.UnitsPerRun(typeID), split)


# Hand-computed from the game's rules: Area Patrol costs 60 per run and bonuses land on 40s, Expert Challenge
# costs 40 with bonuses on 20s, everything else 20 and 20; the amount is capped under 10000.
@pytest.mark.parametrize("typeID, amount, bonus, expected", [
    (StageType.AREA_PATROL, 19, 0, 60),
    (StageType.AREA_PATROL, 75, 0, 60),
    (StageType.AREA_PATROL, 161, 0, 120),
    (StageType.AREA_PATROL, 240, 0, 240),
    (StageType.AREA_PATROL, 10000, 0, 9960),
    (StageType.AREA_PATROL, 161, 60, 140),
    (StageType.AREA_PATROL, 240, 60, 220),
    (StageType.AREA_PATROL, 0, 60, 0),
    (StageType.AREA_PATROL, 19, 60, 0),
    (StageType.BASIC_MATERIAL, 19, 0, 20),
    (StageType.BASIC_MATERIAL, 75, 0, 60),
    (StageType.BASIC_MATERIAL, 161, 0, 160),
    (StageType.BASIC_MATERIAL, 10000, 0, 9980),
    (StageType.BASIC_MATERIAL, 161, 80, 160),
    (StageType.BASIC_MATERIAL, 75, 60, 60),
    (StageType.EXPERT_CHALLENGE, 75, 0, 40),
    (StageType.EXPERT_CHALLENGE, 161, 0, 160),
    (StageType.EXPERT_CHALLENGE, 10000, 0, 9960),
    (StageType.EXPERT_CHALLENGE, 161, 80, 160),
    (StageType.EXPERT_CHALLENGE, 75, 60, 60),
])
def test_RoundEnergyKnownAmounts(stageDB, typeID, amount, bonus, expected):
    step = stageDB.GetEnergyStepByType(typeID)
    maxAmount = stageDB.GetEnergyRange(typeID)[1]

    assert stageDB.RoundEnergy(amount, typeID, bonus) == expected
    assert RoundEnergy(amount, step, maxAmount, bonus, stageDB.BonusStep(typeID)) == expected


# Agent Skill: 20 per card, up to five cards (100) per run.
@pytest.mark.parametrize("total, even, fill", [
    (0, [], []),
    (20, [20], [20]),
    (60, [60], [60]),
    (100, [100], [100]),
    (160, [80, 80], [100, 60]),
    (180, [100, 80], [100, 80]),
    (240, [80, 80, 80], [100, 100, 40]),
    (1000, [100] * 10, [100] * 10),
])
def test_SplitEnergyKnownTotals(stageDB, monkeypatch, total, even, fill):
    typeID = StageType.AGENT_SKILL
    step = stageDB.GetEnergyStepByType(typeID)
    for split, expected in ((SPLIT_EVEN, even), (SPLIT_FILL, fill)):
        monkeypatch.setattr(StageDatabase, "RunSplit", split)
        assert stageDB.SplitEnergy(total, typeID) == expected
        assert SplitEnergy(total, step, 5, split) == expected
