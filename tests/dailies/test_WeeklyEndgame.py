"""Shiyu Defense and Deadly Assault claims: slow marks, the reward popup between the two modes, and the report."""

import pytest

import zzz_automaton.ui_navigation.Compendium as module
from automaton_commons.utils.macros.DryRun import DryRun
from zzz_automaton.Constants import CombatOptions
from zzz_automaton.ui_navigation.Compendium import Compendium
from zzz_automaton.utils.reporting.Report import Report

SHIYU = CombatOptions.SHIYU_DEFENSE
DEADLY = CombatOptions.DEADLY_ASSAULT
MARK_SHOWS_AFTER_MS = 400


class FakeCompendium:
    """The Combat tab: `pending` holds the modes with a reward. An open popup swallows clicks on the modes."""

    def __init__(self, pending: set[int], opens: bool) -> None:
        self.pending = set(pending)
        self.opens = opens
        self.option = None
        self.popup = False
        self.claimed = []
        self.report = []

    def ClickOnOption(self, option: int) -> bool:
        if self.popup or (not self.opens):
            return False
        self.option = option
        return True

    def FindExclamation(self, pixel, delay: int = 200) -> bool:
        if pixel is Compendium.Combat.OPTION_1:
            return (self.option in self.pending) and (delay >= MARK_SHOWS_AFTER_MS)
        return bool(self.pending)

    def Click(self, target, *_) -> None:
        if target is Compendium.Combat.CLAIM_ALL:
            self.pending.discard(self.option)
            self.claimed.append(self.option)
            self.popup = True

    def BackToScreen(self, *_) -> None:
        self.popup = False


@pytest.fixture
def play(monkeypatch):
    def Play(pending: set[int], opens: bool = True, dryRun: bool = False) -> FakeCompendium:
        game = FakeCompendium(pending, opens)
        monkeypatch.setattr(Compendium, "Tabs", classmethod(lambda cls: Compendium.FiveTabs))
        monkeypatch.setattr(Compendium, "ClickOnCombatTab", classmethod(lambda cls: None))
        monkeypatch.setattr(Compendium, "ClickOnCompendiumOption", classmethod(lambda cls, option: game.ClickOnOption(option)))
        monkeypatch.setattr(module, "FindExclamation", game.FindExclamation)
        monkeypatch.setattr(module, "Click", game.Click)
        monkeypatch.setattr(module, "BackToScreen", game.BackToScreen)
        monkeypatch.setattr(module, "Sleep", lambda *_: None)
        monkeypatch.setattr(DryRun, "Skip", classmethod(lambda cls, *_: dryRun))
        monkeypatch.setattr(module.GlobalReport, "AddItem",
                            lambda status, name, detail="": game.report.append((status, name)))
        Compendium.ClaimWeeklyEndgame()
        return game
    return Play


@pytest.mark.parametrize(("pending", "statuses"), [
    ({SHIYU, DEADLY}, ["done", "done"]),
    ({SHIYU}, ["done", "nothing"]),
    ({DEADLY}, ["nothing", "done"]),
    (set(), ["nothing", "nothing"]),
])
def test_EveryPendingModeIsClaimedAndReported(play, pending, statuses):
    game = play(pending)
    assert game.claimed == sorted(pending)
    assert game.report == list(zip(statuses, [Report.SHIYU_DEFENSE, Report.DEADLY_ASSAULT], strict=True))
    assert not game.popup


def test_AModeThatDoesNotOpenIsReportedAsFailed(play):
    game = play({SHIYU}, opens=False)
    assert game.claimed == []
    assert [status for status, _ in game.report] == ["failed", "failed"]


def test_ADryRunClaimsNothing(play):
    assert play({SHIYU, DEADLY}, dryRun=True).claimed == []
