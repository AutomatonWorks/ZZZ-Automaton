import pytest

from automaton_commons.gui.GuiBridge import GuiBridge
from automaton_commons.gui.overlay.OverlayMessage import OverlayMessage
from automaton_commons.i18n import Locale
from automaton_commons.remote.RemoteRuns import RemoteRuns
from automaton_commons.utils.audio.Chime import Chime
from automaton_commons.utils.login.AccountSettings import AccountSettings
from yorha import MacroStopped
from zzz_automaton.hollow_zero import HollowZeroAgentWait as WaitModule
from zzz_automaton.hollow_zero.HollowZeroAgentWait import HollowZeroAgentWait
from zzz_automaton.hollow_zero.HollowZeroSquad import HollowZeroSquad, SquadRead
from zzz_automaton.i18n.Lang_en import Lang_en
from zzz_automaton.types.AgentDatabase import AgentDatabase
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.utils.reporting.Report import Report

CITY = "city"
RUN = "run"
ELSEWHERE = "elsewhere"  # the agent list, the stage list, a loading screen
NO_AGENTS = SquadRead(failure=Report.HOLLOW_ZERO_NOT_ONE_AGENT, agentCount=0)
TWO_AGENTS = SquadRead(failure=Report.HOLLOW_ZERO_NOT_ONE_AGENT, agentCount=2)
THREE_AGENTS = SquadRead(failure=Report.HOLLOW_ZERO_NOT_ONE_AGENT, agentCount=3)
UNREADABLE = SquadRead(failure=Report.HollowZeroAgentUnknown("??"))


def Agent(name):
    return next(agent for agent in AgentDatabase.AGENTS if agent.name == name)


def Rejected(name):
    return SquadRead(agent=Agent(name), failure=Report.HollowZeroAgentNotEnabled(name))


def Misplaced(name):
    return SquadRead(agent=Agent(name), failure=Report.HOLLOW_ZERO_NOT_LEADER)


def Ready(name):
    return SquadRead(agent=Agent(name))


class Player:
    """What is on screen at each poll; the last screen stays."""

    def __init__(self):
        self.now = 0
        self.screens = []
        self.notices = []
        self.noticeOpenMs = 0
        self.statuses = []
        self.chimes = 0
        self.squad = ["Astra Yao", "Rina"]

    def Names(self):
        return [(name, next((agent for agent in AgentDatabase.AGENTS if agent.name == name), None)) for name in self.squad]

    def Chime(self):
        self.chimes += 1

    def Sleep(self, ms):
        self.statuses.append(OverlayMessage.Current()[0])
        self.now += ms
        if len(self.screens) > 1:
            self.screens.pop(0)
        if self.screens[0] is MacroStopped:
            raise MacroStopped()

    def Notice(self, title, heading, message, **details):
        self.notices.append({"heading": heading, "message": message, **details})
        self.statuses.append(OverlayMessage.Current()[0])
        self.now += min(self.noticeOpenMs, details["timeoutMs"])
        return self.noticeOpenMs >= details["timeoutMs"]

    def Run(self, *screens):
        self.screens = list(screens)
        return HollowZeroAgentWait.Run(screens[0].failure, lambda: self.screens[0] == RUN)


@pytest.fixture
def player(host, monkeypatch):
    fake = Player()
    monkeypatch.setattr(Locale, "Lang_en", Lang_en)
    monkeypatch.setattr(AccountSettings, "Read", staticmethod(lambda key, default="", account="": default))
    monkeypatch.setattr(RemoteRuns, "IsRemoteRun", classmethod(lambda cls: False))
    monkeypatch.setattr(GuiBridge, "IsConnected", classmethod(lambda cls: True))
    monkeypatch.setattr(GuiBridge, "AgentNotice", fake.Notice)
    monkeypatch.setattr(Chime, "Attention", fake.Chime)
    monkeypatch.setattr(WaitModule, "Sleep", fake.Sleep)
    monkeypatch.setattr(WaitModule, "TickCount", lambda: fake.now)
    monkeypatch.setattr(HollowZeroSquad, "IsShown", classmethod(lambda cls: isinstance(fake.screens[0], SquadRead)))
    monkeypatch.setattr(HollowZeroSquad, "Read", classmethod(lambda cls: fake.screens[0]))
    monkeypatch.setattr(HollowZeroSquad, "ReadEveryAgent", classmethod(lambda cls: fake.Names()))
    monkeypatch.setattr(Game.PHONE_CIRCLE, "Wait", lambda *args: fake.screens[0] == CITY)
    yield fake
    assert not OverlayMessage.IsWaiting()


