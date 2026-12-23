from types import SimpleNamespace

import pytest

from automaton_commons.utils.diagnostics.Logger import Logger
from zzz_automaton.battle.teams import Team_Solo as TeamSoloModule
from zzz_automaton.battle.teams.Team import Team
from zzz_automaton.battle.teams.Team_Solo import Team_Solo


@pytest.fixture
def fight(monkeypatch):
    state = {"ult": False, "energy": False, "actions": []}

    def DoUlt(cls, who="ANYONE"):
        if state["ult"]:
            state["actions"].append("ult")
        return state["ult"]
    monkeypatch.setattr(Logger, "Log", classmethod(lambda cls, message, level: None))
    monkeypatch.setattr(Team_Solo, "DoUlt", classmethod(DoUlt))
    monkeypatch.setattr(Team.Energy, "Check", classmethod(lambda cls, position, energyOn=True: state["energy"]))
    monkeypatch.setattr(TeamSoloModule, "Key", SimpleNamespace(SpecialAttack="e"))
    monkeypatch.setattr(TeamSoloModule, "SendKey", lambda key, howLong=None: state["actions"].append((key, howLong)))
    monkeypatch.setattr(TeamSoloModule, "MouseClick", lambda button: state["actions"].append(button))
    monkeypatch.setattr(TeamSoloModule, "Sleep", lambda ms: None)
    return state


def test_basic_attack_when_nothing_is_ready(fight):
    Team_Solo.CombatLoop()
    assert fight["actions"] == ["left"]


def test_skill_is_held_with_energy_and_attacks_go_on(fight):
    fight["energy"] = True
    Team_Solo.CombatLoop()
    assert fight["actions"] == [("e", Team_Solo.SKILL_HOLD_MS), "left"]


def test_ultimate_goes_first(fight):
    fight["ult"] = True
    fight["energy"] = True
    Team_Solo.CombatLoop()
    assert fight["actions"] == ["ult"]
