import re

from automaton_commons.i18n.Locale import Locale
from automaton_commons.utils.config.IniValidator import IniValidator
from automaton_commons.utils.diagnostics.DevMode import DevMode
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.login.AccountSettings import AccountSettings
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.battle.teams.Team import Team
from zzz_automaton.battle.teams.Team_Miyabi import Team_Miyabi
from zzz_automaton.battle.teams.Team_Remielle import Team_Remielle
from zzz_automaton.battle.teams.Team_Test import Team_Test
from zzz_automaton.battle.teams.ysg.Team_YSG import Team_YSG
from zzz_automaton.battle.teams.ysg.Team_YSG_BT import Team_YSG_BT
from zzz_automaton.battle.teams.ysg.Team_YSG_M0 import Team_YSG_M0
from zzz_automaton.battle.teams.ysg.Team_YSG_M1 import Team_YSG_M1
from zzz_automaton.i18n.GameNames import GameNames
from zzz_automaton.types.AgentDatabase import AgentDatabase
from zzz_automaton.utils.config.GameIni import GameIni


class _LiveDefaultTeam:
    # AHK static `=>` property, read live: Team settings and the launch/macro menus write the account's DefaultTeam while the app runs
    def __get__(self, instance, owner):
        return IniValidator.ValidateNumberOption(AccountSettings.Read(owner.DEFAULT_TEAM_KEY, 0), 99)


