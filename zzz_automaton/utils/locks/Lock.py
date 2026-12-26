from datetime import datetime

from automaton_commons.utils.calendar.EventCalendar import EventCalendar
from automaton_commons.utils.locks.LockCore import LockCore, LockDef
from yorha import ParseTimestamp
from zzz_automaton.types.State import State
from zzz_automaton.utils.config.GameIni import GameIni


# ==============================================
# Lock system
# ==============================================
class _PatchLock(LockDef):
    def NextUnlock(self, lockedAt, account=""):
        calendar = EventCalendar.Load()
        if calendar:
            patch = calendar["patch"]
            if patch.get("start", 0) <= ParseTimestamp(lockedAt).timestamp() < patch["end"]:
                return datetime.fromtimestamp(patch["end"]).strftime("%Y%m%d%H%M%S")
        # Retry at daily reset if the local calendar hasn't caught up yet.
        return super().NextUnlock(lockedAt, account)


class Lock(LockCore):
    NEW_PATCH_BP = "NewPatchBP"
    DAILIES = "Dailies"
    RIDU_WEEKLY = "RiduWeekly"
    TEMPLE = "SuibianTemple"
    BOUNTY = "Bounty"
    HOLLOW_ZERO = "HollowZero"
    OUTPOSTS = "Outposts"

    DEFINITIONS = [
        _PatchLock(NEW_PATCH_BP, LockDef.DAILY, {"internal": True, "devIgnorable": False}),
        LockDef(DAILIES),
        LockDef(RIDU_WEEKLY),
        LockDef(TEMPLE, LockDef.COOLDOWN, {"hours": 20}),
        LockDef(BOUNTY, LockDef.DAILY, {"internal": True}),
        LockDef(HOLLOW_ZERO, LockDef.WEEKLY),
        LockDef(OUTPOSTS, LockDef.WEEKLY),
    ]

    @classmethod
    def IsAvailable(cls, lockId):
        return lockId != cls.TEMPLE or GameIni.IsDailiesAreaWaifei()

    @staticmethod
    def CanRunWithoutDailies():
        gameState = State.GetInstance()
        return (not gameState.IsInteractiveAuto()) or (gameState.IsInteractiveAuto() and Lock.IsLocked(Lock.DAILIES))

    @staticmethod
    def CanRunWithDailies():
        gameState = State.GetInstance()
        return gameState.IsInteractiveAuto() and Lock.IsUnlocked(Lock.DAILIES)
