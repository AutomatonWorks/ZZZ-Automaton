from automaton_commons.gui.GuiBridge import GuiBridge
from automaton_commons.gui.overlay.OverlayMessage import OverlayMessage
from automaton_commons.i18n.Locale import Locale
from automaton_commons.remote.RemoteRuns import RemoteRuns
from automaton_commons.utils.audio.Chime import Chime
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Sleep, TickCount
from zzz_automaton.hollow_zero.HollowZeroSquad import HollowZeroSquad
from zzz_automaton.types.AgentDatabase import AgentDatabase
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.utils.reporting.Report import Report


# Where the player went from the squad screen. Several reads in a row are needed: a loading screen can give one wrong read.
class _AwayReads:
    CITY_READS = 3
    RUN_READS = 2

    def __init__(self, isRunShown):
        self.isRunShown = isRunShown
        self.Reset()

    def Reset(self):
        self.city = 0
        self.run = 0

    def Read(self):
        self.city = (self.city + 1) if Game.PHONE_CIRCLE.Wait(50, 0, False) else 0
        self.run = (self.run + 1) if self.isRunShown() else 0

    @property
    def isInCity(self):
        return self.city >= self.CITY_READS

    @property
    def isInRun(self):
        return self.run >= self.RUN_READS


# A squad that cannot be deployed: tells the player and waits for them to change it, deploy it or leave.
class HollowZeroAgentWait:
    # Result of Run when the player deployed a good squad by hand
    IN_RUN = "in run"

    TIMEOUT_MS = 300000
    POLL_MS = 1000
    # Reads in a row before acting: a screen still sliding in can give one wrong read
    READY_READS = 2
    SUGGESTIONS = 3

    # None once the squad can be deployed, IN_RUN when it already was, else why not.
    @classmethod
    def Run(cls, failure, isRunShown):
        if RemoteRuns.IsRemoteRun() or (not GuiBridge.IsConnected()):
            return failure
        deadline = TickCount() + cls.TIMEOUT_MS
        squad = HollowZeroSquad.Read()
        Logger.Log(f"Waiting for another Hollow Zero squad: {failure}", LogLevel.INFO)
        OverlayMessage.StartWaiting(cls._WaitingText(squad, squad))
        try:
            if squad.failure is not None:
                Chime.Attention()
                if cls._Notify(squad, deadline):
                    return Report.HOLLOW_ZERO_NOBODY_CHOSE
            return cls._WaitForChange(squad, deadline, _AwayReads(isRunShown))
        finally:
            OverlayMessage.StopWaiting()

    # True when nobody closed the notice in time.
    @classmethod
    def _Notify(cls, squad, deadline):
        heading, message = cls._NoticeTexts(squad)
        selected = cls._SelectedAgents() if (squad.agentCount > 1) else []
        hasSupported = squad.needsLeaderSlot or any((not agent["muted"]) for agent in selected)
        suggested = [] if hasSupported else cls.SuggestedAgents()
        return GuiBridge.AgentNotice(
            Report.HOLLOW_ZERO, heading, message,
            image=(squad.agent.image if (squad.agent is not None) else ""),
            suggestionsTitle=Locale.Get("hollow_zero.agent_notice.suggestions_title"),
            suggestions=[{"name": agent.gameName, "image": agent.image} for agent in suggested],
            timeoutMs=max(1, deadline - TickCount()),
            imageMuted=not squad.needsLeaderSlot,
            selected=selected)

    # Every agent in the squad, greyed out when it cannot do Hollow Zero.
    @staticmethod
    def _SelectedAgents():
        enabled = HollowZeroSquad.EnabledAgents()
        return [{
            "name": agent.gameName if (agent is not None) else nameRead,
            "image": agent.image if (agent is not None) else "",
            "muted": (agent is None) or (agent.id not in enabled),
        } for nameRead, agent in HollowZeroSquad.ReadEveryAgent()]

    @staticmethod
    def _NoticeTexts(squad):
        if not squad.hasOneAgent:
            several = squad.agentCount > 1
            heading = Locale.Get("hollow_zero.agent_notice." + ("several_heading" if several else "squad_size_heading"))
            return heading.replace("{count}", str(squad.agentCount)), Locale.Get("hollow_zero.agent_notice.squad_size_message")
        if squad.agent is None:
            return Locale.Get("hollow_zero.agent_notice.unknown_heading"), Locale.Get("hollow_zero.agent_notice.unknown_message")
        name = squad.agent.gameName
        if squad.needsLeaderSlot:
            return (Locale.Get("hollow_zero.agent_notice.leader_heading").replace("{name}", name),
                    Locale.Get("hollow_zero.agent_notice.leader_message").replace("{name}", name))
        return (Locale.Get("hollow_zero.agent_notice.unsupported_heading").replace("{name}", name),
                Locale.Get("hollow_zero.agent_notice.unsupported_message").replace("{name}", name))

    # Enabled ones only: the newest A rank, which more players own, then the newest S ranks.
    @classmethod
    def SuggestedAgents(cls):
        enabled = HollowZeroSquad.EnabledAgents()
        newestFirst = [agent for agent in reversed(AgentDatabase.AGENTS) if agent.id in enabled]
        rankA = [agent for agent in newestFirst if agent.rank == "A"]
        rankS = [agent for agent in newestFirst if agent.rank != "A"]
        return [*rankA[:1], *rankS, *rankA[1:]][:cls.SUGGESTIONS]

    @classmethod
    def _WaitForChange(cls, first, deadline, away):
        readyReads = 0
        seen = first
        told = first  # the squad of the last notice, None once the player left the squad screen
        last = None  # the read before, None when the squad was not on screen
        while TickCount() < deadline:
            Sleep(cls.POLL_MS)
            squad = cls._ReadShown()
            if squad is not None:
                away.Reset()
                seen = squad
                readyReads = (readyReads + 1) if (squad.failure is None) else 0
                if readyReads >= cls.READY_READS:
                    Logger.Log(f"Hollow Zero squad ready with {squad.agent.gameName}", LogLevel.INFO)
                    return None
                OverlayMessage.StartWaiting(cls._WaitingText(first, squad))
                if squad == last:
                    if cls._IsNewProblem(told, squad) and cls._Notify(squad, deadline):
                        return Report.HOLLOW_ZERO_NOBODY_CHOSE
                    told = squad
                last = squad
                continue
            told = None
            last = None
            readyReads = 0
            away.Read()
            if away.isInCity:
                Logger.Log("The player left Hollow Zero for the city", LogLevel.INFO)
                return Report.HOLLOW_ZERO_LEFT
            if away.isInRun:
                Logger.Log(f"The player deployed by hand, last squad seen: {seen}", LogLevel.INFO)
                return cls.IN_RUN if (seen.failure is None) else Report.HOLLOW_ZERO_DEPLOYED_BY_HAND
        return Report.HOLLOW_ZERO_NOBODY_CHOSE

    # Any squad that cannot be deployed, except the one already told while it stays on screen. Not compared by
    # failure: it carries the name read, which can change between reads of an unknown agent.
    @staticmethod
    def _IsNewProblem(told, squad):
        if squad.failure is None:
            return False
        return ((told is None) or (squad.agentCount != told.agentCount) or (squad.agent is not told.agent)
                or (squad.needsLeaderSlot != told.needsLeaderSlot))

    # None when the squad is not on screen. A bad read of a screen that closed meanwhile is the cards leaving, not a squad.
    @staticmethod
    def _ReadShown():
        if not HollowZeroSquad.IsShown():
            return None
        squad = HollowZeroSquad.Read()
        if (squad.failure is not None) and (not HollowZeroSquad.IsShown()):
            return None
        return squad

    @staticmethod
    def _WaitingText(first, squad):
        if not squad.hasOneAgent:
            key = "several" if (squad.agentCount > 1) else "squad_size"
            return Locale.Get("hollow_zero.agent_wait." + key).replace("{count}", str(squad.agentCount))
        if squad.needsLeaderSlot:
            return Locale.Get("hollow_zero.agent_wait.leader").replace("{name}", squad.agent.gameName)
        changed = (squad.failure is not None) and (squad.agent is not None) and (squad.agent is not first.agent)
        if changed:
            return Locale.Get("hollow_zero.agent_wait.still_unsupported").replace("{name}", squad.agent.gameName)
        return Locale.Get("hollow_zero.agent_wait.waiting")
