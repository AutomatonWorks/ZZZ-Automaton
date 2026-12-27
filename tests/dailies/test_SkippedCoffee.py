"""A full battery: the coffee stays undone, and the other errands, on the card beside it, go on."""

import pytest

from zzz_automaton.dailies import Dailies as module
from zzz_automaton.dailies import LibDailies as libModule
from zzz_automaton.dailies.Dailies import Dailies
from zzz_automaton.dailies.LibDailies import BatteryFull, DailyDescriptor, LibDailies
from zzz_automaton.utils.reporting.Report import Report


class FakeCompendium:
    """The undone errands, first card first; points come with each errand done."""

    def __init__(self, errands: list[str], isBatteryFull: bool) -> None:
        self.errands = list(errands)
        self.isBatteryFull = isBatteryFull
        self.points = 100
        self.claimed = 0
        self.goes = []
        self.report = []
        self.locks = []

    def Do(self, name: str) -> None:
        if self.isBatteryFull and (name == "coffee"):
            raise BatteryFull()
        assert self.goes[-1] == self.errands.index(name)
        self.errands.remove(name)
        self.points += 100

    def OnCard(self, card: int, areaDailies):
        shown = self.errands[card] if (card < len(self.errands)) else ""
        return next((daily for daily in areaDailies if daily.localeKey == shown), None)

    def Click(self, target, *_) -> None:
        if target in (Dailies.TP_BUTTON, Dailies.SECOND_TP_BUTTON):
            card = 0 if (target is Dailies.TP_BUTTON) else 1
            if (not self.goes) or self.isNewGo:
                self.goes.append(card)
                self.isNewGo = False
            return
        self.claimed = max(self.claimed, self.points) if (target is Dailies.Claim.CHECK) else self.claimed

    def OpenCompendium(self, *_) -> None:
        self.isNewGo = True


@pytest.fixture
def play(host, monkeypatch):
    def Play(errands: list[str], isBatteryFull: bool, points: int = 100) -> FakeCompendium:
        game = FakeCompendium(errands, isBatteryFull)
        game.points = points
        dailies = [DailyDescriptor(name, lambda name=name: game.Do(name), True) for name in errands]
        monkeypatch.setattr(Dailies, "GetDailiesFor", staticmethod(lambda _area: dailies))
        monkeypatch.setattr(Dailies, "_ErrandOnCard", classmethod(lambda cls, card, area: game.OnCard(card, area)))
        monkeypatch.setattr(module, "Click", game.Click)
        monkeypatch.setattr(module, "Sleep", lambda _ms: None)
        monkeypatch.setattr(module, "IsInScreen", lambda *_args: True)
        monkeypatch.setattr(module, "OpenByKey", game.OpenCompendium)
        monkeypatch.setattr(module, "BackToScreen", lambda *_args: True)
        monkeypatch.setattr(module.AccountSettings, "Read", lambda _key, default=None, *_args: default)
        monkeypatch.setattr(module.Game, "CompendiumEXChecker", classmethod(lambda cls: True))
        monkeypatch.setattr(module.Game, "EndScreen", classmethod(lambda cls, *_args: game.report.append("ended")))
        monkeypatch.setattr(module.Confirm.OPTION_1, "Wait", lambda *_args: False)
        monkeypatch.setattr(module.Compendium, "ClickOnErrandsTab", classmethod(lambda cls: None))
        monkeypatch.setattr(module.Compendium, "ClaimWeeklyEndgame", classmethod(lambda cls: None))
        monkeypatch.setattr(module.RiduWeekly, "ClaimRiduWeekly", classmethod(lambda cls: None))
        monkeypatch.setattr(module.NotoriousHunt, "ClaimNotoriousHuntRewards", classmethod(lambda cls: None))
        monkeypatch.setattr(module.DryRun, "Skip", lambda *_args: False)
        monkeypatch.setattr(module.Lock, "IsUnlocked", lambda _lock: True)
        monkeypatch.setattr(module.Lock, "UpdateLock", game.locks.append)
        monkeypatch.setattr(module.GlobalReport, "AddItem", lambda *item: game.report.append(item))
        monkeypatch.setattr(Dailies.Claim.CHECK, "Wait", lambda *_args: game.claimed >= 400)
        Dailies.DoDailies()
        return game

    return Play


def test_WithBatteryToSpareEveryErrandIsDoneOnTheFirstCard(play):
    game = play(["coffee", "howl", "video"], isBatteryFull=False)
    assert game.goes == [0, 0, 0]
    assert game.report == [("done", Report.DAILIES)]
    assert game.locks == [module.Lock.DAILIES]


def test_ASkippedCoffeeLeavesTheOtherErrandsToTheSecondCard(play):
    game = play(["coffee", "howl", "video"], isBatteryFull=True)
    assert game.goes == [0, 1, 1]
    assert game.errands == ["coffee"]


def test_WithoutTheCoffeeThe400PointsCanStillComeFromElsewhere(play):
    game = play(["coffee", "howl", "video"], isBatteryFull=True, points=200)
    assert game.report == [("done", Report.DAILIES)]
    assert game.locks == [module.Lock.DAILIES]


def test_ShortOfThe400PointsTheDailiesStayOpenAndTheReportSaysSo(play):
    game = play(["coffee", "howl", "video"], isBatteryFull=True)
    assert game.report == [("failed", Report.DAILIES, Report.DAILIES_NOT_FULL)]
    assert game.locks == []


def test_TheFullBatteryNoticeIsClosedAndReported(host, monkeypatch):
    clicks, report = [], []

    class Notice:
        matched = LibDailies.COFFEE_NOTICE

        def Wait(self, _ms) -> bool:
            return True

    monkeypatch.setattr(libModule, "AnyOf", lambda *_targets: Notice())
    monkeypatch.setattr(LibDailies.COFFEE_NOTICE, "Click", lambda *_args: clicks.append(True))
    monkeypatch.setattr(libModule.GlobalReport, "AddItem", lambda *item: report.append(item))
    with pytest.raises(BatteryFull):
        LibDailies.WaitForCoffee()
    assert clicks == [True]
    assert report == [("failed", Report.COFFEE, Report.BATTERY_FULL)]


@pytest.mark.parametrize("isUnlocked", [True, False])
def test_WithoutTheCityTheDailiesAreFailedNotAlreadyClaimed(host, monkeypatch, isUnlocked):
    report = []
    monkeypatch.setattr(module, "IsInScreen", lambda *_args: False)
    monkeypatch.setattr(module.AccountSettings, "Read", lambda _key, default=None, *_args: default)
    monkeypatch.setattr(module.Game, "CompendiumEXChecker", classmethod(lambda cls: False))
    monkeypatch.setattr(module.Lock, "IsUnlocked", lambda _lock: isUnlocked)
    monkeypatch.setattr(module.GlobalReport, "AddItem", lambda *item: report.append(item))
    Dailies.DoDailies()
    assert report == [("failed", Report.DAILIES, Report.CITY_NOT_SHOWN)]
