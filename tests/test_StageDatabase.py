"""DBTest.ahk2: every stage type lists its stages and the Notorious Hunt lookups agree with each other."""

from zzz_automaton.types.StageTypeDatabase import StageType


def test_EveryStageTypeHasStagesThatDescribeThemselves(stageDB):
    for typeID in [StageType.AREA_PATROL, StageType.BASIC_MATERIAL, StageType.AGENT_PROMOTION,
                   StageType.WENGINE_MODIFICATION, StageType.AGENT_SKILL, StageType.NOTORIOUS_HUNT,
                   StageType.EXPERT_CHALLENGE]:
        stages = stageDB.GetByTypeID(typeID)
        assert stages, typeID
        for stageID, stage in stages.items():
            assert stage.id == stageID
            assert stageDB.ToString(stage).startswith(f"{stageID}: ")
            assert f"Type: [{typeID}: " in stageDB.ToString(stage)


def test_NotoriousHuntLookupsAgree(stageDB):
    first = stageDB.GetByIDs(StageType.NOTORIOUS_HUNT, 1)
    assert (first.id, first.name) == (1, "Newborn Dead End Butcher")

    stages = stageDB.GetByTypeID(StageType.NOTORIOUS_HUNT)
    names = stageDB.GetAllNamesByTypeID(StageType.NOTORIOUS_HUNT)
    assert names == [stages[stageID].name for stageID in sorted(stages, reverse=True)]


def test_UnknownStageIDsFindNothing(stageDB):
    assert stageDB.GetByIDs(StageType.NOTORIOUS_HUNT, 999) == ""
    assert stageDB.GetByIDs(0, 1) == ""
    assert stageDB.GetNameByID(StageType.NOTORIOUS_HUNT, 999) is None
