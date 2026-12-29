from datetime import datetime

import pytest

from automaton_commons.utils.calendar.EventCalendar import EventCalendar
from zzz_automaton.dailies import BattlePass as module
from zzz_automaton.dailies.BattlePass import BattlePass
from zzz_automaton.ui_navigation.Navigation import Back
from zzz_automaton.utils.locks.Lock import Lock
from zzz_automaton.utils.reporting.Report import Report


def test_patch_boundary(monkeypatch):
    end = datetime(2026, 12, 30, 5)
    monkeypatch.setattr(EventCalendar, "Load", lambda: {"patch": {"end": end.timestamp()}})
    assert Lock.Def_(Lock.NEW_PATCH_BP).NextUnlock("20261220120000") == "20261230050000"


@pytest.mark.parametrize("screens", [("offer", "rewards"), ("rewards", "offer"), ("offer",), ("rewards",), ()])
def test_patch_prompts(host, monkeypatch, screens):
    actions = []
    remaining = list(screens)
    # The next fake prompt is visible immediately after the previous one closes.
    class ImmediateScreens(module.AnyOf):
        def Wait(self, timeout=50, variation=0, log=True):
            return super().Wait(1, variation, log)

    monkeypatch.setattr(module, "AnyOf", ImmediateScreens)
    monkeypatch.setattr(Lock, "IsUnlocked", lambda key: True)
    monkeypatch.setattr(Lock, "UpdateLock", actions.append)
    monkeypatch.setattr(module, "SendKeyUntil", lambda key, target: target.Wait(1))
    monkeypatch.setattr(Back, "Once", lambda: actions.append(remaining.pop(0)))
    monkeypatch.setattr(module, "Click", lambda button: actions.append((remaining.pop(0), button)))
    monkeypatch.setattr(Back.NORMAL, "Wait", lambda *args: not remaining)
    monkeypatch.setattr(BattlePass.OFFER, "Wait", lambda *args: remaining[:1] == ["offer"])
    monkeypatch.setattr(BattlePass.REWARDS, "Wait", lambda *args: remaining[:1] == ["rewards"])

    assert BattlePass.Open()
    expected = [("rewards", BattlePass.CANCEL) if item == "rewards" else item for item in screens]
    assert actions == [*expected, Lock.NEW_PATCH_BP]


def test_locked_run_skips_both_prompts(host, monkeypatch):
    monkeypatch.setattr(Lock, "IsUnlocked", lambda key: False)
    monkeypatch.setattr(Lock, "UpdateLock", lambda key: pytest.fail("lock renewed"))
    monkeypatch.setattr(module, "SendKeyUntil", lambda key, target: target.Wait(1))
    monkeypatch.setattr(Back.NORMAL, "Wait", lambda *args: True)
    for prompt in (BattlePass.OFFER, BattlePass.REWARDS):
        monkeypatch.setattr(prompt, "Wait", lambda *args: pytest.fail("checked a locked prompt"))
    assert BattlePass.Open()


def test_stuck_offer_does_not_lock(host, monkeypatch):
    monkeypatch.setattr(Lock, "IsUnlocked", lambda key: True)
    monkeypatch.setattr(Lock, "UpdateLock", lambda key: pytest.fail("locked before reaching menu"))
    monkeypatch.setattr(module, "SendKeyUntil", lambda key, target: target.Wait(1))
    monkeypatch.setattr(module, "MENU_OPEN_MS", 1)
    monkeypatch.setattr(Back, "Once", lambda: None)
    monkeypatch.setattr(BattlePass.OFFER, "Wait", lambda *args: True)
    monkeypatch.setattr(BattlePass.REWARDS, "Wait", lambda *args: False)
    monkeypatch.setattr(Back.NORMAL, "Wait", lambda *args: False)
    assert not BattlePass.Open()


