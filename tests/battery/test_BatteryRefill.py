import pytest

from automaton_commons.utils.diagnostics.Logger import Logger
from zzz_automaton.types.State import State
from zzz_automaton.utils.battery import BatteryRefill
from zzz_automaton.utils.battery.RefillPlan import RefillBudget


class FakeScreen:
    """The restore dialog and Quick Use as OCR text; clicks and keys are recorded."""

    def __init__(self, monkeypatch, subtitles, title, quantity, owned=("79", "323")):
        self.clicks = []
        self.keys = []
        self.selected = "bbc"
        self.quantity = quantity
        self.cancelsNeeded = 1
        texts = {
            BatteryRefill.BBC_OWNED: lambda: owned[0],
            BatteryRefill.EB_OWNED: lambda: owned[1],
            BatteryRefill.SUBTITLE: lambda: subtitles[self.selected],
            BatteryRefill.QUICK_USE_TITLE: lambda: title,
            BatteryRefill.QUANTITY: lambda: self.quantity,
        }
        monkeypatch.setattr(BatteryRefill, "IsBbcSlotMissing", lambda: False)
        monkeypatch.setattr(BatteryRefill, "ReadText", lambda area, pattern="", language="": texts[area]())
        monkeypatch.setattr(BatteryRefill, "Click", self.Click)
        monkeypatch.setattr(BatteryRefill, "ClickWhile", self.ClickWhile)
        monkeypatch.setattr(BatteryRefill, "SendKey", self.keys.append)
        monkeypatch.setattr(BatteryRefill, "Sleep", lambda ms: None)
        monkeypatch.setattr(BatteryRefill.QUICK_USE_CLOSE, "Wait", lambda timeout=50, variation=0, log=True: True)

    def Click(self, target, delay=0):
        self.clicks.append(target)
        if target is BatteryRefill.EB_SLOT:
            self.selected = "eb"
        if target is BatteryRefill.BBC_SLOT:
            self.selected = "bbc"

    def ClickWhile(self, target, whileShown, **options):
        assert whileShown is BatteryRefill.RESTORE_CONFIRM
        while self.clicks.count(BatteryRefill.RESTORE_CANCEL) < self.cancelsNeeded:
            self.Click(target)


SUBTITLES = {"bbc": "Extract Backup Battery Charge", "eb": "Use to restore 60 Battery Charge"}


@pytest.fixture(autouse=True)
def quiet(monkeypatch):
    monkeypatch.setattr(Logger, "Log", classmethod(lambda cls, message, level: None))


def Budget(bbc, eb):
    budget = RefillBudget(bbc, eb)
    State.GetInstance().SetRefillBudget(budget)
    return budget


def test_AnEmptyBudgetCancelsTheRestore(monkeypatch):
    screen = FakeScreen(monkeypatch, SUBTITLES, "Backup Battery Charge x 79", "Quantity 38")
    Budget(0, 0)
    assert BatteryRefill.Restore() == BatteryRefill.CANCELLED
    assert screen.clicks == [BatteryRefill.RESTORE_CANCEL]


def test_CancelIsClickedAgainWhileTheDialogStaysUp(monkeypatch):
    screen = FakeScreen(monkeypatch, SUBTITLES, "Backup Battery Charge x 79", "Quantity 38")
    screen.cancelsNeeded = 2
    Budget(0, 0)
    assert BatteryRefill.Restore() == BatteryRefill.CANCELLED
    assert screen.clicks == [BatteryRefill.RESTORE_CANCEL] * 2


def test_TheGamesQuantityIsConfirmedWhenTheBudgetCoversIt(monkeypatch):
    screen = FakeScreen(monkeypatch, SUBTITLES, "Backup Battery Charge x 79", "Quantity 38")
    budget = Budget(79, 0)
    assert BatteryRefill.Restore() == BatteryRefill.RESTORED
    assert screen.keys == []
    assert BatteryRefill.QUICK_USE_CONFIRM in screen.clicks
    assert (budget.bbc, budget.eb) == (41, 0)


def test_TheRewardScreenAfterARestoreIsDismissed(monkeypatch):
    # before combat the stage screen stayed covered by the reward screen and Next never showed
    screen = FakeScreen(monkeypatch, SUBTITLES, "Ether Battery x 318", "Quantity 1")
    Budget(0, 6)
    assert BatteryRefill.Restore() == BatteryRefill.RESTORED
    assert screen.clicks[-2:] == [BatteryRefill.QUICK_USE_CONFIRM, BatteryRefill.QUICK_USE_CONFIRM]


def test_ASmallerBudgetTypesItsQuantity(monkeypatch):
    screen = FakeScreen(monkeypatch, SUBTITLES, "Backup Battery Charge x 79", "Quantity 38")

    def Typed(key):
        screen.keys.append(key)
        screen.quantity = "Quantity 4"

    monkeypatch.setattr(BatteryRefill, "SendKey", Typed)
    budget = Budget(4, 0)
    assert BatteryRefill.Restore() == BatteryRefill.RESTORED
    assert screen.keys[-2:] == ["4", "Enter"]
    assert budget.IsEmpty()


def test_EtherBatteriesAreUsedOnceTheBackupChargeBudgetIsSpent(monkeypatch):
    screen = FakeScreen(monkeypatch, SUBTITLES, "Ether Battery x 321", "Quantity 1")
    budget = Budget(0, 3)
    assert BatteryRefill.Restore() == BatteryRefill.RESTORED
    assert BatteryRefill.EB_SLOT in screen.clicks
    assert budget.eb == 2


def test_APolychromeSelectionIsNeverConfirmed(monkeypatch):
    subtitles = {"bbc": "Spend 30 Polychromes to restore 60 Battery Charge.", "eb": SUBTITLES["eb"]}
    screen = FakeScreen(monkeypatch, subtitles, "Backup Battery Charge x 79", "Quantity 38")
    budget = Budget(10, 0)
    assert BatteryRefill.Restore() == BatteryRefill.CANCELLED
    assert BatteryRefill.RESTORE_CONFIRM not in screen.clicks
    assert budget.bbc == 10


def test_AQuickUseForTheWrongItemIsClosed(monkeypatch):
    screen = FakeScreen(monkeypatch, SUBTITLES, "Polychrome x 20", "Quantity 1")
    budget = Budget(0, 2)
    assert BatteryRefill.Restore() == BatteryRefill.CANCELLED
    assert BatteryRefill.QUICK_USE_CLOSE in screen.clicks
    assert BatteryRefill.QUICK_USE_CONFIRM not in screen.clicks
    assert budget.eb == 2


def test_AQuantityThatDidNotTakeIsRefunded(monkeypatch):
    screen = FakeScreen(monkeypatch, SUBTITLES, "Backup Battery Charge x 79", "Quantity 38")
    budget = Budget(4, 0)
    assert BatteryRefill.Restore() == BatteryRefill.CANCELLED
    assert BatteryRefill.QUICK_USE_CONFIRM not in screen.clicks
    assert budget.bbc == 4


def test_AQuantityReadWithoutItsLabelIsNotTrusted(monkeypatch):
    # the value pill alone came back empty in game; a bare number could be any text on screen
    for read in ["", "Quantity", "38"]:
        screen = FakeScreen(monkeypatch, SUBTITLES, "Backup Battery Charge x 79", read)
        budget = Budget(79, 0)
        assert BatteryRefill.Restore() == BatteryRefill.CANCELLED
        assert BatteryRefill.QUICK_USE_CONFIRM not in screen.clicks
        assert budget.bbc == 79
