import pytest

from automaton_commons.screen.capture.LibOCR import LibOCR
from automaton_commons.utils.diagnostics.Logger import Logger
from zzz_automaton.types.StageTypeDatabase import StageType
from zzz_automaton.ui_navigation import Outposts as OutpostsModule
from zzz_automaton.ui_navigation.Outposts import Outposts
from zzz_automaton.utils.battery.Burnout import Burnout


@pytest.fixture
def readName(stageDB, monkeypatch):
    """Makes the commission name OCR read the given text."""
    monkeypatch.setattr(Logger, "Log", classmethod(lambda cls, message, level: None))
    monkeypatch.setattr(Burnout, "LiveStages", staticmethod(lambda: {17}))
    monkeypatch.setattr(LibOCR, "NameStripTexts", [])
    monkeypatch.setattr(Outposts.Commission.NAME, "GetCoords", lambda: [896, 459])
    monkeypatch.setattr(OutpostsModule, "GetGameClientSize", lambda: [3440, 1440])
    monkeypatch.setattr(OutpostsModule, "GetGameClientOrigin", lambda: [0, 0])

    def Read(text):
        monkeypatch.setattr(LibOCR, "ReadText", staticmethod(lambda x, y, w, h, scales=None: text))
    return Read


def test_OcrNameFindsABurnoutStageTheFullNameMisses(readName):
    readName("'Rewritten - Blasohemer")
    stage = Outposts.DetectEnemy()
    assert (stage.type.id, stage.id) == (StageType.EXPERT_CHALLENGE, 17)


def test_OcrNameIgnoresTheRestOfTheName(readName):
    readName("Rewritten - Someone Else")
    stage = Outposts.DetectEnemy()
    assert (stage.type.id, stage.id) == (StageType.EXPERT_CHALLENGE, 17)


def test_TypoInTheOcrNameFallsBackToTheFullName(readName):
    readName("Newborn Dead End Butchar")
    stage = Outposts.DetectEnemy()
    assert (stage.type.id, stage.id) == (StageType.NOTORIOUS_HUNT, 1)


def test_UnknownNameIsNoMatch(readName):
    readName("Somebody Nobody Knows")
    assert Outposts.DetectEnemy() is False


def test_EveryEnemyIsFoundByItsOcrNameAlone(readName, stageDB, monkeypatch):
    monkeypatch.setattr(LibOCR, "BestNameMatch", classmethod(lambda cls, text, names: ""))
    for sType in Outposts.ENEMY_TYPES:
        for stageID, stage in stageDB.GetByTypeID(sType).items():
            readName(stage.name)
            found = Outposts.DetectEnemy()
            assert (found.type.id, found.id) == (sType, stageID), stage.name
