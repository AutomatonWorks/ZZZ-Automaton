from automaton_commons.utils.calendar.EventCalendar import EventCalendar
from automaton_commons.utils.collections.ArrayUtils import ArrayUtils
from zzz_automaton.types.StageDatabase import StageDatabase
from zzz_automaton.types.StageTypeDatabase import StageType, StageTypeDatabase
from zzz_automaton.utils.locks.Lock import Lock


# x2/x3 drop-bonus events (the calendar's bounties and their "multiplier") and the stages they boost
class Bounty:
    # stages: lone [typeID, stageID] pairs boosted without their whole type
    RULES = {
        "AdvancedBounty": {
            "types": [StageType.AREA_PATROL],
            "stages": [],
        },
        "DataBounty": {
            "types": [StageType.BASIC_MATERIAL, StageType.AGENT_PROMOTION, StageType.WENGINE_MODIFICATION,
                      StageType.AGENT_SKILL],
            "stages": [],
        },
    }

    # calendar bounty id -> multiplier of each live bounty; empty once today's bonus was farmed
    @classmethod
    def ActiveMultipliers(cls) -> dict:
        active = {}
        if cls.FarmedToday():
            return active
        calendar = EventCalendar.Load()
        if calendar is None:
            return active

        for event in EventCalendar.Events(calendar, "bounties"):
            key = event.get("id")
            if key not in cls.RULES:
                continue
            multiplier = event.get("multiplier", 0)
            if (multiplier > 0) and EventCalendar.IsActive(event):
                active[key] = multiplier
        return active

    @staticmethod
    def MaxMultiplier(active: dict) -> int:
        best = 0
        for multiplier in active.values():
            best = max(best, multiplier)
        return best

    # A type is boosted as soon as one of its stages is
    @classmethod
    def TypeMultiplier(cls, active: dict, typeID) -> int:
        best = 0
        for key, multiplier in active.items():
            rule = cls.RULES[key]
            if ArrayUtils.Contains(rule["types"], typeID) or cls._HasStage(rule, typeID):
                best = max(best, multiplier)
        return best

    @classmethod
    def StageMultiplier(cls, active: dict, typeID, stageID) -> int:
        best = 0
        for key, multiplier in active.items():
            rule = cls.RULES[key]
            if ArrayUtils.Contains(rule["types"], typeID) or cls._HasStage(rule, typeID, stageID):
                best = max(best, multiplier)
        return best

    @staticmethod
    def Badge(multiplier) -> str:
        return f"x{multiplier}" if (multiplier > 0) else ""

    # {"types":{"1":"x2"},"stages":{"1:4":"x2"}}, boosted rows only
    @classmethod
    def BadgesJson(cls, active: dict) -> dict:
        types = {}
        stages = {}
        for typeEntry in StageTypeDatabase.GetInstance().GetAll():
            typeMultiplier = cls.TypeMultiplier(active, typeEntry.id)
            if typeMultiplier == 0:
                continue
            types[str(typeEntry.id)] = cls.Badge(typeMultiplier)
            for stageID in StageDatabase.GetInstance().GetByTypeID(typeEntry.id):
                stageMultiplier = cls.StageMultiplier(active, typeEntry.id, stageID)
                if stageMultiplier > 0:
                    stages[f"{typeEntry.id}:{stageID}"] = cls.Badge(stageMultiplier)
        return {"types": types, "stages": stages}

    @staticmethod
    def FarmedToday() -> bool:
        return Lock.IsLocked(Lock.BOUNTY)

    # Farming a boosted stage uses up today's bonus
    @classmethod
    def MarkFarmed(cls, typeID, stageID) -> None:
        if cls.StageMultiplier(cls.ActiveMultipliers(), typeID, stageID) > 0:
            Lock.UpdateLock(Lock.BOUNTY)

    @staticmethod
    def _HasStage(rule: dict, typeID, stageID=0) -> bool:
        for pair in rule["stages"]:
            if (pair[0] == typeID) and ((stageID == 0) or (pair[1] == stageID)):
                return True
        return False
