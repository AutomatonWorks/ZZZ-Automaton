"""Burnout Mode comes from the downloaded calendar's "burnout" phases, not from the stage list."""

import json
import time

from automaton_commons.utils.FileHelper import FileHelper
from zzz_automaton.types.StageTypeDatabase import StageType

HOUR = 3600
DAY = 86400


def Phase(stageID, startOffset, endOffset):
    now = int(time.time())
    return {"stage": stageID, "agents": [1601], "start": {"utc": now + startOffset}, "end": {"utc": now + endOffset}}


def WriteCalendar(phases):
    now = int(time.time())
    root = {"schema": 2, "game": "zzz", "version": "3.4", "revision": 1,
            "patch": {"start": now - (10 * DAY), "end": now + (30 * DAY)}, "upcoming": None,
            "events": [], "banners": [], "store": [], "bounties": [], "battlepass": [], "burnout": phases}
    with open(FileHelper.GetCalendarFileLocation(), "w", encoding="utf-8") as file:
        json.dump(root, file)


def test_NoCalendarMeansNoBurnout(host, stageDB):
    assert stageDB.GetMaxUnitsPerRun(StageType.EXPERT_CHALLENGE, 17) == 1
    assert not stageDB.GetAllNamesByTypeID(StageType.EXPERT_CHALLENGE)[0].startswith(stageDB.BURNOUT)


def test_TheRunningPhasesStagesAreBurnout(host, stageDB):
    WriteCalendar([Phase(15, -(2 * DAY), -HOUR), Phase(17, -HOUR, DAY), Phase(16, DAY, 2 * DAY)])

    names = stageDB.GetAllNamesByTypeID(StageType.EXPERT_CHALLENGE)
    assert names[:2] == ["[Burnout] Rewritten - Truvia", "Conqueror"]
    assert stageDB.GetMaxUnitsPerRun(StageType.EXPERT_CHALLENGE, 17) == 2
    assert stageDB.GetMaxUnitsPerRun(StageType.EXPERT_CHALLENGE, 15) == 1


def test_OnlyExpertChallengesTakeBurnout(host, stageDB):
    WriteCalendar([Phase(4, -HOUR, DAY)])

    assert stageDB.GetMaxUnitsPerRun(StageType.EXPERT_CHALLENGE, 4) == 2
    assert not any(name.startswith(stageDB.BURNOUT) for name in stageDB.GetAllNamesByTypeID(StageType.AREA_PATROL))
