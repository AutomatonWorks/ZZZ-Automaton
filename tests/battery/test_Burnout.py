"""Burnout Mode comes from the downloaded calendar's "burnout" phases, not from the stage list."""

import json
import os
import time

from automaton_commons.utils.calendar.EventCalendar import EventCalendar
from automaton_commons.utils.storage.FileHelper import FileHelper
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
    assert names[:2] == ["[Burnout] Rewritten - Blasphemer", "Conqueror"]
    assert stageDB.GetMaxUnitsPerRun(StageType.EXPERT_CHALLENGE, 17) == 2
    assert stageDB.GetMaxUnitsPerRun(StageType.EXPERT_CHALLENGE, 15) == 1


def test_OnlyExpertChallengesTakeBurnout(host, stageDB):
    WriteCalendar([Phase(4, -HOUR, DAY)])

    assert stageDB.GetMaxUnitsPerRun(StageType.EXPERT_CHALLENGE, 4) == 2
    assert not any(name.startswith(stageDB.BURNOUT) for name in stageDB.GetAllNamesByTypeID(StageType.AREA_PATROL))


def test_AStageListReadsTheCalendarOnce(host, stageDB, monkeypatch):
    WriteCalendar([Phase(17, -HOUR, DAY)])
    reads = []
    load = EventCalendar.Load
    monkeypatch.setattr(EventCalendar, "Load", staticmethod(lambda: reads.append(1) or load()))

    stageDB.GetAllNamesByTypeID(StageType.EXPERT_CHALLENGE)
    stageDB.GetAllNamesByTypeID(StageType.EXPERT_CHALLENGE)
    assert len(reads) == 1


def test_ACalendarReplacedAfterTheFirstReadCounts(host, stageDB):
    WriteCalendar([Phase(17, -HOUR, DAY)])
    assert stageDB.GetMaxUnitsPerRun(StageType.EXPERT_CHALLENGE, 17) == 2

    WriteCalendar([Phase(16, -HOUR, DAY)])
    path = FileHelper.GetCalendarFileLocation()
    os.utime(path, ns=(os.stat(path).st_atime_ns, os.stat(path).st_mtime_ns + 1_000_000))  # a new download
    assert stageDB.GetMaxUnitsPerRun(StageType.EXPERT_CHALLENGE, 17) == 1
    assert stageDB.GetMaxUnitsPerRun(StageType.EXPERT_CHALLENGE, 16) == 2
