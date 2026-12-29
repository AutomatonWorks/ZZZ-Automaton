from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from zzz_automaton.types.StageDatabase import StageDatabase
from zzz_automaton.types.StageTypeDatabase import StageType

# =======================================
# ZZZ Database Tests
# =======================================


def TestStageDatabaseGet():
    stageDB = StageDatabase.GetInstance()

    arr = []
    areaPatrol    = stageDB.GetByTypeID(StageType.AREA_PATROL)
    basicMaterial = stageDB.GetByTypeID(StageType.BASIC_MATERIAL)
    agentPromo    = stageDB.GetByTypeID(StageType.AGENT_PROMOTION)
    wengineMod    = stageDB.GetByTypeID(StageType.WENGINE_MODIFICATION)
    agentSkill    = stageDB.GetByTypeID(StageType.AGENT_SKILL)
    notoriousHunt = stageDB.GetByTypeID(StageType.NOTORIOUS_HUNT)
    expChallenge  = stageDB.GetByTypeID(StageType.EXPERT_CHALLENGE)
    arr.append(areaPatrol)
    arr.append(basicMaterial)
    arr.append(agentPromo)
    arr.append(wengineMod)
    arr.append(agentSkill)
    arr.append(notoriousHunt)
    arr.append(expChallenge)
    for stages in arr:
        Logger.Log("===== New Category =====", LogLevel.DEBUG)
        for value in stages.values():
            Logger.Log(stageDB.ToString(value), LogLevel.DEBUG)


def Test_DB_NotoriousHunt():
    stageDB = StageDatabase.GetInstance()

    Logger.Log("=====asd2", LogLevel.DEBUG)
    asd2 = stageDB.GetByIDs(StageType.NOTORIOUS_HUNT, 1)
    Logger.Log(f"{asd2.id}: {asd2.name}", LogLevel.DEBUG)

    Logger.Log("=====asd3", LogLevel.DEBUG)
    asd3 = stageDB.GetAllNamesByTypeID(StageType.NOTORIOUS_HUNT)
    for id_, value in enumerate(asd3, start=1):
        Logger.Log(f"{id_}: {value}", LogLevel.DEBUG)

    Logger.Log("=====asd5", LogLevel.DEBUG)
    asd5 = stageDB.GetByTypeID(StageType.NOTORIOUS_HUNT)
    for value in asd5.values():
        Logger.Log(f"{value.id}: {value.name}", LogLevel.DEBUG)
