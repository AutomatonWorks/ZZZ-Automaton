from automaton_commons.utils.MacroStack import MacroStack, _Entry
from zzz_automaton.suites import ContextSuites
from zzz_automaton.suites.ContextSuites import ContextSuite


def test_ScreenKeysPauseWhileAMacroRuns(monkeypatch):
    calls = []
    monkeypatch.setattr(ContextSuites.ScreenKeys, "Disable", classmethod(lambda cls: calls.append("disable")))
    monkeypatch.setattr(ContextSuites.ScreenKeys, "Refresh", classmethod(lambda cls: calls.append("refresh")))
    monkeypatch.setattr(ContextSuites.Battle, "IsInBattle", classmethod(lambda cls, timeout: calls.append("battle") or False))
    monkeypatch.setattr(ContextSuites.BasicAutoCore, "ContextActionHotkey", classmethod(lambda cls: ""))

    monkeypatch.setattr(MacroStack, "_macros", [_Entry("Farm Mats", 0, "")])
    ContextSuite.ConfigureAllBindings()
    assert calls == ["disable"]

    calls.clear()
    monkeypatch.setattr(MacroStack, "_macros", [])
    ContextSuite.ConfigureAllBindings()
    assert calls == ["battle", "refresh"]
