import re

from automaton_commons.utils.AccountSettings import AccountSettings
from automaton_commons.utils.ImageLoader import ImageLoader
from automaton_commons.utils.Logger import Logger, LogLevel
from zzz_automaton.battle.BattleMaster import BattleMaster

MINDSCAPE_MAX = 6


# The team each stage remembers, picked in the stage picker. Stored per account as
# StageTeams=<typeId>-<stageId>:<teamId>,... (the picker writes it on confirm). A stage
# with no entry, or whose team is disabled now, plays with the launcher's team.
class StageTeams:
    KEY = "StageTeams"

    @classmethod
    def TeamFor(cls, typeID, stageID):
        saved = cls.Saved()
        stageKey = f"{typeID}-{stageID}"
        if stageKey in saved:
            for teamID in BattleMaster.EnabledTeams():
                if teamID == saved[stageKey]:
                    Logger.Log(f"Stage {stageKey} plays with its own team {teamID}", LogLevel.DEBUG)
                    return teamID
        return BattleMaster.PRESET

    @classmethod
    def Saved(cls) -> dict:
        saved = {}
        for entry in AccountSettings.Read(cls.KEY, "").split(","):
            parts = entry.strip(" ").split(":")
            if (len(parts) == 2) and re.fullmatch(r"\s*[+-]?\d+\s*", parts[1]):
                saved[parts[0]] = int(parts[1])
        return saved

    # The picker's and Team settings' team block: every team with its squad-slot, enabled and
    # mindscape keys, the launcher's team as the default, the account key of the default team,
    # and the art shown where the portraits go until a stage is picked.
    @classmethod
    def PayloadJson(cls) -> dict:
        teams = []
        for teamID in BattleMaster.TEAM_VALUES:
            mindscapeKey = BattleMaster.MINDSCAPE_KEYS[teamID]
            charOrder = BattleMaster.GetCallbacksFor(teamID)["charOrder"]
            teams.append({
                "id": teamID,
                "label": BattleMaster.TeamLabel(charOrder),
                "slot_key": BattleMaster.PRESET_KEYS[teamID],
                "enabled_key": BattleMaster.ENABLED_KEYS[teamID],
                "mindscape_key": mindscapeKey,
                "mindscape_label": re.sub(r"(?<=[a-z])(?=[A-Z])", " ", mindscapeKey),
                "agents": BattleMaster.TeamAgents(charOrder),
                "by_mindscape": cls._MindscapeVariants(teamID),
            })
        placeholder = ""
        try:
            placeholder = ImageLoader.Get("logo2.svg")
        except RuntimeError:
            pass
        return {"key": cls.KEY, "default": BattleMaster.PRESET, "default_key": BattleMaster.DEFAULT_TEAM_KEY,
                "teams": teams, "placeholder": placeholder}

    # The team's label and agents at each mindscape level, so Team settings reorders them as the level changes
    @staticmethod
    def _MindscapeVariants(teamID) -> list[dict]:
        variants = []
        for mindscape in range(MINDSCAPE_MAX + 1):
            charOrder = BattleMaster.CallbacksForMindscape(teamID, mindscape)["charOrder"]
            variants.append({"label": BattleMaster.TeamLabel(charOrder), "agents": BattleMaster.TeamAgents(charOrder)})
        return variants