class BattleMaster:
    PRESET = _LiveDefaultTeam()

    CHAR_ORDER = []
    START_CHAR = 0
    PRE_BATTLE_FN = 0
    MAIN_LOOP_FN = 0
    PRESET_POSITION = 0

    # -------- getters --------
    @classmethod
    def GetCharOrder(cls):
        return cls.CHAR_ORDER

    @classmethod
    def GetStartChar(cls):
        return cls.START_CHAR

    @classmethod
    def GetPreBattleFn(cls):
        return cls.PRE_BATTLE_FN

    @classmethod
    def GetMainLoopFn(cls):
        return cls.MAIN_LOOP_FN

    @classmethod
    def GetPresetPosition(cls):
        return cls.PRESET_POSITION

    # Resolves a team ID to its callbacks. Teams whose composition depends on
    # the conf (YSG2 picks its variant by mindscape level) resolve here, so
    # callers always get the order that would actually be played.
    @staticmethod
    def GetCallbacksFor(teamID):
        if teamID == Team.YSG2:
            mindscape = LibBattle.SetCharacterMindScape(Team.DPS.YSG.name)
            if mindscape == 0:
                Logger.Log("--- Battling with a YSG M0!", LogLevel.DEBUG)
            else:
                Logger.Log("--- Battling with a YSG M1 or more!", LogLevel.DEBUG)
            return BattleMaster.CallbacksForMindscape(teamID, mindscape)
        return BattleMaster.CallbacksForMindscape(teamID, 0)

    # The callbacks a team plays with when its main agent has `mindscape` (Team settings shows each variant)
    @staticmethod
    def CallbacksForMindscape(teamID, mindscape):
        if teamID == Team.MIYABI:
            return Team_Miyabi.GetCallbacks()
        if teamID == Team.REMIELLE:
            return Team_Remielle.GetCallbacks()
        if teamID == Team.TEST:
            return Team_Test.GetCallbacks()
        if teamID == Team.YSG:
            return Team_YSG.GetCallbacks()
        if teamID == Team.YSG2:
            if mindscape == 0:
                return Team_YSG_M0.GetCallbacks()
            return Team_YSG_M1.GetCallbacks()
        return Team_YSG_BT.GetCallbacks()

    # ----- launcher team-preset helpers (moved here from the deleted LaunchGUI) -----

    # select order maps 1:1 to these presets; labels come from each team's
    # resolved charOrder (YSG2 shows its mindscape-dependent variant).
    TEAM_VALUES = [Team.MIYABI, Team.YSG, Team.YSG2, Team.REMIELLE]
    DEV_TEAMS = [Team.TEST]

    # Accounts.ini keys: the squad preset slot of each team, and the mindscape of its main agent
    PRESET_KEYS = {
        Team.MIYABI: "MiyabiTeam",
        Team.YSG: "YsgTeam",
        Team.YSG2: "YsgTeam2",
        Team.REMIELLE: "RemielleTeam",
        Team.TEST: "TestTeam",
        Team.YSG_BT: "YsgTeam2",
    }
    # "I have this team" per account, and the account's default team
    ENABLED_KEYS = {
        Team.MIYABI: "MiyabiTeamEnabled",
        Team.YSG: "YsgTeamEnabled",
        Team.YSG2: "YsgTeam2Enabled",
        Team.REMIELLE: "RemielleTeamEnabled",
        Team.TEST: "TestTeamEnabled",
    }
    DEFAULT_TEAM_KEY = "DefaultTeam"
    MINDSCAPE_KEYS = {
        Team.MIYABI: Team.DPS.MIYABI.name,
        Team.YSG: Team.DPS.YSG.name,
        Team.YSG2: Team.DPS.YSG.name,
        Team.REMIELLE: Team.DPS.REMIELLE.name,
    }

    # Every team the menus and pickers offer: the dev-only ones only while dev mode is on
    @classmethod
    def Teams(cls) -> list[int]:
        if DevMode.IsEnabledCached():
            return cls.TEAM_VALUES + cls.DEV_TEAMS
        return cls.TEAM_VALUES

    # A team with no slot (0 or never set) on the active account is left out of the launch picker
    @classmethod
    def EnabledTeams(cls) -> list[int]:
        enabled = []
        for teamID in cls.Teams():
            if IniValidator.ValidateNumberOption(AccountSettings.Read(cls.PRESET_KEYS[teamID]), 99) > 0:
                enabled.append(teamID)
        return enabled

    # The "I have this team" toggle in Team settings on the active account
    @classmethod
    def IsTeamEnabled(cls, teamID: int) -> bool:
        return AccountSettings.Read(cls.ENABLED_KEYS[teamID], "0").strip() == "1"

    # camelCase agent names spaced out ("YeShunguang" -> "Ye Shunguang")
    @staticmethod
    def AgentName(char) -> str:
        return GameNames.Agent(char.id, re.sub(r"(?<=[a-z])(?=[A-Z])", " ", char.name))

    # The team's agents (its charOrder) in squad order, each with its picture
    @classmethod
    def TeamAgents(cls, charOrder) -> list[dict]:
        return [{"name": cls.AgentName(char), "image": AgentDatabase.ImageOf(char.id)} for char in charOrder]

    # "X, Y and Z" from the team's charOrder
    @classmethod
    def TeamLabel(cls, charOrder) -> str:
        names = charOrder
        label = ""
        for index, char in enumerate(names, start=1):
            if index == 1:
                sep = ""
            elif index == len(names):
                sep = Locale.Get("team.last_separator")
            else:
                sep = ", "
            label += sep + cls.AgentName(char)
        return label

    # The launch menu's team pick becomes the active account's default team
    @classmethod
    def SelectTeam(cls, teamID) -> None:
        AccountSettings.Write(teamID, cls.DEFAULT_TEAM_KEY)

    # A team without a preset slot counts as none: LoadPreset would wait on an alert nobody may be there to close
    @classmethod
    def HasTeam(cls, teamID) -> bool:
        if teamID not in cls.PRESET_KEYS:
            return False
        return IniValidator.ValidateNumberOption(AccountSettings.Read(cls.PRESET_KEYS[teamID]), 99) > 0

    @classmethod
    def LoadPreset(cls, teamID):
        Logger.Log("+=+=+ LoadPreset +=+=+", LogLevel.DEBUG)
        if teamID not in cls.PRESET_KEYS:
            raise RuntimeError("No default team for this account. Pick one in Team settings.")

        presetPosition = GameIni.ValidateTeamPreset(AccountSettings.Read(cls.PRESET_KEYS[teamID]))
        teamFunctions = cls.GetCallbacksFor(teamID)

        cls.CHAR_ORDER = teamFunctions["charOrder"]
        cls.START_CHAR = teamFunctions["startChar"]
        cls.PRE_BATTLE_FN = teamFunctions["initialBuffs"]
        cls.MAIN_LOOP_FN = teamFunctions["combatLoop"]
        cls.PRESET_POSITION = presetPosition

        return cls
