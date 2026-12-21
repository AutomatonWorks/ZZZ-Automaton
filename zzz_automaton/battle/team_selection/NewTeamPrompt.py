import re

from automaton_commons.gui.GuiBridge import GuiBridge
from automaton_commons.utils.config.IniFile import IniRead, IniWrite
from automaton_commons.utils.config.IniValidator import IniValidator
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.login.AccountSettings import AccountSettings
from automaton_commons.utils.storage import FileHelper as FileHelperModule
from automaton_commons.utils.storage.FileHelper import FileHelper
from zzz_automaton.battle.BattleMaster import BattleMaster


# Before the launch menu, asks the active account about teams added since the last launch.
# Only the active account is asked; on other accounts a team with no slot stays disabled.
class NewTeamPrompt:
    KNOWN_KEY = "KnownTeams"
    PRESET_MAX = 20

    @classmethod
    def AskIfNeeded(cls) -> None:
        known = cls.KnownTeams()
        fresh = []
        for teamID in BattleMaster.TEAM_VALUES:
            if teamID not in known:
                fresh.append(teamID)
        if len(fresh) == 0:
            return

        # a slot already set by hand on this account counts as answered
        toAsk = []
        for teamID in fresh:
            if AccountSettings.Read(BattleMaster.PRESET_KEYS[teamID]) == "":
                toAsk.append(teamID)
        if len(toAsk) == 0:
            cls.MarkKnown(fresh)
            return

        answers = cls.Ask(toAsk)
        if len(answers) == 0:
            Logger.Log("New team prompt dismissed; asking again next launch.", LogLevel.INFO)
            return
        cls.Store(answers)
        cls.MarkKnown(fresh)

    @classmethod
    def KnownTeams(cls) -> dict:
        known = {}
        raw = IniRead(FileHelper.GetSavFileLocation(), FileHelperModule.Ini.Save.Section.STATE, cls.KNOWN_KEY, "")
        for id_ in raw.split(","):
            if re.fullmatch(r"\s*[+-]?\d+\s*", id_):
                known[int(id_)] = True
        return known

    @classmethod
    def MarkKnown(cls, teamIDs: list) -> None:
        known = cls.KnownTeams()
        for teamID in teamIDs:
            known[teamID] = True
        # AHK Maps enumerate their integer keys in order
        ids = ",".join(str(teamID) for teamID in sorted(known))
        IniWrite(ids, FileHelper.GetSavFileLocation(), FileHelperModule.Ini.Save.Section.STATE, cls.KNOWN_KEY)

    # [] when the window was closed without saving
    @classmethod
    def Ask(cls, teamIDs: list) -> list:
        teams = []
        for teamID in teamIDs:
            teams.append(cls.TeamPayload(teamID))
        account = AccountSettings.Read("AccountName", "")
        data = {"teams": teams, "account": account, "strings": GuiBridge.Strings()}
        reply = GuiBridge.RequestWhileShown("show_new_team", data)
        if reply == "":
            return []
        return reply["teams"]

    @classmethod
    def TeamPayload(cls, teamID) -> dict:
        charOrder = BattleMaster.GetCallbacksFor(teamID)["charOrder"]
        team = {
            "id": teamID,
            "label": BattleMaster.TeamLabel(charOrder),
            "agents": BattleMaster.TeamAgents(charOrder),
            "preset_max": cls.PRESET_MAX,
            "preset": 1,
        }
        if teamID in BattleMaster.MINDSCAPE_KEYS:
            mindscapeKey = BattleMaster.MINDSCAPE_KEYS[teamID]
            team["mindscape"] = {
                "label": re.sub(r"(?<=[a-z])(?=[A-Z])", " ", mindscapeKey),
                "value": IniValidator.ValidateNumberOption(AccountSettings.Read(mindscapeKey, 0), 6),
            }
        return team

    # A declined team gets slot 0, which keeps it out of the launch picker
    @staticmethod
    def Store(answers: list) -> None:
        for answer in answers:
            teamID = answer["id"]
            AccountSettings.Write(answer["preset"] if answer["use"] else 0, BattleMaster.PRESET_KEYS[teamID])
            # the window sends null (AHK read it as "") for a team without a mindscape setting
            if (answer["mindscape"] not in ("", None)) and (teamID in BattleMaster.MINDSCAPE_KEYS):
                AccountSettings.Write(answer["mindscape"], BattleMaster.MINDSCAPE_KEYS[teamID])
            Logger.Log(f"New team {teamID}: use={answer['use']} preset={answer['preset']}", LogLevel.INFO)
