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
    # Logger.Log("=====asd1", LogLevel.DEBUG)
    # asd1 = gameState.GetStageNameByID(StageType.NOTORIOUS_HUNT, 1)
    # Logger.Log(asd1)

    stageDB = StageDatabase.GetInstance()

    Logger.Log("=====asd2", LogLevel.DEBUG)
    asd2 = stageDB.GetByIDs(StageType.NOTORIOUS_HUNT, 1)
    Logger.Log(f"{asd2.id}: {asd2.name}", LogLevel.DEBUG)

    # Logger.Log("=====asd4", LogLevel.DEBUG)
    # asd4 = GetNotoriousHuntIndex(8)
    # Logger.Log(asd4)

    Logger.Log("=====asd3", LogLevel.DEBUG)
    asd3 = stageDB.GetAllNamesByTypeID(StageType.NOTORIOUS_HUNT)
    for id_, value in enumerate(asd3, start=1):
        Logger.Log(f"{id_}: {value}", LogLevel.DEBUG)

    Logger.Log("=====asd5", LogLevel.DEBUG)
    asd5 = stageDB.GetByTypeID(StageType.NOTORIOUS_HUNT)
    for value in asd5.values():
        Logger.Log(f"{value.id}: {value.name}", LogLevel.DEBUG)


def Test2():
    # out = ""
    # out += "# ====================================================================================================\n"
    # out += "# STAGE IDS \n"
    # out += "# ====================================================================================================\n\n"

    # # for value in stageDB.GetAll():
    # for stageTypeID, stages in STAGES_MAP.items():
    #     if stageTypeID == StageType.EXPERT_CHALLENGE:
    #         continue

    #     out += f"# [{stageTypeID}] {stageTypeDB.GetNameByID(stageTypeID)}\n"

    #     line = "# "
    #     col = 0
    #     pad = 30  # column width

    #     stageNum = 1
    #     for stageID, stage in stages.items():
    #         try:
    #             name = stage[2]
    #         except IndexError:
    #             name = stage[0]
    #         line += f"({stageNum}) {name}" + " " * (pad - len(name))
    #         stageNum += 1
    #         col += 1

    #         if col >= 3:
    #             out += line + "\n"
    #             line = "# "
    #             col = 0

    #     if line.strip() != "#":
    #         out += line.rstrip(" ") + "\n"

    #     out += "\n"

    # out += "# ====================================================================================================\n"
    # out +=

    # Logger.Log(out)
    pass


def Test1():
    # stageTypeDB = StageTypeDatabase.GetInstance()
    # stageDB = StageDatabase.GetInstance()
    # gameState = State.GetInstance()

    # Test2()

    # Logger.Log("=====asd1", LogLevel.DEBUG)
    # out = ""
    # out += "# ====================================================================================================\n"
    # out += "# STAGE IDS \n"
    # out += "# ====================================================================================================\n\n"

    # for value in stageTypeDB.GetAll():
    #     stageTypeID = value.id
    #     if stageTypeID == StageType.EXPERT_CHALLENGE:
    #         continue

    #     out += f"# [{stageTypeID}] {value.name}\n"

    #     line = "# "
    #     col = 0
    #     pad = 30  # column width

    #     stageNum = 1
    #     stages = stageDB.GetByTypeID(stageTypeID, True)
    #     for value in stages.values():
    #         stageID = value.id
    #         stage = value.name

    #         if hasattr(value, "shortName"):
    #             name = value.shortName
    #         else:
    #             name = value.name
    #         line += f"({stageNum}) {name}" + " " * (pad - len(name))
    #         stageNum += 1
    #         col += 1

    #         if col >= 3:
    #             out += line + "\n"
    #             line = "# "
    #             col = 0
    #     if line.strip() != "#":
    #         out += line.rstrip(" ") + "\n"

    #     out += "\n"

    # out += "# ====================================================================================================\n"
    # out +=

    # Logger.Log(out, LogLevel.INFO)

    # asd1 = gameState.GetStageNameByID(StageType.NOTORIOUS_HUNT, 1)
    # Logger.Log(asd1)

    # Logger.Log("=====asd2", LogLevel.DEBUG)
    # asd2 = stageDB.GetByIDs(StageType.NOTORIOUS_HUNT, 1)
    # Logger.Log(f"{asd2.id}: {asd2.name}")

    # Logger.Log("=====asd4", LogLevel.DEBUG)
    # asd4 = GetNotoriousHuntIndex(8)
    # Logger.Log(asd4)

    # Logger.Log("=====asd3", LogLevel.DEBUG)
    # asd3 = gameState.GetStageNameListByID(StageType.NOTORIOUS_HUNT)
    # for id_, value in enumerate(asd3, start=1):
    #     Logger.Log(f"{id_}: {value}")

    # Logger.Log("=====asd5", LogLevel.DEBUG)
    # asd5 = stageDB.GetByTypeID(StageType.NOTORIOUS_HUNT)
    # for value in asd5.values():
    #     Logger.Log(f"{value.id}: {value.name}")
    # arr    = stageTypeDB.GetNames()
    # for st in arr:
    #     Logger.Log(st)
    # Logger.Log(arr.id)
    # arr    = stageDB.GetByTypeAndID(StageType.NOTORIOUS_HUNT, 1)
    # arr    = stageDB.GetByType(StageType.NOTORIOUS_HUNT)
    # for type_ in arr:
    #     Logger.Log(stageDB.ToString(type_))
    pass
