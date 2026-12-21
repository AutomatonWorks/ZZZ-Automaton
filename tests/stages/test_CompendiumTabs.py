"""Compendium tabs: accounts with and without the Primer tab have different tab positions."""

import pytest

import zzz_automaton.ui_navigation.Compendium as CompendiumModule
from zzz_automaton.ui_navigation.Compendium import Compendium


class FakeScreen:
    """Shows one layout's gap; a clicked tab shows as open from the next look on."""

    def __init__(self, fourTabs: bool) -> None:
        self.gap = Compendium.FOUR_TABS_GAP if fourTabs else Compendium.FIVE_TABS_GAP
        self.open = None
        self.clicks = []

    def IsInScreen(self, pixels, delay=1250, variation=0, log=None):
        return (pixels is self.gap) or (pixels is self.open)

    def Click(self, position, delay=0, speed=0):
        self.clicks.append(position.name)
        self.open = position


@pytest.fixture
def screen(monkeypatch, request):
    fake = FakeScreen(request.param)
    monkeypatch.setattr(CompendiumModule, "IsInScreen", fake.IsInScreen)
    monkeypatch.setattr(CompendiumModule, "Click", fake.Click)
    return fake


@pytest.mark.parametrize(("screen", "expected"), [(True, "Compendium.FourTabs.ERRANDS"),
                                                  (False, "Compendium.FiveTabs.ERRANDS")], indirect=["screen"])
def test_ErrandsTabIsClickedWhereTheLayoutOnScreenHasIt(screen, expected):
    Compendium.ClickOnErrandsTab()
    assert screen.clicks == [expected]


@pytest.mark.parametrize("screen", [True], indirect=True)
def test_AnOpenTabIsNotClickedAgain(screen):
    screen.open = Compendium.FourTabs.TRAINING
    Compendium.ClickOnTrainingTab()
    assert screen.clicks == []


@pytest.mark.parametrize("screen", [True], indirect=True)
def test_PrimerIsSkippedWithoutAPrimerTab(screen):
    Compendium.ClickOnPrimerTab()
    assert screen.clicks == []


@pytest.mark.parametrize("screen", [False], indirect=True)
def test_PrimerIsClickedWithFiveTabs(screen):
    Compendium.ClickOnPrimerTab()
    assert screen.clicks == ["Compendium.FiveTabs.PRIMER"]
