"""An account without a team skips its fights and goes on with the rest of the run."""

from types import SimpleNamespace

import pytest

from zzz_automaton.battle.BattleMaster import BattleMaster
from zzz_automaton.battle.team_selection.StageTeams import StageTeams
from zzz_automaton.battle.teams.Team import Team
from zzz_automaton.stage_select.StageSelect import StageSelect
from zzz_automaton.suites import MacroSuites as module
from zzz_automaton.suites.MacroSuites import MacroSuites
from zzz_automaton.types.StageTypeDatabase import StageType
from zzz_automaton.utils.reporting.Report import GlobalReport, Report


@pytest.fixture
def run(host, stageDB, monkeypatch):
    """What the preset run did, in order; `team` is the one its stage would play with."""
    game = SimpleNamespace(events=[], items=[], team=0)

    def Step(name):
        return lambda *_: game.events.append(name)

    monkeypatch.setattr(module, "PresetStageIDs", lambda: (StageType.AREA_PATROL, 1))
    monkeypatch.setattr(module.StatusOverlay, "Step", lambda text: None)
    monkeypatch.setattr(module.Dailies, "DoDailies", Step("errands"))
    monkeypatch.setattr(module.Mail, "ClaimAllMail", Step("mail"))
    monkeypatch.setattr(module, "OpenByKey", lambda *args: None)
    monkeypatch.setattr(module, "BackToScreen", lambda *args: None)
    monkeypatch.setattr(module.Compendium, "ClickOnTrainingTab", lambda: None)
    monkeypatch.setattr(StageSelect, "OrchestratorUntilExhausted", Step("fight"))
    monkeypatch.setattr(MacroSuites, "_ClaimAfterCombat", Step("claims"))
    monkeypatch.setattr(StageTeams, "TeamFor", lambda typeID, stageID: game.team)
    monkeypatch.setattr(GlobalReport, "AddItem", lambda *item: game.items.append(item))
    return game


def test_ThePresetRunSkipsOnlyTheFight(run):
    MacroSuites.DoDailiesEnergyPreset(False)
    assert run.events == ["errands", "mail", "claims"]
    assert ("nothing", Report.COMBAT, Report.NO_TEAM) in run.items
    assert "error" not in [item[0] for item in run.items]


def test_ThePresetRunFightsWithATeam(run, monkeypatch):
    run.team = Team.MIYABI
    monkeypatch.setattr(BattleMaster, "HasTeam", lambda teamID: teamID == Team.MIYABI)
    MacroSuites.DoDailiesEnergyPreset(False)
    assert run.events == ["errands", "mail", "fight", "claims"]


@pytest.mark.parametrize(("teamID", "slot", "hasTeam"), [(0, "3", False), (Team.MIYABI, "0", False), (Team.MIYABI, "3", True)])
def test_ATeamInNoSlotCountsAsNone(host, monkeypatch, teamID, slot, hasTeam):
    monkeypatch.setattr("zzz_automaton.battle.BattleMaster.AccountSettings.Read", lambda key, default="": slot)
    assert BattleMaster.HasTeam(teamID) == hasTeam
