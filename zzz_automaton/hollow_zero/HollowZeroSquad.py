from dataclasses import dataclass

from automaton_commons.screen.capture.LibOCR import LibOCR
from automaton_commons.screen.capture.LibScreen import AspectRatio, GetGameClientOrigin, Position, Resolution
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.login.AccountSettings import AccountSettings
from automaton_gui.config.Roster import EnabledIds
from yorha import Sleep, TickCount
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.types.AgentDatabase import AgentDatabase, AgentEntry
from zzz_automaton.utils.reporting.Report import Report


@dataclass(frozen=True)
class SquadRead:
    agent: AgentEntry | None = None  # None when its name matches nobody
    failure: str | None = None  # why it cannot be deployed
    agentCount: int = 1

    @property
    def hasOneAgent(self) -> bool:
        return self.agentCount == 1

    # A supported agent alone in the squad, but not in the leader slot
    @property
    def needsLeaderSlot(self) -> bool:
        return self.failure == Report.HOLLOW_ZERO_NOT_LEADER


# The squad screen before deploying: only one agent, one the account enabled for Hollow Zero, in the leader slot.
class HollowZeroSquad:
    AGENTS_KEY = "HollowZeroAgents"

    SCREEN_TIMEOUT = 10000
    SCREEN_VARIATION = 5
    # The cards slide in after the bottom bar is up
    CARDS_SETTLE_MS = 500
    AGENT_TIMEOUT = 2000

    # Green disc of the Combat Options button
    SCREEN = PixelDef("0xB0D700", Position.L, AspectRatio.U, "HollowZeroSquad.SCREEN", {
        Resolution.FHD: [82, 1028, Offset.NONE],
        Resolution.QHD: [110, 1371, Offset.NONE],
    })
    # Name strip of each card: white text with an agent, dark grey when empty
    LEADER_NAME = PixelDef("0xFFFFFF", Position.C, AspectRatio.U, "HollowZeroSquad.LEADER_NAME", {
        Resolution.FHD: [688, 449, 882, 484, Offset.NONE],
        Resolution.QHD: [930, 598, 1190, 646, Offset.NONE],
    })
    MEMBER_NAMES = [
        PixelDef("0xFFFFFF", Position.C, AspectRatio.U, "HollowZeroSquad.MEMBER_2", {
            Resolution.FHD: [1161, 449, 1355, 484, Offset.NONE],
            Resolution.QHD: [1561, 598, 1821, 646, Offset.NONE],
        }),
        PixelDef("0xFFFFFF", Position.C, AspectRatio.U, "HollowZeroSquad.MEMBER_3", {
            Resolution.FHD: [1634, 449, 1828, 484, Offset.NONE],
            Resolution.QHD: [2192, 598, 2452, 646, Offset.NONE],
        }),
        PixelDef("0xFFFFFF", Position.C, AspectRatio.U, "HollowZeroSquad.MEMBER_4", {
            Resolution.FHD: [557, 895, 751, 930, Offset.NONE],
            Resolution.QHD: [756, 1193, 1016, 1241, Offset.NONE],
        }),
        PixelDef("0xFFFFFF", Position.C, AspectRatio.U, "HollowZeroSquad.MEMBER_5", {
            Resolution.FHD: [1030, 895, 1224, 930, Offset.NONE],
            Resolution.QHD: [1387, 1193, 1647, 1241, Offset.NONE],
        }),
        PixelDef("0xFFFFFF", Position.C, AspectRatio.U, "HollowZeroSquad.MEMBER_6", {
            Resolution.FHD: [1504, 895, 1698, 930, Offset.NONE],
            Resolution.QHD: [2018, 1193, 2278, 1241, Offset.NONE],
        }),
    ]

    # None when the squad can be deployed, else why not.
    @classmethod
    def Check(cls):
        cls.SCREEN.WaitError(cls.SCREEN_TIMEOUT, cls.SCREEN_VARIATION)
        Sleep(cls.CARDS_SETTLE_MS)
        return cls.Read().failure

    @classmethod
    def IsShown(cls):
        return bool(cls.SCREEN.Wait(50, cls.SCREEN_VARIATION, False))

    @classmethod
    def Read(cls):
        filled = cls._WaitForAgents()
        if len(filled) != 1:
            Logger.Log(f"Hollow Zero squad: agents in {[slot.name for slot in filled]}", LogLevel.DEBUG)
            return SquadRead(failure=Report.HOLLOW_ZERO_NOT_ONE_AGENT, agentCount=len(filled))
        nameRead = cls.ReadName(filled[0])
        agent = cls.MatchAgent(nameRead)
        Logger.Log(f"Hollow Zero squad: read '{nameRead}', matched '{agent.name if agent else ''}'", LogLevel.DEBUG)
        if agent is None:
            return SquadRead(failure=Report.HollowZeroAgentUnknown(nameRead))
        if agent.id not in cls.EnabledAgents():
            return SquadRead(agent=agent, failure=Report.HollowZeroAgentNotEnabled(agent.gameName))
        if filled[0] is not cls.LEADER_NAME:
            return SquadRead(agent=agent, failure=Report.HOLLOW_ZERO_NOT_LEADER)
        return SquadRead(agent=agent)

    # The name read on each card with an agent, and that agent or None. Apart from Read, which runs at every poll,
    # because each name takes one OCR.
    @classmethod
    def ReadEveryAgent(cls):
        names = [cls.ReadName(slot) for slot in cls._WaitForAgents()]
        return [(name, cls.MatchAgent(name)) for name in names]

    # The name strips with an agent, in any slot.
    @classmethod
    def _WaitForAgents(cls):
        deadline = TickCount() + cls.AGENT_TIMEOUT
        while True:
            filled = [slot for slot in [cls.LEADER_NAME, *cls.MEMBER_NAMES] if slot.Wait(25, 0, False)]
            if filled or (TickCount() >= deadline):
                return filled

    @classmethod
    def EnabledAgents(cls):
        return EnabledIds(AgentDatabase.HollowZeroDefaults(), str(AccountSettings.Read(cls.AGENTS_KEY, "")))

    # The agent a name read on screen belongs to, None when unknown. Compared with every agent, enabled or not,
    # so "Starlight - Billy" is never taken for Billy.
    @staticmethod
    def MatchAgent(nameRead):
        byName = {agent.gameName: agent for agent in AgentDatabase.AGENTS}
        return byName.get(LibOCR.BestNameMatch(nameRead, list(byName)))

    @staticmethod
    def ReadName(slot):
        area = slot.Require()
        left, top = area.GetTopLeftCoords()
        right, bottom = area.GetBottomRightCoords()
        origin = GetGameClientOrigin()
        return LibOCR.ReadText(origin[0] + left, origin[1] + top, right - left, bottom - top)
