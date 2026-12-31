from types import SimpleNamespace

import pytest

from automaton_commons.libs.Ocr import OCR, Line, Rect, Result, Word
from automaton_commons.screen.capture import LibOCR
from automaton_commons.utils.diagnostics.Logger import Logger
from zzz_automaton.utils.battery import BatteryRefill
from zzz_automaton.utils.battery.BatteryCheck import BatteryCheck


@pytest.fixture(autouse=True)
def quiet(monkeypatch):
    monkeypatch.setattr(Logger, "Log", classmethod(lambda cls, message, level: None))


def HudBand(monkeypatch, read):
    area = SimpleNamespace(GetTopLeftCoords=lambda: [1720, 65], GetBottomRightCoords=lambda: [3000, 130])
    monkeypatch.setattr(BatteryCheck, "BATTERY_AREA", SimpleNamespace(Get=lambda: area))
    monkeypatch.setattr(LibOCR, "GetGameClientOrigin", lambda: [0, 0])
    optionsSeen = []

    def FromRect(cls, x, y, w, h, options=None):
        optionsSeen.append(options)
        text = read(options)
        return Result([Line(text, [Word(text, Rect(x, y, w, h))])], text)

    monkeypatch.setattr(OCR, "FromRect", classmethod(FromRect))
    return optionsSeen


def test_BatteryIsReadAtTheHudSizeFirst(monkeypatch):
    optionsSeen = HudBand(monkeypatch, lambda options: "095/240 77 311")
    assert BatteryCheck.ReadBattery() == "95"
    assert optionsSeen == [{"scale": 1}]


def test_BatteryFallsBackToTheUsualSweep(monkeypatch):
    optionsSeen = HudBand(monkeypatch, lambda options: "" if (options["scale"] == 1) else "129/240 77 311")
    assert BatteryCheck.ReadBattery() == "129"
    assert optionsSeen == [{"scale": 1}, {"scale": 1.5}]


def test_TheBarAlsoReadsBackupChargeAndEtherBatteries(monkeypatch):
    HudBand(monkeypatch, lambda options: "095/240 77 311")
    assert BatteryCheck.ReadBatteryBar() == ("95", 77, 311)


def test_AnUnreadStockIsNone(monkeypatch):
    HudBand(monkeypatch, lambda options: "095/240")
    assert BatteryCheck.ReadBatteryBar() == ("95", None, None)


def test_APassThatDropsACountGivesWayToOneThatReadsAll(monkeypatch):
    HudBand(monkeypatch, lambda options: "055/240 321" if (options["scale"] == 1) else "055/240 79 321")
    assert BatteryCheck.ReadBatteryBar() == ("55", 79, 321)


@pytest.mark.parametrize(("text", "bar"), [
    ("0731240 5 24", ("73", 5, 24)), ("0731240 24", ("73", None, None)), ("225 1240 2 24", ("225", 2, 24)),
    ("231/240 1 240", ("231", 1, 240)), ("136/240 77 311", ("136", 77, 311)),
])
def test_ASlashReadAsAOneStillSplitsTheFraction(monkeypatch, text, bar):
    HudBand(monkeypatch, lambda options: text)
    assert BatteryCheck.ReadBatteryBar() == bar


@pytest.mark.parametrize(("asks", "restores", "result"), [
    (0, 0, 0), (1, 1, BatteryRefill.RESTORED), (BatteryCheck.MAX_RESTORES, BatteryCheck.MAX_RESTORES, BatteryRefill.RESTORED),
    (99, BatteryCheck.MAX_RESTORES, BatteryRefill.CANCELLED),
])
def test_ARunRestoresNoMoreThanTheMaximum(monkeypatch, asks, restores, result):
    done = []

    def Restore():
        done.append(1)
        return BatteryRefill.RESTORED

    monkeypatch.setattr(BatteryCheck, "IsRestoreDialogShown", classmethod(lambda cls: len(done) < asks))
    monkeypatch.setattr(BatteryRefill, "Restore", Restore)
    monkeypatch.setattr(BatteryRefill, "Cancel", lambda reason: BatteryRefill.CANCELLED)
    assert BatteryCheck.ResolveRestore(lambda: None) == result
    assert len(done) == restores
