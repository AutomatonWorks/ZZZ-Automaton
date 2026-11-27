"""LockTest.ahk2: reset rules of daily, weekly and cooldown locks, the game's lock table and the Locks.json state."""

import json

import pytest

from automaton_commons.LibCommon import ServerTime
from automaton_commons.utils.FileHelper import FileHelper
from automaton_commons.utils.IniFile import IniWrite
from automaton_commons.utils.LockCore import LockCore, LockDef
from yorha import ANow, DateAdd, DateDiff, FormatTime, ParseTimestamp
from zzz_automaton.Constants import Ini
from zzz_automaton.utils.Lock import Lock
from zzz_automaton.utils.ResetRules import ResetRules

# A Tuesday, so a weekly reset is days away
SERVER_DAY = "20261124"


class LockTestLocks(LockCore):
    DAILY = "TestDaily"
    WEEKLY = "TestWeekly"
    COOLDOWN = "TestCooldown"
    QUOTA = "TestQuota"

    DEFINITIONS = [
        LockDef(DAILY),
        LockDef(WEEKLY, LockDef.WEEKLY),
        LockDef(COOLDOWN, LockDef.COOLDOWN, {"hours": 20}),
        LockDef(QUOTA, LockDef.DAILY, {"quota": 3, "quotaPeriod": LockDef.WEEKLY}),
    ]


@pytest.fixture
def locks(host, utcLocal):
    return LockTestLocks


def ServerDay(dayOffset, hhmmss):
    """The local stamp of server day SERVER_DAY + dayOffset at hhmmss."""
    return ServerTime.ToLocal(DateAdd(SERVER_DAY + hhmmss, dayOffset, "Days"))


def UnlockedAt(lockDef, lockedAt, now):
    return now >= lockDef.NextUnlock(lockedAt)


def ReadNode(id_):
    with open(FileHelper.GetLocksFileLocation(), encoding="utf-8") as file:
        return json.load(file)["accounts"]["0"][id_]


def EditNode(id_, key, value):
    path = FileHelper.GetLocksFileLocation()
    with open(path, encoding="utf-8") as file:
        root = json.load(file)
    root["accounts"]["0"][id_][key] = value
    with open(path, "w", encoding="utf-8") as file:
        json.dump(root, file)


def AhkWeekDay(stamp):
    """AHK's WDay: 1 is Sunday."""
    return ((ParseTimestamp(stamp).weekday() + 1) % 7) + 1


@pytest.mark.parametrize(("lockedDay", "lockedTime", "nowDay", "nowTime", "unlocked"), [
    (-1, "230000", 0, "070000", True),
    (0, "030000", 0, "070000", True),
    (0, "070000", 0, "170000", False),
    (-1, "140000", 0, "070000", True),
    (0, "050000", 0, "050100", False),
    (0, "040100", 0, "070100", False),
    (0, "035500", 0, "070100", True),
    (0, "040000", 1, "035900", False),
    (0, "040000", 1, "040000", True),
], ids=["yesterday23-today07", "today03-today07", "today07-today17", "yesterday14-today07", "today05-today0501",
        "today0401-today0701", "today0355-today0701", "today04-tomorrow0359", "today04-tomorrow04"])
def test_DailyLockFreesAtTheServerReset(locks, lockedDay, lockedTime, nowDay, nowTime, unlocked):
    lockDef = locks.Def_(locks.DAILY)
    assert UnlockedAt(lockDef, ServerDay(lockedDay, lockedTime), ServerDay(nowDay, nowTime)) is unlocked


def test_WeeklyLockFreesAtTheNextWeekStartReset(locks):
    lockDef = locks.Def_(locks.WEEKLY)
    lockedAt = ServerDay(0, "120000")
    unlocksAt = ServerTime.ToServer(lockDef.NextUnlock(lockedAt))

    assert AhkWeekDay(unlocksAt) == ResetRules.WEEK_START
    assert FormatTime(unlocksAt, "HHmmss") == f"{ResetRules.HOUR:02d}0000"
    assert 0 <= DateDiff(unlocksAt, ServerTime.ToServer(lockedAt), "Days") < 7
    assert not UnlockedAt(lockDef, lockedAt, DateAdd(lockDef.NextUnlock(lockedAt), -1, "Minutes"))


def test_CooldownLockHoldsForItsHours(locks):
    lockDef = locks.Def_(locks.COOLDOWN)
    lockedAt = ServerDay(0, "100000")

    assert not UnlockedAt(lockDef, lockedAt, DateAdd(lockedAt, 1199, "Minutes"))
    assert UnlockedAt(lockDef, lockedAt, DateAdd(lockedAt, 20, "Hours"))


def test_GameDeclaresItsLocks():
    for id_ in [Lock.DAILIES, Lock.RIDU_WEEKLY, Lock.TEMPLE, Lock.BOUNTY, Lock.HOLLOW_ZERO, Lock.OUTPOSTS]:
        assert Lock.Def_(id_).id == id_
    assert Lock.Def_(Lock.TEMPLE).reset == LockDef.COOLDOWN
    assert Lock.Def_(Lock.TEMPLE).cooldownHours == 20
    assert Lock.Def_(Lock.HOLLOW_ZERO).reset == LockDef.WEEKLY
    assert len(json.loads(json.dumps(Lock.CatalogJson()))) == len(Lock.DEFINITIONS)


def test_LockFileStateFollowsLockIgnoreAndRelease(locks):
    id_ = locks.DAILY
    assert locks.IsUnlocked(id_)

    locks.UpdateLock(id_)
    node = ReadNode(id_)
    assert locks.IsLocked(id_)
    assert node["unlocks_at"] == locks.Def_(id_).NextUnlock(node["locked_at"])
    assert node["history"][-1]["action"] == "lock"

    locks.SetIgnored(id_, True)
    assert locks.IsUnlocked(id_)
    with open(FileHelper.GetLocksFileLocation(), encoding="utf-8") as file:
        assert '"ignore_enabled": true' in file.read()
    locks.SetIgnored(id_, False)
    assert locks.IsLocked(id_)

    locks.ReleaseLock(id_)
    assert locks.IsUnlocked(id_)


def test_ReleaseAllLocksFreesEveryLock(locks):
    locks.UpdateLock(locks.DAILY)
    locks.UpdateLock(locks.COOLDOWN)
    locks.ReleaseAllLocks()
    assert locks.IsUnlocked(locks.DAILY)
    assert locks.IsUnlocked(locks.COOLDOWN)


def test_ExpiredLockReadsAsUnlocked(locks):
    locks.UpdateLock(locks.DAILY)
    EditNode(locks.DAILY, "unlocks_at", DateAdd(ANow(), -1, "Minutes"))
    assert locks.IsUnlocked(locks.DAILY)


def test_UnknownLockThrows(locks):
    with pytest.raises(ValueError):
        locks.UpdateLock("NotALock")


def test_SetCountWithoutQuotaThrows(locks):
    with pytest.raises(ValueError):
        locks.SetCount(locks.DAILY, 1)


def test_IgnoreLocksInTheConfUnlocksEverything(locks):
    locks.UpdateLock(locks.DAILY)
    IniWrite(1, FileHelper.GetConfFileLocation(), Ini.Config.Section.DEV, "ignore_locks")
    assert locks.IsUnlocked(locks.DAILY)
