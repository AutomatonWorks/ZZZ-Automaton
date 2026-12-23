"""Every team on screen has a picture of each of its agents, and it is the right agent."""

from pathlib import Path

import pytest

from zzz_automaton.battle.BattleMaster import BattleMaster
from zzz_automaton.types.AgentDatabase import AgentDatabase


@pytest.mark.parametrize("teamID", BattleMaster.TEAM_VALUES + BattleMaster.DEV_TEAMS)
def test_AgentsShowTheirOwnPicture(host, teamID):
    entries = {agent.image: agent.name for agent in AgentDatabase.AGENTS}
    agents = BattleMaster.TeamAgents(BattleMaster.GetCallbacksFor(teamID)["charOrder"])
    assert agents
    for agent in agents:
        assert Path(agent["image"]).exists()
        assert entries[agent["image"]].startswith(agent["name"])
