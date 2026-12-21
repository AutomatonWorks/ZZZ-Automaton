import json
import os
import tempfile

from automaton_commons.LibCommon import ServerTime
from automaton_commons.utils.config.SettingsCache import SettingsCache
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.locks.LockCore import LockCore, LockDef
from automaton_commons.utils.login.AccountSettings import AccountSettings
from automaton_commons.utils.storage.FileHelper import FileHelper
from yorha import ANow, DateAdd, DateDiff, FormatTime, ParseTimestamp, TickCount
from zzz_automaton.Constants import Ini
from zzz_automaton.utils.calendar.ResetRules import ResetRules
from zzz_automaton.utils.locks.Lock import Lock


# Locks of the test suite, so the game's DEFINITIONS and the real Locks.json stay untouched.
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


class LockTest:
    passed = 0
    failed = 0

    @staticmethod
    def TestLocksStatus():
        for lockDef in Lock.DEFINITIONS:
            Logger.Log(f"{lockDef.id} lock: " + ("Unlocked" if Lock.IsUnlocked(lockDef.id) else "Locked"), LogLevel.DEBUG)

    # Returns "passed/total"; failures are logged as errors.
    @classmethod
    def RunAll(cls):
        Logger.Log("========== LOCK TEST SUITE ==========", LogLevel.INFO)
        cls.passed = 0
        cls.failed = 0

        cls.Test_DailyResets()
        cls.Test_WeeklyReset()
        cls.Test_CooldownLock()
        cls.Test_GameDefinitions()
        cls._WithTempLocksFile("Test_LockFileState")
        cls._WithTempLocksFile("Test_Quota")
        cls._WithTempLocksFile("Test_UpdateMigratesOldFile")

        summary = f"{cls.passed}/{cls.passed + cls.failed}"
        Logger.Log(f"========== END OF LOCK TEST SUITE: {summary} passed ==========", LogLevel.INFO)
        return summary

    # Times are server times, so the cases hold for any account region. Reset is at ResetRules.HOUR (04:00).
    @classmethod
    def Test_DailyResets(cls):
        lockDef = LockTestLocks.Def_(LockTestLocks.DAILY)
        cases = [
            ["Yesterday 23:00 -> Today 07:00", -1, "230000", 0, "070000", True],
            ["Today 03:00 -> Today 07:00", 0, "030000", 0, "070000", True],
            ["Today 07:00 -> Today 17:00", 0, "070000", 0, "170000", False],
            ["Yesterday 14:00 -> Today 07:00", -1, "140000", 0, "070000", True],
            ["Today 05:00 -> Today 05:01", 0, "050000", 0, "050100", False],
            ["Today 04:01 -> Today 07:01", 0, "040100", 0, "070100", False],
            ["Today 03:55 -> Today 07:01", 0, "035500", 0, "070100", True],
            ["Today 04:00 -> Tomorrow 03:59", 0, "040000", 1, "035900", False],
            ["Today 04:00 -> Tomorrow 04:00", 0, "040000", 1, "040000", True],
        ]
        for name, lockedDay, lockedTime, nowDay, nowTime, expected in cases:
            lockedAt = cls._ServerDay(lockedDay, lockedTime)
            now = cls._ServerDay(nowDay, nowTime)
            cls._Check("Daily " + name, cls._UnlockedAt(lockDef, lockedAt, now), expected)

    @classmethod
    def Test_WeeklyReset(cls):
        lockDef = LockTestLocks.Def_(LockTestLocks.WEEKLY)
        lockedAt = cls._ServerDay(0, "120000")
        unlocksAt = ServerTime.ToServer(lockDef.NextUnlock(lockedAt))
        cls._Check("Weekly unlocks on the week start day", cls._WeekDay(unlocksAt), ResetRules.WEEK_START)
        cls._Check("Weekly unlocks at the reset hour", FormatTime(unlocksAt, "HHmmss"), f"{ResetRules.HOUR:02}0000")
        daysAhead = DateDiff(unlocksAt, ServerTime.ToServer(lockedAt), "Days")
        cls._Check("Weekly unlocks within 7 days", (daysAhead >= 0) and (daysAhead < 7), True)
        oneMinuteBefore = DateAdd(lockDef.NextUnlock(lockedAt), -1, "Minutes")
        cls._Check("Weekly locked one minute before", cls._UnlockedAt(lockDef, lockedAt, oneMinuteBefore), False)

    @classmethod
    def Test_CooldownLock(cls):
        lockDef = LockTestLocks.Def_(LockTestLocks.COOLDOWN)
        lockedAt = cls._ServerDay(0, "100000")
        cls._Check("Cooldown 20h locked after 19:59", cls._UnlockedAt(lockDef, lockedAt, DateAdd(lockedAt, 1199, "Minutes")), False)
        cls._Check("Cooldown 20h unlocked after 20:00", cls._UnlockedAt(lockDef, lockedAt, DateAdd(lockedAt, 20, "Hours")), True)

    @classmethod
    def Test_GameDefinitions(cls):
        for id_ in [Lock.DAILIES, Lock.RIDU_WEEKLY, Lock.TEMPLE, Lock.BOUNTY, Lock.HOLLOW_ZERO, Lock.OUTPOSTS]:
            cls._Check(f"Game lock {id_} is declared", Lock.Def_(id_).id, id_)
        cls._Check("Temple is a 20h cooldown", Lock.Def_(Lock.TEMPLE).cooldownHours, 20)
        cls._Check("Hollow Zero is weekly", Lock.Def_(Lock.HOLLOW_ZERO).reset, LockDef.WEEKLY)
        catalog = json.dumps(Lock.CatalogJson())
        cls._Check("Catalog parses as JSON", len(json.loads(catalog)), len(Lock.DEFINITIONS))

    @classmethod
    def Test_LockFileState(cls):
        id_ = LockTestLocks.DAILY
        cls._Check("No file: unlocked", LockTestLocks.IsUnlocked(id_), True)

        LockTestLocks.UpdateLock(id_)
        node = cls._ReadNode(id_)
        cls._Check("UpdateLock: locked", LockTestLocks.IsLocked(id_), True)
        cls._Check("UpdateLock: unlocks at the next reset", node["unlocks_at"], LockTestLocks.Def_(id_).NextUnlock(node["locked_at"]))
        cls._Check("UpdateLock: history entry", node["history"][-1]["action"], "lock")

        LockTestLocks.SetIgnored(id_, True)
        cls._Check("Ignored: unlocked", LockTestLocks.IsUnlocked(id_), True)
        with open(FileHelper.GetLocksFileLocation(), encoding="utf-8") as file:
            cls._Check("Ignored: written as JSON true", '"ignore_enabled": true' in file.read(), True)
        LockTestLocks.SetIgnored(id_, False)
        cls._Check("Unignored: locked again", LockTestLocks.IsLocked(id_), True)

        LockTestLocks.ReleaseLock(id_)
        cls._Check("ReleaseLock: unlocked", LockTestLocks.IsUnlocked(id_), True)

        LockTestLocks.UpdateLock(LockTestLocks.DAILY)
        LockTestLocks.UpdateLock(LockTestLocks.COOLDOWN)
        LockTestLocks.ReleaseAllLocks()
        cls._Check("ReleaseAllLocks: daily unlocked", LockTestLocks.IsUnlocked(LockTestLocks.DAILY), True)
        cls._Check("ReleaseAllLocks: cooldown unlocked", LockTestLocks.IsUnlocked(LockTestLocks.COOLDOWN), True)

        LockTestLocks.UpdateLock(id_)
        cls._EditNode(id_, "unlocks_at", DateAdd(ANow(), -1, "Minutes"))
        cls._Check("Expired lock: unlocked", LockTestLocks.IsUnlocked(id_), True)

        try:
            LockTestLocks.UpdateLock("NotALock")
            cls._Check("Unknown lock throws", False, True)
        except ValueError:
            cls._Check("Unknown lock throws", True, True)

    @classmethod
    def Test_Quota(cls):
        id_ = LockTestLocks.QUOTA
        LockTestLocks.UpdateLock(id_)
        node = cls._ReadNode(id_)
        cls._Check("Quota 1/3: count", LockTestLocks.count(id_), 1)
        cls._Check("Quota 1/3: locked until the daily reset", node["unlocks_at"], LockTestLocks.Def_(id_).NextUnlock(node["locked_at"]))

        LockTestLocks.UpdateLock(id_)
        LockTestLocks.UpdateLock(id_)
        LockTestLocks.UpdateLock(id_)
        node = cls._ReadNode(id_)
        cls._Check("Quota 3/3: count stops at the max", LockTestLocks.count(id_), 3)
        cls._Check("Quota 3/3: held until the quota period ends", node["unlocks_at"], node["count_resets_at"])

        LockTestLocks.SetCount(id_, 2)
        cls._Check("Quota back to 2/3: lock held by the quota frees", LockTestLocks.IsUnlocked(id_), True)

        LockTestLocks.SetCount(id_, 0)
        cls._Check("Quota 0: counter period cleared", cls._ReadNode(id_)["count_resets_at"], "")

        try:
            LockTestLocks.SetCount(LockTestLocks.DAILY, 1)
            cls._Check("SetCount without quota throws", False, True)
        except ValueError:
            cls._Check("SetCount without quota throws", True, True)

    @classmethod
    def Test_UpdateMigratesOldFile(cls):
        account = str(AccountSettings.GetActive())
        old = {"version": 1, "accounts": {account: {
            LockTestLocks.DAILY: {"locked_at": "", "unlocks_at": "", "ignored": 1, "stale_key": "x"},
            "RemovedLock": {"locked_at": "", "unlocks_at": ""}}}}
        with open(FileHelper.GetLocksFileLocation(), "a", encoding="utf-8", newline="") as file:
            file.write(json.dumps(old))

        LockTestLocks.Update()
        root = LockTestLocks._Load()
        locks = root["accounts"][account]
        node = locks[LockTestLocks.DAILY]
        cls._Check("Update: version raised", root["version"], LockCore.VERSION)
        cls._Check("Update: ignored -> ignore_enabled", ("ignore_enabled" in node) and (node["ignore_enabled"] == 1), True)
        cls._Check("Update: unknown keys dropped", ("stale_key" in node) or ("ignored" in node), False)
        cls._Check("Update: missing keys added", ("count" in node) and ("history" in node) and ("definition" in node), True)
        cls._Check("Update: undeclared lock removed", "RemovedLock" in locks, False)

    # Points Locks.json at a temp file for the length of one test, and puts the real path back after.
    @classmethod
    def _WithTempLocksFile(cls, testName):
        tempFile = os.path.join(tempfile.gettempdir(), f"ZZZ-LockTest-{TickCount()}.json")
        original = vars(FileHelper)["GetLocksFileLocation"]
        FileHelper.GetLocksFileLocation = staticmethod(lambda: tempFile)
        try:
            if cls._LocksIgnoredByConf():
                Logger.Log(f"[Dev] ignore_locks=1 makes every lock read as unlocked: skipping {testName}", LogLevel.WARN)
                return
            getattr(cls, testName)()
        except Exception as err:
            cls._Check(f"{testName} ran without errors: {err}", False, True)
        finally:
            FileHelper.GetLocksFileLocation = original
            if os.path.exists(tempFile):
                os.remove(tempFile)

    @staticmethod
    def _LocksIgnoredByConf():
        return str(SettingsCache.Read(FileHelper.GetConfFileLocation(), Ini.Config.Section.DEV, "ignore_locks", 0)) == "1"

    # Same rule as LockCore._IsHeld: a lock taken at lockedAt holds until NextUnlock.
    @staticmethod
    def _UnlockedAt(lockDef, lockedAt, now):
        return now >= lockDef.NextUnlock(lockedAt)

    # A local stamp for server day today+dayOffset at HHmmss.
    @staticmethod
    def _ServerDay(dayOffset, hhmmss):
        serverDay = FormatTime(DateAdd(ServerTime.ToServer(ANow()), dayOffset, "Days"), "yyyyMMdd")
        return ServerTime.ToLocal(serverDay + hhmmss)

    # FormatTime's WDay: 1 is Sunday, like ResetRules.WEEK_START.
    @staticmethod
    def _WeekDay(stamp):
        return (ParseTimestamp(stamp).isoweekday() % 7) + 1

    @staticmethod
    def _ReadNode(id_):
        return LockTestLocks._Load()["accounts"][str(AccountSettings.GetActive())][id_]

    @staticmethod
    def _EditNode(id_, key, value):
        root = LockTestLocks._Load()
        root["accounts"][str(AccountSettings.GetActive())][id_][key] = value
        LockTestLocks._Save(root)

    @classmethod
    def _Check(cls, name, actual, expected):
        if actual == expected:
            cls.passed += 1
            Logger.Log("PASS " + name, LogLevel.INFO)
            return
        cls.failed += 1
        Logger.Log(f"FAIL {name}: expected [{expected}], got [{actual}]", LogLevel.ERROR)
