from automaton_commons.screen.capture.LibOCR import LibOCR
from automaton_commons.screen.capture.LibScreen import AspectRatio, GetGameClientOrigin, Position, Resolution
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.login.AccountSettings import AccountSettings
from automaton_gui.config.Roster import EnabledIds
from yorha import Sleep
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.types.AgentDatabase import AgentDatabase
from zzz_automaton.utils.reporting.Report import Report


# The squad screen before deploying: only one agent, and one the account enabled for Hollow Zero.
class HollowZeroSquad:
    AGENTS_KEY = "HollowZeroAgents"

    SCREEN_TIMEOUT = 10000
    SCREEN_VARIATION = 5
    # The cards slide in after the bottom bar is up
    CARDS_SETTLE_MS = 500
    LEADER_TIMEOUT = 2000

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
        hasLeader = cls.LEADER_NAME.Wait(cls.LEADER_TIMEOUT)
        members = [member.name for member in cls.MEMBER_NAMES if member.Wait(25, 0, False)]
        if (not hasLeader) or members:
            Logger.Log(f"Hollow Zero squad: leader: {bool(hasLeader)}, other agents: {members}", LogLevel.DEBUG)
            return Report.HOLLOW_ZERO_NOT_ONE_AGENT
        nameRead = cls.ReadLeaderName()
        agent = cls.MatchAgent(nameRead)
        Logger.Log(f"Hollow Zero squad: read '{nameRead}', matched '{agent.name if agent else ''}'", LogLevel.DEBUG)
        if (agent is not None) and (agent.id in cls.EnabledAgents()):
            return None
        return Report.HollowZeroAgentNotEnabled(agent.name if agent else nameRead)

    @classmethod
    def EnabledAgents(cls):
        return EnabledIds(AgentDatabase.HollowZeroDefaults(), str(AccountSettings.Read(cls.AGENTS_KEY, "")))

    # The agent a name read on screen belongs to, None when unknown. Compared with every agent, enabled or not,
    # so "Starlight - Billy" is never taken for Billy.
    @staticmethod
    def MatchAgent(nameRead):
        byName = {agent.name: agent for agent in AgentDatabase.AGENTS}
        return byName.get(LibOCR.BestNameMatch(nameRead, list(byName)))

    @classmethod
    def ReadLeaderName(cls):
        area = cls.LEADER_NAME.Require()
        left, top = area.GetTopLeftCoords()
        right, bottom = area.GetBottomRightCoords()
        origin = GetGameClientOrigin()
        return LibOCR.ReadText(origin[0] + left, origin[1] + top, right - left, bottom - top)
