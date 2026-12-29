"""The account's toggles decide what "Do everything" plays, from the launch menu and from the macro menu alike."""

import pytest

from zzz_automaton.suites import EverythingSteps as EverythingStepsModule
from zzz_automaton.suites import LauncherSuites as LauncherSuitesModule
from zzz_automaton.suites import MacroSuites as MacroSuitesModule
from zzz_automaton.suites.LauncherSuites import LauncherSuites
from zzz_automaton.suites.MacroSuites import MacroSuites


@pytest.mark.parametrize("module", [LauncherSuitesModule, MacroSuitesModule])
@pytest.mark.parametrize(("settings", "played"), [
    ({}, ["hollow zero", "outposts True"]),
    ({"HollowZeroEnabled": "0"}, ["outposts True"]),
    ({"OutpostsEnabled": "0"}, ["hollow zero", "outposts False"])])
def test_EverythingPlaysWhatTheAccountEnabled(host, monkeypatch, module, settings, played):
    events = []
    monkeypatch.setattr(EverythingStepsModule.AccountSettings, "Read",
                        staticmethod(lambda key, default="", account="": settings.get(key, default)))
    monkeypatch.setattr(module, "BackToScreen", lambda *args: None)
    monkeypatch.setattr(module.HollowZero, "Run", lambda *args: events.append("hollow zero"))
    monkeypatch.setattr(module.OutpostSuite, "Run", lambda withCommissions: events.append(f"outposts {withCommissions}"))
    monkeypatch.setattr(LauncherSuites, "PlayGameDailiesEnergyPreset", lambda withEndScreen: True)
    monkeypatch.setattr(MacroSuites, "DoDailiesEnergyPreset", lambda withEndScreen: True)
    monkeypatch.setattr(MacroSuitesModule.StatusOverlay, "Step", lambda text: None)
    if module is LauncherSuitesModule:
        LauncherSuites.PlayGameEverything()
    else:
        MacroSuites.DoEverything(usePreset=True)
    assert events == played
