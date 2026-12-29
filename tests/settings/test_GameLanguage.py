import pytest

from automaton_commons.i18n.Locale import Locale
from automaton_commons.screen.capture.LibOCR import LibOCR
from automaton_commons.types import StageDatabaseCore
from automaton_commons.utils.config.SettingsCache import SettingsCache
from zzz_automaton.battle.PostBattle import PostBattle
from zzz_automaton.hollow_zero.HollowZeroSquad import HollowZeroSquad
from zzz_automaton.i18n.GameNames import GameNames
from zzz_automaton.i18n.GameNames_de import GameNames_de
from zzz_automaton.stage_select.StageSelect import StageSelect
from zzz_automaton.types.AgentDatabase import AgentDatabase
from zzz_automaton.types.StageDatabase import StageDatabase
from zzz_automaton.types.StageTypeDatabase import StageType, StageTypeDatabase
from zzz_automaton.ui_navigation.Outposts import Outposts
from zzz_automaton.utils.battery import BatteryRefill

# the errand sentences of the German game, whole
ERRANDS = {
    "coffee": ["Probiere einmal den Kaffee.", "Probiere 1-mal Kaffee."],
    "howl": ["Geh zum Kiosk und probier dein Glück mit einem Rubbellos."],
    "mrroar": ["Hol dir ein Rubbellos, Orakel oder Überraschungsbox."],
    "video": ["Öffne die Videothek fürs Tagesgeschäft."],
    "ashuo": ["Deute ein Orakel oder verwende ein Rubbellos."],
    "temple": ["Stelle einmal ein beliebiges Produkt im Suibian-Tempel her."],
}


@pytest.fixture
def germanGame(monkeypatch):
    monkeypatch.setattr(Locale, "GameLang", classmethod(lambda cls: "de"))
    monkeypatch.setattr(StageDatabaseCore, "StageTypeDatabase", StageTypeDatabase)


def _Stages():
    stageDB = StageDatabase.GetInstance()
    return [(typeID, stage) for typeID in GameNames_de.STAGES for stage in stageDB.GetByTypeID(typeID).values()]


def test_TextsAndNamesFollowTheGame(germanGame):
    assert Locale.GameText("screen.dismantle") == "Zerlegen"
    assert Locale.OcrLanguage() == "de-DE"
    assert StageTypeDatabase.GetInstance().GetNameByID(StageType.AREA_PATROL) == "Gebietspatrouille"
    assert StageDatabase.GetInstance().GetNameByID(StageType.AREA_PATROL, 2) == "Faust und Waffe"
    assert StageDatabase.GetInstance().GetNotFound().id == -1


def test_TheNamesChangeWithTheSetting(monkeypatch):
    monkeypatch.setattr(StageDatabaseCore, "StageTypeDatabase", StageTypeDatabase)
    names = []
    for language in ("en", "de", "en"):
        monkeypatch.setattr(Locale, "GameLang", classmethod(lambda cls, language=language: language))
        names.append(StageDatabase.GetInstance().GetNameByID(StageType.BASIC_MATERIAL, 3))
    assert names == ["Bounty Specialization", "Spezialisierung: Kopfgeld", "Bounty Specialization"]


def test_EveryGermanNameBelongsToAStage(stageDB):
    for typeID, stages in GameNames_de.STAGES.items():
        assert set(stages) <= set(stageDB.GetByTypeID(typeID))
    assert set(GameNames_de.STAGE_TYPES) == {entry.id for entry in StageTypeDatabase.GetInstance().GetAll()}
    assert set(GameNames_de.AGENTS) <= {agent.id for agent in AgentDatabase.AGENTS}


def test_AStageIsNeverTakenForAnother(germanGame):
    for typeID, stage in _Stages():
        assert LibOCR.NormalizeName(stage.ocrName) in LibOCR.NormalizeName(stage.name)
        others = [other.name for otherType, other in _Stages() if (otherType == typeID) and (other is not stage)]
        for name in others:
            assert LibOCR.NormalizeName(stage.ocrName) not in LibOCR.NormalizeName(name)
            assert not LibOCR.NameMatches(name, stage.ocrName), f"{stage.ocrName} takes {name}"


