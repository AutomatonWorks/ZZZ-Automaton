import pytest

from yorha import MacroStopped
from zzz_automaton.Constants import InventoryTab
from zzz_automaton.ui_navigation import Bag as BagModule
from zzz_automaton.ui_navigation.Bag import Bag
from zzz_automaton.ui_navigation.Game import Game


class Screen:
    """Stands in for the game: which markers show, and what the macro did."""

    def __init__(self) -> None:
        self.on: set = set()
        self.recycleRounds = 0
        self.calls: list = []


@pytest.fixture
def screen(monkeypatch):
    fake = Screen()

    def IsInScreen(pixels, delay=1250, variation=0, log=None):
        return pixels in fake.on

    def RecycleWait(timeout=50, variation=0, log=True):
        if fake.recycleRounds > 0:
            fake.recycleRounds -= 1
            return True
        return False

    monkeypatch.setattr(BagModule, "IsInScreen", IsInScreen)
    monkeypatch.setattr(BagModule, "Click", lambda position, delay=0, speed=0: fake.calls.append(("click", position.name)))
    monkeypatch.setattr(BagModule, "SendKey", lambda key, howLong=None: fake.calls.append(("key", key)))
    monkeypatch.setattr(BagModule, "Sleep", lambda ms: None)
    monkeypatch.setattr(BagModule, "OpenByKey", lambda *args: fake.calls.append(("open", args[1].name)))
    monkeypatch.setattr(BagModule, "BackToScreen", lambda pixels, *args: fake.calls.append(("back", pixels.name)))
    monkeypatch.setattr(BagModule.StatusOverlay, "Step", staticmethod(lambda text: fake.calls.append(("step", text))))
    monkeypatch.setattr(BagModule.Logger, "Log", classmethod(lambda cls, message, level: None))
    for name in ("RECYCLE_WENGINE", "RECYCLE_DISCS"):
        monkeypatch.setattr(getattr(Bag, name), "Wait", RecycleWait)
    monkeypatch.setattr(BagModule.Confirm.OPTION_1, "Wait", lambda timeout=50, variation=0, log=True: True)
    monkeypatch.setattr(BagModule.Confirm.OPTIONS_2, "Click", lambda timeout, variation=0, delay=500: fake.calls.append(("click", "Confirm.2_OPTIONS")))
    monkeypatch.setattr(BagModule.Key, "Get", classmethod(lambda cls, iniKey, default: default))
    return fake


def Steps(fake: Screen) -> list:
    return [call for call in fake.calls if call[0] in ("open", "back", "step")]


def test_RecycleWEnginesOpensTheBagAndGoesBack(screen):
    Bag.CleanInventory(InventoryTab.WENGINES)
    assert Steps(screen) == [("open", "Bag.BAG"), ("step", "Recycling W-Engines"), ("back", Game.PHONE_CIRCLE.name)]


def test_DismantleDiscsSwitchesToTheDiscsTabFirst(screen):
    Bag.CleanInventory(InventoryTab.DISCS)
    assert ("click", "Bag.DISCS") in screen.calls
    assert Steps(screen) == [("open", "Bag.BAG"), ("step", "Dismantling discs"), ("back", Game.PHONE_CIRCLE.name)]


def test_CleanEverythingRecyclesThenDismantles(screen):
    Bag.CleanInventory(InventoryTab.ALL)
    assert Steps(screen) == [("open", "Bag.BAG"), ("step", "Recycling W-Engines"), ("step", "Dismantling discs"),
                             ("back", Game.PHONE_CIRCLE.name)]


def test_NoModeCleansTheTabOnScreen(screen):
    screen.on = {Bag.BAG, Bag.DISCS}
    Bag.CleanInventory()
    assert Steps(screen) == [("step", "Dismantling discs")]
    assert screen.calls[1] == ("click", "Bag.DESTROY")


def test_NoModeOnTheBardicNeedleScreenDismantlesFromThere(screen):
    screen.on = {Bag.BARDIC_NEEDLE}
    Bag.CleanInventory()
    assert screen.calls[1] == ("click", "Bag.BARDIC_NEEDLE")


def test_NoModeElsewhereDoesNothing(screen):
    Bag.CleanInventory()
    assert screen.calls == []


def test_RecyclingRepeatsWhileSomethingCanBeRecycled(screen):
    screen.on = {Bag.DISMANTLE}
    screen.recycleRounds = 2
    Bag.RecycleWengine()
    assert screen.calls.count(("click", "Bag.RECYCLE_WENGINE")) == 2
    assert screen.calls.count(("click", "Bag.QUICK_SELECT")) == 3
    assert screen.calls[-1] == ("key", "Esc")


def test_DismantlingConfirmsBothDialogs(screen):
    screen.recycleRounds = 1
    Bag.DismantleDiscs()
    clicks = [call[1] for call in screen.calls if call[0] == "click"]
    assert clicks == ["Bag.DESTROY", "Bag.RECYCLE_DISCS", "Confirm.2_OPTIONS"]


def test_AnErrorEndsTheStepWithoutRaising(screen, monkeypatch):
    logged = []
    attempts = []

    def Broken(position, *args):
        attempts.append(position.name)
        raise RuntimeError("no window")

    monkeypatch.setattr(BagModule, "Click", Broken)
    monkeypatch.setattr(BagModule.Logger, "Log", classmethod(lambda cls, message, level: logged.append((message, level))))
    assert Bag.RecycleWengine() is None
    assert attempts == ["Bag.DESTROY"]
    assert ("key", "Esc") not in screen.calls
    assert ("no window", BagModule.LogLevel.ERROR) in logged
    assert not any("RecycleWengine End" in message for message, _level in logged)


def test_RecyclingClicksWithItsOwnDelays(screen, monkeypatch):
    delays = []
    monkeypatch.setattr(BagModule, "Click", lambda position, delay=0, speed=0: delays.append((position.name, delay)))
    screen.on = {Bag.DISMANTLE}
    screen.recycleRounds = 1
    Bag.RecycleWengine()
    assert delays == [
        ("Bag.DESTROY", 0),
        ("Bag.QUICK_SELECT", 300),
        ("Bag.QUICK_SELECT_B", 300),
        ("Bag.CONFIRM", 300),
        ("Bag.RECYCLE_WENGINE", 600),
        ("Bag.QUICK_SELECT", 300),
        ("Bag.QUICK_SELECT_B", 300),
        ("Bag.CONFIRM", 300),
    ]


def test_AStopStillEndsTheMacro(screen, monkeypatch):
    def Stop(*args):
        raise MacroStopped()

    monkeypatch.setattr(BagModule, "Click", Stop)
    with pytest.raises(MacroStopped):
        Bag.DismantleDiscs()