def test_ChoosingASupportedAgentGoesOn(player):
    assert player.Run(Rejected("Astra Yao"), ELSEWHERE, ELSEWHERE, Ready("Velina")) is None
    assert len(player.notices) == 1


def test_EnablingTheAgentWithoutLeavingTheSquadGoesOn(player):
    assert player.Run(Rejected("Astra Yao"), Rejected("Astra Yao"), Ready("Astra Yao")) is None


def test_OneGoodReadIsNotEnough(player):
    assert player.Run(Rejected("Astra Yao"), Ready("Velina"), ELSEWHERE, CITY) == Report.HOLLOW_ZERO_LEFT


def test_GoingBackToTheCityStops(player):
    assert player.Run(Rejected("Astra Yao"), ELSEWHERE, CITY) == Report.HOLLOW_ZERO_LEFT


def test_DeployingAGoodSquadByHandGoesOnWithTheRun(player):
    screens = [ELSEWHERE, Ready("Velina"), ELSEWHERE, ELSEWHERE, RUN]
    assert player.Run(Rejected("Astra Yao"), *screens) == HollowZeroAgentWait.IN_RUN


@pytest.mark.parametrize("squad", [TWO_AGENTS, UNREADABLE, Rejected("Rina"), Misplaced("Velina")])
def test_DeployingABadSquadByHandStops(player, squad):
    assert player.Run(Rejected("Astra Yao"), ELSEWHERE, squad, ELSEWHERE, RUN) == Report.HOLLOW_ZERO_DEPLOYED_BY_HAND


def test_AFlashOfTheRunMarkerIsNotARun(player):
    assert player.Run(Rejected("Astra Yao"), RUN, ELSEWHERE, RUN, Ready("Velina")) is None


def test_TheCardsLeavingAfterDeployingAreNotAnEmptySquad(player, monkeypatch):
    def Read(cls):
        squad = player.screens[0]
        if squad is NO_AGENTS:
            player.screens.pop(0)
        return squad

    first = Rejected("Astra Yao")
    monkeypatch.setattr(HollowZeroSquad, "Read", classmethod(Read))
    assert player.Run(first, Ready("Velina"), NO_AGENTS, ELSEWHERE, RUN) == HollowZeroAgentWait.IN_RUN
    assert len(player.notices) == 1


def test_AFlashOfTheCityMarkerDoesNotStop(player):
    assert player.Run(Rejected("Astra Yao"), CITY, CITY, ELSEWHERE, CITY, Ready("Velina")) is None


def test_NobodyClosingTheNoticeEndsIt(player):
    player.noticeOpenMs = HollowZeroAgentWait.TIMEOUT_MS
    assert player.Run(Rejected("Astra Yao")) == Report.HOLLOW_ZERO_NOBODY_CHOSE
    assert player.now == HollowZeroAgentWait.TIMEOUT_MS


def test_TheTimeTheNoticeWasOpenCounts(player):
    player.noticeOpenMs = HollowZeroAgentWait.TIMEOUT_MS - 10000
    assert player.Run(Rejected("Astra Yao"), ELSEWHERE) == Report.HOLLOW_ZERO_NOBODY_CHOSE
    assert player.now == HollowZeroAgentWait.TIMEOUT_MS