def test_AnOutpostEnemyIsFoundByItsGermanName(germanGame):
    for typeID, stage in _Stages():
        if typeID in Outposts.ENEMY_TYPES:
            assert Outposts._MatchByOcrName(stage.name) is stage


def test_ReadingsFromTheGermanGameMatch(germanGame):
    stageDB = StageDatabase.GetInstance()
    readings = {
        (1, 15): "Flinkrijcken und Reißklaue",
        (1, 5): "Verrijckter und Mitläufer",
        (6, 1): "Neugeborener Sackgassen-Schläc",
        (7, 2): "Hauptijbeltäter - Gesuchter Kämpf",
        (7, 10): "Miasmaverwijster - Avarus",
    }
    for (typeID, stageID), text in readings.items():
        assert LibOCR.NormalizeName(stageDB.GetOcrNameByID(typeID, stageID)) in LibOCR.NormalizeName(text)


def test_UmlautsMatchWithAndWithoutDots():
    assert LibOCR.NormalizeName("Blütjäger Schweiß") == LibOCR.NormalizeName("Blutjager Schweiss") == "blutjagerschweiss"


def test_EveryAgentIsFoundByItsGermanName(germanGame):
    for agent in AgentDatabase.AGENTS:
        assert HollowZeroSquad.MatchAgent(agent.gameName) is agent


@pytest.mark.parametrize("area, errands", [
    ("sixthstreet", ["coffee", "howl", "video"]),
    ("waifei", ["coffee", "ashuo", "video", "temple"]),
    ("roscaelifer", ["coffee", "mrroar", "video"]),
])
def test_EachErrandIsFoundInItsOwnSentenceOnly(germanGame, area, errands):
    for errand in errands:
        word = Locale.GameText(f"{area}.{errand}")
        found = [name for name in errands if any((word in sentence) for sentence in ERRANDS[name])]
        assert found == [errand]


def test_TheRefillTellsTheGermanItemsApart(germanGame):
    subtitles = {
        "bbc": "Gleiche Menge an Reserve-Batterieladung nehmen",
        "eb": "Gewährt nach der Verwendung 60 Pkt. Batterieladung.",
    }
    titles = {"bbc": "Reserve-Batterieladung x 120", "eb": "Ätherbatterie x 3"}
    for words, texts in ((BatteryRefill.SUBTITLE_WORDS, subtitles), (BatteryRefill.TITLE_WORDS, titles)):
        for item, textId in words.items():
            assert [name for name, text in texts.items() if BatteryRefill.Holds(text, textId)] == [item]
    assert BatteryRefill.Holds("Benutze Polychrom x60", "ocr.polychrome")


@pytest.mark.parametrize(("language", "names"), [("en", ("Preset.CONFIG", "Preset.DEPLOY")),
                                                  ("de", ("Preset.CONFIG_DE", "Preset.DEPLOY_DE"))])
def test_ButtonLabelsFollowTheGameLanguage(monkeypatch, language, names):
    monkeypatch.setattr(Locale, "GameLang", classmethod(lambda cls: language))
    assert (StageSelect.Preset.Config()._name, StageSelect.Preset.Deploy()._name) == names


@pytest.mark.parametrize(("language", "suffix"), [("en", ""), ("de", "_DE")])
def test_TheResultScreensFollowTheGameLanguage(monkeypatch, language, suffix):
    monkeypatch.setattr(Locale, "GameLang", classmethod(lambda cls: language))
    names = [PostBattle.ResultScreen()._name, PostBattle.BattleTrialResult()._name]
    assert names == ["PostBattle.RESULT_SCREEN" + suffix, "PostBattle.BATTLE_TRIAL_RESULT" + suffix]


def test_AnUnknownLanguageReadsEnglishNames(monkeypatch):
    monkeypatch.setattr(Locale, "GameLang", classmethod(lambda cls: "en"))
    assert GameNames.StageType(StageType.AREA_PATROL, "Area Patrol") == "Area Patrol"
    assert GameNames.Stage(StageType.AREA_PATROL, 1) is None
    SettingsCache.Invalidate()
