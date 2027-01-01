"""The restore dialog has three slots, or two centred ones once the Backup Battery Charge is gone."""

import numpy as np
import pytest

from zzz_automaton.types.State import State
from zzz_automaton.utils.battery import BatteryRefill
from zzz_automaton.utils.battery.BatteryCheck import BatteryCheck
from zzz_automaton.utils.battery.RefillPlan import RefillBudget

GREEN = 0x00CC0D
MAGENTA = 0xE900FF
ORANGE = 0xFFB500
# What the game draws, measured on captures at 16:9: (x, y, colour)
CONFIRM = {1080: (1002, 766, GREEN), 1440: (1336, 1021, GREEN)}
THREE_SLOTS = {
    1080: [(812, 532, 0xFFB900), (812, 560, MAGENTA), (812, 618, 0xFFFFFF), (959, 560, MAGENTA), (1100, 560, ORANGE)],
    1440: [(1081, 709, 0xFFB900), (1081, 747, MAGENTA), (1081, 824, 0xFFFFFF), (1278, 747, MAGENTA), (1466, 747, ORANGE)],
}
TWO_SLOTS = {
    1080: [(889, 560, MAGENTA), (1030, 560, ORANGE)],
    1440: [(1185, 747, MAGENTA), (1373, 747, ORANGE)],
}
SIZES = [(1920, 1080), (2560, 1080), (2560, 1440), (3440, 1440)]
CENTER_SHIFT = {1920: 0, 2560: 320, 3440: 440}
QUICK_USE = {"title": "Ether Battery x 310", "quantity": "Quantity 1"}


def Dialog(size, marks):
    width, height = size
    shift = 0 if (size == (2560, 1440)) else CENTER_SHIFT[width]
    pixels = np.zeros((height, width, 4), dtype=np.uint8)
    for x, y, colour in marks:
        bgr = (colour & 0xFF, (colour >> 8) & 0xFF, colour >> 16)
        pixels[(y - 2):(y + 3), (x + shift - 2):(x + shift + 3), :3] = bgr
    return pixels


@pytest.mark.parametrize("size", SIZES)
@pytest.mark.parametrize(("slots", "missing"), [(THREE_SLOTS, False), (TWO_SLOTS, True)])
def test_TheDialogIsSeenWithAndWithoutBackupCharge(gameScreen, size, slots, missing):
    gameScreen(Dialog(size, [CONFIRM[size[1]], *slots[size[1]]]))
    assert BatteryCheck.IsRestoreDialogShown()
    assert BatteryRefill.IsBbcSlotMissing() is missing


@pytest.mark.parametrize("size", SIZES)
def test_AnotherDialogWithTheSameConfirmIsNotARestore(gameScreen, size):
    gameScreen(Dialog(size, [CONFIRM[size[1]]]))
    assert not BatteryCheck.IsRestoreDialogShown()


def test_TheSlotsWithoutTheDialogsConfirmAreNotARestore(gameScreen):
    gameScreen(Dialog((1920, 1080), TWO_SLOTS[1080]))
    assert not BatteryCheck.IsRestoreDialogShown()


@pytest.fixture
def twoSlots(gameScreen, monkeypatch):
    """The dialog without Backup Battery Charge: a slot answers only to a click on its own place."""
    gameScreen(Dialog((3440, 1440), [CONFIRM[1440], *TWO_SLOTS[1440]]))
    clicks = []
    shown = {"subtitle": "Use to restore 60 Battery Charge"}
    texts = {
        BatteryRefill.EB_OWNED_NO_BBC: lambda: "310",
        BatteryRefill.SUBTITLE: lambda: shown["subtitle"],
        BatteryRefill.QUICK_USE_TITLE: lambda: QUICK_USE["title"],
        BatteryRefill.QUANTITY: lambda: QUICK_USE["quantity"],
    }
    monkeypatch.setattr(BatteryRefill, "ReadText", lambda area, pattern="", language="": texts[area]())
    monkeypatch.setattr(BatteryRefill, "Click", lambda target, delay=0: clicks.append(target))
    monkeypatch.setattr(BatteryRefill, "ClickWhile", lambda target, whileShown, **options: clicks.append(target))
    monkeypatch.setattr(BatteryRefill, "Sleep", lambda ms: None)
    monkeypatch.setattr(BatteryRefill.QUICK_USE_CLOSE, "Wait", lambda timeout=50, variation=0, log=True: True)
    return clicks, shown


