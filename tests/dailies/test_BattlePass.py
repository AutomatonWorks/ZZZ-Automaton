from datetime import datetime

import pytest

from automaton_commons.utils.calendar.EventCalendar import EventCalendar
from zzz_automaton.dailies import BattlePass as module
from zzz_automaton.dailies.BattlePass import BattlePass
from zzz_automaton.ui_navigation.Navigation import Back
from zzz_automaton.utils.locks.Lock import Lock


def test_patch_boundary(monkeypatch):
    end = datetime(2026, 12, 30, 5)
    monkeypatch.setattr(EventCalendar, "Load", lambda: {"patch": {"end": end.timestamp()}})
    assert Lock.Def_(Lock.NEW_PATCH_BP).NextUnlock("20261220120000") == "20261230050000"


@pytest.mark.parametrize("screens", [("offer", "rewards"), ("rewards", "offer"), ("offer",), ("rewards",), ()])
def test_patch_prompts(host, monkeypatch, screens):
    actions = []
    remaining = list(screens)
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
