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


# A squad that cannot be deployed: tells the player and waits for them to change it or leave.
class HollowZeroAgentWait:
    TIMEOUT_MS = 300000
    POLL_MS = 1000
    # Reads in a row before acting: a screen still sliding in can give one wrong read
    READY_READS = 2
    CITY_READS = 3
    SUGGESTIONS = 3

    # None once the squad can be deployed, else why not.
    @classmethod
    def Run(cls, failure):
        if RemoteRuns.IsRemoteRun() or (not GuiBridge.IsConnected()):
            return failure
        deadline = TickCount() + cls.TIMEOUT_MS
        squad = HollowZeroSquad.Read()
        Logger.Log(f"Waiting for another Hollow Zero squad: {failure}", LogLevel.INFO)
        OverlayMessage.StartWaiting(Locale.Get("hollow_zero.agent_wait.waiting"))
        try:
            if squad.failure is not None:
                Chime.Attention()
                if cls._Notify(squad, deadline):
                    return Report.HOLLOW_ZERO_NOBODY_CHOSE
            return cls._WaitForChange(squad, deadline)
        finally:
            OverlayMessage.StopWaiting()

    # True when nobody closed the notice in time.
    @classmethod
    def _Notify(cls, squad, deadline):
        heading, message = cls._NoticeTexts(squad)
        return GuiBridge.AgentNotice(
            Report.HOLLOW_ZERO, heading, message,
            image=(squad.agent.image if (squad.agent is not None) else ""),
            suggestionsTitle=Locale.Get("hollow_zero.agent_notice.suggestions_title"),
            suggestions=[{"name": agent.name, "image": agent.image} for agent in cls.SuggestedAgents()],
            timeoutMs=max(1, deadline - TickCount()))

    @staticmethod
    def _NoticeTexts(squad):
        if not squad.hasOneAgent:
            several = squad.agentCount > 1
            heading = Locale.Get("hollow_zero.agent_notice." + ("several_heading" if several else "squad_size_heading"))
            return heading.replace("{count}", str(squad.agentCount)), Locale.Get("hollow_zero.agent_notice.squad_size_message")
        if squad.agent is None:
            return Locale.Get("hollow_zero.agent_notice.unknown_heading"), Locale.Get("hollow_zero.agent_notice.unknown_message")
        name = squad.agent.name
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
    def _WaitForChange(cls, first, deadline):
        readyReads = 0
        cityReads = 0
        told = first
        last = None  # the read before, None when the squad was not on screen
        while TickCount() < deadline:
            Sleep(cls.POLL_MS)
            if HollowZeroSquad.IsShown():
                cityReads = 0
                squad = HollowZeroSquad.Read()
                readyReads = (readyReads + 1) if (squad.failure is None) else 0
                if readyReads >= cls.READY_READS:
                    Logger.Log(f"Hollow Zero squad ready with {squad.agent.name}", LogLevel.INFO)
                    return None
                OverlayMessage.StartWaiting(cls._WaitingText(first, squad))
                if squad == last:
                    if cls._IsNewProblem(told, squad) and cls._Notify(squad, deadline):
                        return Report.HOLLOW_ZERO_NOBODY_CHOSE
                    told = squad
                last = squad
                continue
            last = None
            readyReads = 0
            cityReads = cls._CityReads(cityReads)
            if cityReads >= cls.CITY_READS:
                Logger.Log("The player left Hollow Zero for the city", LogLevel.INFO)
                return Report.HOLLOW_ZERO_LEFT
        return Report.HOLLOW_ZERO_NOBODY_CHOSE

    # Another unsupported agent, or more agents than before: removing them one by one is not a new problem.
    @staticmethod
    def _IsNewProblem(told, squad):
        if squad.failure is None:
            return False
        if squad.hasOneAgent:
            return (not told.hasOneAgent) or (squad.agent is not told.agent)
        return squad.agentCount > max(told.agentCount, 1)

    @staticmethod
    def _CityReads(before):
        return (before + 1) if Game.PHONE_CIRCLE.Wait(50, 0, False) else 0

    @staticmethod
    def _WaitingText(first, squad):
        if not squad.hasOneAgent:
            key = "several" if (squad.agentCount > 1) else "squad_size"
            return Locale.Get("hollow_zero.agent_wait." + key).replace("{count}", str(squad.agentCount))
        changed = (squad.failure is not None) and (squad.agent is not None) and (squad.agent is not first.agent)
        if changed:
            return Locale.Get("hollow_zero.agent_wait.still_unsupported").replace("{name}", squad.agent.name)
        return Locale.Get("hollow_zero.agent_wait.waiting")