@pytest.mark.parametrize("bbcLeft", [0, 5])
def test_EtherBatteriesAreSpentWhenTheBackupChargeIsGone(twoSlots, bbcLeft):
    clicks, _shown = twoSlots
    budget = RefillBudget(bbcLeft, 9)
    State.GetInstance().SetRefillBudget(budget)
    assert BatteryCheck.CheckRestoreBatteryScreen() == BatteryRefill.RESTORED
    assert clicks[0] is BatteryRefill.EB_SLOT_NO_BBC
    assert (budget.bbc, budget.eb) == (bbcLeft, 8)


def test_ABudgetOfBackupChargeAloneIsCancelled(twoSlots):
    clicks, _shown = twoSlots
    State.GetInstance().SetRefillBudget(RefillBudget(5, 0))
    assert BatteryCheck.CheckRestoreBatteryScreen() == BatteryRefill.CANCELLED
    assert clicks == [BatteryRefill.RESTORE_CANCEL]


def test_PolychromesAreNeverConfirmedWithTwoSlots(twoSlots):
    clicks, shown = twoSlots
    shown["subtitle"] = "Spend 30 Polychromes to restore 60 Battery Charge."
    budget = RefillBudget(0, 9)
    State.GetInstance().SetRefillBudget(budget)
    assert BatteryCheck.CheckRestoreBatteryScreen() == BatteryRefill.CANCELLED
    assert BatteryRefill.RESTORE_CONFIRM not in clicks
    assert budget.eb == 9


def test_TheBackupChargeRunningOutMidRestoreGoesOnWithEtherBatteries(gameScreen, twoSlots, monkeypatch):
    # 9 BBC were not enough for a 40 run: the game asked again with the slot gone and the run stopped there
    clicks, _shown = twoSlots
    three = Dialog((3440, 1440), [CONFIRM[1440], *THREE_SLOTS[1440]])
    two = Dialog((3440, 1440), [CONFIRM[1440], *TWO_SLOTS[1440]])
    closed = Dialog((3440, 1440), [])
    screens = iter([two, closed])
    spent = []
    quickUse = {"bbc": ("Backup Battery Charge x 9", "Quantity 9"), "eb": ("Ether Battery x 310", "Quantity 1")}
    subtitles = {"bbc": "Extract Backup Battery Charge", "eb": "Use to restore 60 Battery Charge"}

    def ReadText(area, pattern="", language=""):
        selected = "bbc" if (clicks and (BatteryRefill.EB_SLOT_NO_BBC not in clicks)) else "eb"
        return {
            BatteryRefill.BBC_OWNED: "9", BatteryRefill.EB_OWNED: "310", BatteryRefill.EB_OWNED_NO_BBC: "310",
            BatteryRefill.SUBTITLE: subtitles[selected],
            BatteryRefill.QUICK_USE_TITLE: quickUse[selected][0], BatteryRefill.QUANTITY: quickUse[selected][1],
        }[area]

    def ClickNext():
        spent.append(repr(budget))
        gameScreen(next(screens))

    monkeypatch.setattr(BatteryRefill, "ReadText", ReadText)
    gameScreen(three)
    budget = RefillBudget(9, 9)
    State.GetInstance().SetRefillBudget(budget)
    assert BatteryCheck.ResolveRestore(ClickNext) == BatteryRefill.RESTORED
    assert spent == ["RefillBudget(bbc=0, eb=9)", "RefillBudget(bbc=0, eb=8)"]
