"""The ZZZ stage tables, launch options, manifest and energy math the app shell builds its payloads from."""

import pytest

from automaton_commons.gui import ConfigPayloadCore
from automaton_commons.utils import AppVersion, FileHelper, Manifest
from automaton_gui.Energy import SPLIT_EVEN, SPLIT_FILL, RoundEnergy, SplitEnergy
from zzz_automaton import Constants
from zzz_automaton.gui.MacroMenu import MacroMenu
from zzz_automaton.types import StageDatabase as StageDatabaseModule
from zzz_automaton.types.LaunchOption import LaunchOption
from zzz_automaton.types.StageDatabase import StageDatabase
from zzz_automaton.types.StageTypeDatabase import StageType, StageTypeDatabase


def test_LaunchOptionsResolveByKeyOrNumber():
    assert LaunchOption.Resolve("outposts") == LaunchOption.OUTPOST
    assert LaunchOption.Resolve("7") == LaunchOption.EVERYTHING
    assert LaunchOption.Resolve("unknown") == "unknown"


def test_LaunchOptionTablesFollowTheMenuOrder():
    assert LaunchOption.Max() == LaunchOption.EVERYTHING
    assert LaunchOption.Get(1) == LaunchOption.LAUNCH
    assert [pair[0] for pair in LaunchOption.Choices()] == list(range(1, 8))
    assert [id_ for id_ in LaunchOption.BUTTONS if LaunchOption.NeedsStage(id_)] == [
        LaunchOption.PRESET_AUTO, LaunchOption.EVERYTHING]


def test_ManifestListsModesMacrosAndLocks(monkeypatch):
    monkeypatch.setattr(FileHelper, "App", Constants.App)
    monkeypatch.setattr(AppVersion.AppVersion, "Get", classmethod(lambda cls: "3.3.62"))
    monkeypatch.setattr(AppVersion.AppVersion, "Commons", classmethod(lambda cls: "1.91"))

    class FakeLock:
        @staticmethod
        def CatalogJson():
            return [{"id": "Dailies"}]

    built = Manifest.Manifest.Build(LaunchOption, MacroMenu, FakeLock)

    assert list(built) == ["manifest_version", "app", "app_version", "commons_version", "launch_modes", "macros", "locks"]
    assert built["launch_modes"][0] == {"key": "open_game", "id": 1, "label": "Open the game",
                                        "needs_stage": False, "ends_in_game": True}
    farm = next(macro for macro in built["macros"] if macro["id"] == "farm_mats")
    assert farm == {"id": "farm_mats", "label": "Farm Mats", "section": "Individual macros",
                    "needs_gui": True, "stage_picker": "combat"}
    assert built["locks"] == [{"id": "Dailies"}]


def test_ExpertChallengeListsBurnoutStagesFirstNewestFirst(stageDB):
    names = stageDB.GetAllNamesByTypeID(StageType.EXPERT_CHALLENGE)

    assert names[:3] == ["[Burnout] Airspace Sentinel", "[Burnout] Sacrifice - Covenant Guardian", "Conqueror"]
    assert stageDB.GetByNameAndType(names[0], StageType.EXPERT_CHALLENGE).id == 15


def test_StageLookups(stageDB):
    assert stageDB.CountByTypeID(StageType.AREA_PATROL) == 15
    assert stageDB.GetOcrNameByID(StageType.BASIC_MATERIAL, 1) == "Investigation"
    assert stageDB.GetImageByIDs(StageType.NOTORIOUS_HUNT, 4) == "NotoH-004"
    assert stageDB.GetNotFound().type.id == -1
    assert stageDB.GetMaxUnitsPerRun(StageType.EXPERT_CHALLENGE, 14) == 2


def test_StageTablesCarryTheEnergyNumbers(stageDB, monkeypatch):
    monkeypatch.setattr(ConfigPayloadCore, "StageTypeDatabase", StageTypeDatabase)
    monkeypatch.setattr(ConfigPayloadCore, "StageDatabase", StageDatabase)
    monkeypatch.setattr(ConfigPayloadCore, "StageIcon", lambda image: "")
    monkeypatch.setattr(StageDatabaseModule.State, "GetInstance", classmethod(lambda cls: _FakeState()))

    tables = ConfigPayloadCore.StageTablesJson()

    assert [entry["id"] for entry in tables["types"]] == list(range(1, 8))
    hunt = tables["types"][StageType.NOTORIOUS_HUNT - 1]
    assert (hunt["unit"], hunt["minAmount"], hunt["maxAmount"], hunt["bonusMode"]) == ("count", 1, 9, "hidden")
    burnout = tables["stages"][str(StageType.EXPERT_CHALLENGE)][0]
    assert (burnout["id"], burnout["maxUnits"]) == (15, 2)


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