def test_AManagerRunNeverWaits(player, monkeypatch):
    monkeypatch.setattr(RemoteRuns, "IsRemoteRun", classmethod(lambda cls: True))
    assert player.Run(Rejected("Astra Yao")) == Report.HollowZeroAgentNotEnabled("Astra Yao")
    assert player.notices == []
    assert player.chimes == 0


def test_StoppingTheMacroClearsTheStatus(player):
    with pytest.raises(MacroStopped):
        player.Run(Rejected("Astra Yao"), ELSEWHERE, MacroStopped)


def test_AnotherUnsupportedAgentOpensTheNoticeAgainInSilence(player):
    screens = [ELSEWHERE, *([Rejected("Rina")] * 5), ELSEWHERE, Ready("Velina")]
    assert player.Run(Rejected("Astra Yao"), *screens) is None
    assert [notice["heading"] for notice in player.notices] == [
        "Astra Yao is not supported in Hollow Zero", "Rina is not supported in Hollow Zero"]
    assert player.chimes == 1


BAD_SQUAD_CHANGES = [
    (NO_AGENTS, NO_AGENTS),
    (TWO_AGENTS, THREE_AGENTS),
    (UNREADABLE, UNREADABLE),
    (Rejected("Astra Yao"), Rejected("Rina")),
    (Rejected("Rina"), Misplaced("Velina")),
    (Misplaced("Velina"), TWO_AGENTS),
    (THREE_AGENTS, UNREADABLE),
]


@pytest.mark.parametrize("before, after", BAD_SQUAD_CHANGES)
def test_ComingBackWithABadSquadAlwaysOpensTheNoticeInSilence(player, before, after):
    assert player.Run(before, before, before, ELSEWHERE, *([after] * 5), ELSEWHERE, Ready("Velina")) is None
    assert len(player.notices) == 2
    assert player.chimes == 1


@pytest.mark.parametrize("before, after", BAD_SQUAD_CHANGES)
def test_ChangingTheSquadWithoutLeavingOpensTheNoticeOnce(player, before, after):
    assert player.Run(before, before, before, *([after] * 5), Ready("Velina")) is None
    assert len(player.notices) == (1 if (before is after) else 2)


def test_AnUnknownAgentReadDifferentlyDoesNotNag(player):
    other = SquadRead(failure=Report.HollowZeroAgentUnknown("?!"))
    assert player.Run(UNREADABLE, UNREADABLE, other, other, UNREADABLE, UNREADABLE, Ready("Velina")) is None
    assert len(player.notices) == 1


def test_LeavingOnlyAnUnsupportedAgentOpensTheNotice(player):
    assert player.Run(TWO_AGENTS, ELSEWHERE, Rejected("Rina"), Rejected("Rina"), Ready("Velina")) is None
    assert [notice["heading"] for notice in player.notices] == [
        "You have selected 2 agents", "Rina is not supported in Hollow Zero"]


def test_OneReadChangesTheStatusButOpensNothing(player):
    assert player.Run(Rejected("Astra Yao"), Rejected("Rina"), TWO_AGENTS, ELSEWHERE, Ready("Velina")) is None
    assert len(player.notices) == 1
    assert "Rina is not supported, waiting for a supported agent" in player.statuses
    assert "2 agents selected, leave only one" in player.statuses


def test_AddingAnAgentOpensTheNoticeAgainInSilence(player):
    assert player.Run(Rejected("Astra Yao"), ELSEWHERE, *([TWO_AGENTS] * 5), ELSEWHERE, Ready("Velina")) is None
    assert [notice["heading"] for notice in player.notices] == [
        "Astra Yao is not supported in Hollow Zero", "You have selected 2 agents"]
    assert player.chimes == 1


def test_RemovingAgentsOneByOneSaysHowManyAreLeft(player):
    assert player.Run(THREE_AGENTS, ELSEWHERE, TWO_AGENTS, TWO_AGENTS, ELSEWHERE, Ready("Velina")) is None
    assert [notice["heading"] for notice in player.notices] == ["You have selected 3 agents", "You have selected 2 agents"]


