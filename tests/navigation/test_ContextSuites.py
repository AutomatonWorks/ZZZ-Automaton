import pytest

from automaton_commons.utils.macros.MacroStack import MacroStack, _Entry
from zzz_automaton.suites import ContextSuites
from zzz_automaton.suites.ContextSuites import ContextSuite


def test_ScreenKeysPauseWhileAMacroRuns(monkeypatch):
    calls = []
    monkeypatch.setattr(ContextSuites.ScreenKeys, "Disable", classmethod(lambda cls: calls.append("disable")))
    monkeypatch.setattr(ContextSuites.ScreenKeys, "Refresh", classmethod(lambda cls: calls.append("refresh")))
    monkeypatch.setattr(ContextSuites.Battle, "IsInBattle", classmethod(lambda cls, timeout: calls.append(("battle", timeout)) or False))
    monkeypatch.setattr(ContextSuites.BasicAutoCore, "ContextActionHotkey", classmethod(lambda cls: ""))

    monkeypatch.setattr(MacroStack, "_macros", [_Entry("Farm Mats", 0, "")])
    ContextSuite.ConfigureAllBindings()
    assert calls == ["disable"]

    calls.clear()
    monkeypatch.setattr(MacroStack, "_macros", [])
    ContextSuite.ConfigureAllBindings()
    assert calls == [("battle", 1), "refresh"]


@pytest.mark.parametrize("inBattle, keys, state", [(True, "disable", "Off"), (False, "refresh", "On")])
def test_TheContextHotkeyIsOnOnlyOutsideABattle(monkeypatch, inBattle, keys, state):
    calls = []
    hotkeys = []
    monkeypatch.setattr(ContextSuites.ScreenKeys, "Disable", classmethod(lambda cls: calls.append("disable")))
    monkeypatch.setattr(ContextSuites.ScreenKeys, "Refresh", classmethod(lambda cls: calls.append("refresh")))
    monkeypatch.setattr(ContextSuites.Battle, "IsInBattle", classmethod(lambda cls, timeout: inBattle))
    monkeypatch.setattr(ContextSuites.BasicAutoCore, "ContextActionHotkey", classmethod(lambda cls: "F7"))
    monkeypatch.setattr(ContextSuites.BasicAutoCore, "ContextActionOn", True)
    monkeypatch.setattr(ContextSuites, "Hotkey", lambda key, action, option: hotkeys.append((key, option)))
    monkeypatch.setattr(ContextSuite, "lastState", {})
    monkeypatch.setattr(MacroStack, "_macros", [])

    ContextSuite.ConfigureAllBindings()
    ContextSuite.ConfigureAllBindings()

    assert calls == [keys, keys]
    assert hotkeys == [("F7", state)]