@pytest.fixture
def claim(host, monkeypatch):
    def Claim(tasks: bool, levelRewards: bool, stuckTabs: tuple = ()) -> tuple[list, list]:
        clicks = []
        report = []

        def ClickTab(button, *_, raiseOnTimeout) -> bool:
            assert not raiseOnTimeout
            clicks.append(button)
            return button not in stuckTabs

        monkeypatch.setattr(module, "IsInScreen", lambda *args: True)
        monkeypatch.setattr(module, "BackToScreen", lambda *args: True)
        monkeypatch.setattr(module, "Click", lambda button, *args: clicks.append(button))
        monkeypatch.setattr(module, "ClickUntil", ClickTab)
        monkeypatch.setattr(module.DryRun, "Skip", lambda *args: False)
        monkeypatch.setattr(module.Game, "BattlePassEXChecker", lambda: True)
        monkeypatch.setattr(module.GlobalReport, "AddItem", lambda *item: report.append(item))
        monkeypatch.setattr(BattlePass, "Open", lambda: True)
        monkeypatch.setattr(BattlePass.EXP_TASK_GREY_BAR, "Wait", lambda *args: not tasks)
        monkeypatch.setattr(BattlePass.LEVEL_REWARDS_EX, "Wait", lambda *args: levelRewards)
        BattlePass.Claim()
        return clicks, report

    return Claim


TASK_CLICKS = [BattlePass.EXP_TASK_BUTTON, BattlePass.SEASON_TASK_BUTTON, BattlePass.CLAIM_ALL_TASKS_BUTTON]


@pytest.mark.parametrize(("tasks", "levelRewards", "expected"), [
    (True, True, [*TASK_CLICKS, BattlePass.LEVEL_REWARDS_BUTTON, BattlePass.CLAIM_ALL_REWARDS_BUTTON]),
    (True, False, TASK_CLICKS),
    (False, True, [BattlePass.CLAIM_ALL_REWARDS_BUTTON]),
    (False, False, []),
])
def test_only_what_has_a_mark_is_claimed(claim, tasks, levelRewards, expected):
    clicks, report = claim(tasks, levelRewards)
    assert clicks == expected
    assert report == [("done", Report.BATTLEPASS)]


@pytest.mark.parametrize(("stuckTab", "expected"), [
    (BattlePass.EXP_TASK_BUTTON, [BattlePass.EXP_TASK_BUTTON]),
    (BattlePass.LEVEL_REWARDS_BUTTON, [*TASK_CLICKS, BattlePass.LEVEL_REWARDS_BUTTON]),
])
def test_nothing_is_claimed_on_a_tab_that_did_not_open(claim, stuckTab, expected):
    clicks, report = claim(True, True, (stuckTab,))
    assert clicks == expected
    assert report == [("failed", Report.BATTLEPASS, Report.BP_TAB_NOT_OPENED)]


def test_a_stuck_season_tab_still_claims_the_tasks(claim):
    clicks, report = claim(True, False, (BattlePass.SEASON_TASK_BUTTON,))
    assert clicks == TASK_CLICKS
    assert report == [("done", Report.BATTLEPASS)]


@pytest.mark.parametrize(("inCity", "expected"), [
    (False, Report.CITY_NOT_SHOWN),
    (True, Report.BP_NOT_OPENED),
])
def test_a_battle_pass_that_could_not_be_checked_is_reported_as_failed(host, monkeypatch, inCity, expected):
    report = []
    monkeypatch.setattr(module, "IsInScreen", lambda *args: inCity)
    monkeypatch.setattr(module, "BackToScreen", lambda *args: True)
    monkeypatch.setattr(module.Game, "BattlePassEXChecker", lambda: True)
    monkeypatch.setattr(BattlePass, "Open", lambda: False)
    monkeypatch.setattr(module.GlobalReport, "AddItem", lambda *item: report.append(item))
    BattlePass.Claim()
    assert report == [("failed", Report.BATTLEPASS, expected)]