def test_AnAgentOutsideTheLeaderSlotIsAskedToMove(player):
    assert player.Run(Misplaced("Velina"), *([Misplaced("Velina")] * 4), ELSEWHERE, Ready("Velina")) is None
    assert len(player.notices) == 1
    notice = player.notices[0]
    assert notice["heading"] == "Velina is not in the Leader slot"
    assert notice["message"] == "Move Velina to the Leader slot, the first one of the squad."
    assert notice["image"] == Agent("Velina").image
    assert not notice["imageMuted"]
    assert notice["suggestions"] == []
    assert player.statuses[0] == "Move Velina to the Leader slot"
    assert player.chimes == 1


@pytest.mark.parametrize("before", [Rejected("Astra Yao"), Rejected("Velina"), TWO_AGENTS, NO_AGENTS])
def test_FixingTheSquadOutsideTheLeaderSlotOpensTheNoticeAgain(player, before):
    assert player.Run(before, ELSEWHERE, *([Misplaced("Velina")] * 4), ELSEWHERE, Ready("Velina")) is None
    assert len(player.notices) == 2
    assert player.notices[1]["heading"] == "Velina is not in the Leader slot"
    assert player.chimes == 1


def test_NobodyClosingTheSecondNoticeEndsIt(player):
    player.noticeOpenMs = (HollowZeroAgentWait.TIMEOUT_MS // 2) + 1000
    assert player.Run(Rejected("Astra Yao"), TWO_AGENTS) == Report.HOLLOW_ZERO_NOBODY_CHOSE
    assert player.now == HollowZeroAgentWait.TIMEOUT_MS


def test_TheNoticeNamesTheAgentAndSuggestsEnabledOnes(player):
    player.Run(Rejected("Astra Yao"), Ready("Velina"))
    notice = player.notices[0]
    assert notice["heading"] == "Astra Yao is not supported in Hollow Zero"
    assert notice["message"] == 'Choose a supported agent, or enable Astra Yao in "Account settings \u2192 Hollow Zero agents".'
    assert notice["image"] == Agent("Astra Yao").image
    assert notice["imageMuted"]
    assert [suggestion["name"] for suggestion in notice["suggestions"]] == ["Manato", "Kafka", "Sunbringer"]


@pytest.mark.parametrize("squad, heading", [
    (NO_AGENTS, "Select only one agent"),
    (TWO_AGENTS, "You have selected 2 agents"),
    (UNREADABLE, "Agent not recognized"),
])
def test_ASquadWithoutAKnownAgentHasNoPicture(player, squad, heading):
    player.Run(squad, Ready("Velina"))
    assert player.notices[0]["heading"] == heading
    assert player.notices[0]["image"] == ""


@pytest.mark.parametrize("names, muted, suggests", [
    (["Velina", "Sunbringer"], [False, False], False),
    (["Velina", "Astra Yao", "Rina"], [False, True, True], False),
    (["Astra Yao", "Rina"], [True, True], True),
    (["Velina", "??"], [False, True], False),
])
def test_SeveralAgentsShowWhichOnesAreSupported(player, names, muted, suggests):
    player.squad = names
    player.Run(TWO_AGENTS, Ready("Velina"))
    notice = player.notices[0]
    assert [agent["name"] for agent in notice["selected"]] == names
    assert [agent["muted"] for agent in notice["selected"]] == muted
    assert bool(notice["suggestions"]) is suggests


def test_SuggestionsFollowTheAccount(player, monkeypatch):
    changes = ",".join(f"-{agent.id}" for agent in AgentDatabase.AGENTS if agent.hollowZero) + ",+1211"
    monkeypatch.setattr(AccountSettings, "Read", staticmethod(lambda key, default="", account="": changes))
    assert [agent.name for agent in HollowZeroAgentWait.SuggestedAgents()] == ["Rina"]
