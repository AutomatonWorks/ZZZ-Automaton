import numpy as np
import pytest

from automaton_commons.utils.login.AccountSettings import AccountSettings
from zzz_automaton.hollow_zero import HollowZero as HollowZeroModule
from zzz_automaton.hollow_zero import HollowZeroSquad as SquadModule
from zzz_automaton.hollow_zero.HollowZero import HollowZero
from zzz_automaton.hollow_zero.HollowZeroSquad import HollowZeroSquad
from zzz_automaton.types.AgentDatabase import AgentDatabase
from zzz_automaton.utils.reporting.Report import Report

WIDTH, HEIGHT = 3440, 1440
OPTIONS_ICON = (110, 1371)
OPTIONS_GREEN = [0x00, 0xD7, 0xB0]
# a spot inside the name of each card, slot 1 to 6
NAME_SPOTS = [(1000, 620), (1640, 620), (2270, 620), (830, 1215), (1460, 1215), (2090, 1215)]


@pytest.fixture
def squad(gameScreen, monkeypatch):
    def Show(filledSlots, leaderName=""):
        pixels = np.zeros((HEIGHT, WIDTH, 4), dtype=np.uint8)
        x, y = OPTIONS_ICON
        pixels[(y - 2):(y + 3), (x - 2):(x + 3), :3] = OPTIONS_GREEN
        for slot in filledSlots:
            x, y = NAME_SPOTS[slot - 1]
            pixels[(y - 2):(y + 3), (x - 2):(x + 3), :3] = 0xFF
        gameScreen(pixels)
        monkeypatch.setattr(HollowZeroSquad, "ReadLeaderName", classmethod(lambda cls: leaderName))
    monkeypatch.setattr(SquadModule, "Sleep", lambda ms: None)
    monkeypatch.setattr(HollowZeroSquad, "LEADER_TIMEOUT", 50)
    return Show


@pytest.fixture(autouse=True)
def account(monkeypatch):
    saved = {"agents": ""}
    monkeypatch.setattr(AccountSettings, "Read", staticmethod(lambda key, default="", account="": saved["agents"]))
    return saved


DEFAULTS = [agent.name for agent in AgentDatabase.AGENTS if agent.hollowZero]
OTHERS = [agent.name for agent in AgentDatabase.AGENTS if not agent.hollowZero]


@pytest.mark.parametrize("name", [*DEFAULTS, "Melina"])
def test_a_default_agent_can_be_deployed(squad, name):
    squad([1], name)
    assert HollowZeroSquad.Check() is None


@pytest.mark.parametrize("name", OTHERS)
def test_an_agent_that_is_not_enabled_is_rejected(squad, name):
    squad([1], name)
    assert HollowZeroSquad.Check() == Report.HollowZeroAgentNotEnabled(name)


def test_an_unreadable_name_is_rejected(squad):
    squad([1], "")
    assert HollowZeroSquad.Check() == Report.HollowZeroAgentNotEnabled("")


def test_the_account_enables_and_disables_agents(squad, account):
    account["agents"] = "+1081,-1561"
    squad([1], "Billy")
    assert HollowZeroSquad.Check() is None
    squad([1], "Velina")
    assert HollowZeroSquad.Check() == Report.HollowZeroAgentNotEnabled("Velina")
    squad([1], "Starlight - Billy")
    assert HollowZeroSquad.Check() == Report.HollowZeroAgentNotEnabled("Starlight - Billy")


@pytest.mark.parametrize("agent", AgentDatabase.AGENTS, ids=lambda agent: agent.name)
def test_every_name_matches_its_own_agent(host, agent):
    assert HollowZeroSquad.MatchAgent(agent.name) is agent


@pytest.mark.parametrize("slot", [2, 3, 4, 5, 6])
def test_a_second_agent_in_any_slot_is_rejected(squad, slot):
    squad([1, slot], "Velina")
    assert HollowZeroSquad.Check() == Report.HOLLOW_ZERO_NOT_ONE_AGENT


def test_an_empty_squad_is_rejected(squad):
    squad([])
    assert HollowZeroSquad.Check() == Report.HOLLOW_ZERO_NOT_ONE_AGENT


def test_a_rejected_squad_is_not_deployed(host, monkeypatch):
    clicks = []
    monkeypatch.setattr(HollowZeroModule, "ClickWhile", lambda position, *args, **kwargs: clicks.append(position.name))
    monkeypatch.setattr(HollowZero, "OpenStage2500", classmethod(lambda cls: None))
    monkeypatch.setattr(HollowZero, "EnsureStage2500Cleared", classmethod(lambda cls: None))
    monkeypatch.setattr(HollowZeroSquad, "Check", classmethod(lambda cls: Report.HOLLOW_ZERO_NOT_ONE_AGENT))
    assert HollowZero.SelectHZStage() == Report.HOLLOW_ZERO_NOT_ONE_AGENT
    assert clicks == [HollowZero.NEXT.name]
