import pytest

from automaton_commons.utils.Logger import Logger
from zzz_automaton.types.State import State
from zzz_automaton.utils import BatteryRefill
from zzz_automaton.utils.RefillPlan import RefillBudget


class FakeScreen:
    """The restore dialog and Quick Use as OCR text; clicks and keys are recorded."""

    def __init__(self, monkeypatch, subtitles, title, quantity, owned=("79", "323")):
        self.clicks = []
        self.keys = []
        self.selected = "bbc"
        self.quantity = quantity
        texts = {
            BatteryRefill.BBC_OWNED: lambda: owned[0],
            BatteryRefill.EB_OWNED: lambda: owned[1],
            BatteryRefill.SUBTITLE: lambda: subtitles[self.selected],
            BatteryRefill.QUICK_USE_TITLE: lambda: title,
            BatteryRefill.QUANTITY: lambda: self.quantity,
        }
        monkeypatch.setattr(BatteryRefill, "ReadText", lambda area, pattern="": texts[area]())
        monkeypatch.setattr(BatteryRefill, "Click", self.Click)
        monkeypatch.setattr(BatteryRefill, "SendKey", self.keys.append)
        monkeypatch.setattr(BatteryRefill, "Sleep", lambda ms: None)
        monkeypatch.setattr(BatteryRefill.QUICK_USE_CLOSE, "Wait", lambda timeout=50, variation=0, log=True: True)

    def Click(self, target, delay=0):
        self.clicks.append(target)
        if target is BatteryRefill.EB_SLOT:
            self.selected = "eb"
        if target is BatteryRefill.BBC_SLOT:
            self.selected = "bbc"


SUBTITLES = {"bbc": "Extract Backup Battery Charge", "eb": "Use to restore 60 Battery Charge"}


@pytest.fixture(autouse=True)
def quiet(monkeypatch):
    monkeypatch.setattr(Logger, "Log", classmethod(lambda cls, message, level: None))


def Budget(bbc, eb):
    budget = RefillBudget(bbc, eb)
    State.GetInstance().SetRefillBudget(budget)
    return budget


def test_AnEmptyBudgetCancelsTheRestore(monkeypatch):
    screen = FakeScreen(monkeypatch, SUBTITLES, "Backup Battery Charge x 79", "38")
    Budget(0, 0)
    assert BatteryRefill.Restore() == BatteryRefill.CANCELLED
    assert screen.clicks == [BatteryRefill.RESTORE_CANCEL]


def test_TheGamesQuantityIsConfirmedWhenTheBudgetCoversIt(monkeypatch):
    screen = FakeScreen(monkeypatch, SUBTITLES, "Backup Battery Charge x 79", "38")
    budget = Budget(79, 0)
    assert BatteryRefill.Restore() == BatteryRefill.RESTORED
    assert screen.keys == []
    assert BatteryRefill.QUICK_USE_CONFIRM in screen.clicks
    assert (budget.bbc, budget.eb) == (41, 0)


def test_ASmallerBudgetTypesItsQuantity(monkeypatch):
    screen = FakeScreen(monkeypatch, SUBTITLES, "Backup Battery Charge x 79", "38")

    def Typed(key):
        screen.keys.append(key)
        screen.quantity = "4"

    monkeypatch.setattr(BatteryRefill, "SendKey", Typed)
    budget = Budget(4, 0)
    assert BatteryRefill.Restore() == BatteryRefill.RESTORED
    assert screen.keys[-2:] == ["4", "Enter"]
    assert budget.IsEmpty()


def test_EtherBatteriesAreUsedOnceTheBackupChargeBudgetIsSpent(monkeypatch):
    screen = FakeScreen(monkeypatch, SUBTITLES, "Ether Battery x 321", "1")
    budget = Budget(0, 3)
    assert BatteryRefill.Restore() == BatteryRefill.RESTORED
    assert BatteryRefill.EB_SLOT in screen.clicks
    assert budget.eb == 2


def test_APolychromeSelectionIsNeverConfirmed(monkeypatch):
    subtitles = {"bbc": "Spend 30 Polychromes to restore 60 Battery Charge.", "eb": SUBTITLES["eb"]}
    screen = FakeScreen(monkeypatch, subtitles, "Backup Battery Charge x 79", "38")
    budget = Budget(10, 0)
    assert BatteryRefill.Restore() == BatteryRefill.CANCELLED
    assert BatteryRefill.RESTORE_CONFIRM not in screen.clicks
    assert budget.bbc == 10


def test_AQuickUseForTheWrongItemIsClosed(monkeypatch):
    screen = FakeScreen(monkeypatch, SUBTITLES, "Polychrome x 20", "1")
    budget = Budget(0, 2)
    assert BatteryRefill.Restore() == BatteryRefill.CANCELLED
    assert BatteryRefill.QUICK_USE_CLOSE in screen.clicks
    assert BatteryRefill.QUICK_USE_CONFIRM not in screen.clicks
    assert budget.eb == 2


def test_AQuantityThatDidNotTakeIsRefunded(monkeypatch):
    screen = FakeScreen(monkeypatch, SUBTITLES, "Backup Battery Charge x 79", "38")
    budget = Budget(4, 0)
    assert BatteryRefill.Restore() == BatteryRefill.CANCELLED
    assert BatteryRefill.QUICK_USE_CONFIRM not in screen.clicks
    assert budget.bbc == 4
