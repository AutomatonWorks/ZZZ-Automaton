from automaton_commons.utils.LockCore import LockCore, LockDef
from zzz_automaton.types.State import State
from zzz_automaton.utils.GameIni import GameIni


# ==============================================
# Lock system
# ==============================================
class Lock(LockCore):
    DAILIES = "Dailies"
    RIDU_WEEKLY = "RiduWeekly"
    TEMPLE = "SuibianTemple"
    BOUNTY = "Bounty"
    HOLLOW_ZERO = "HollowZero"
    OUTPOSTS = "Outposts"

    DEFINITIONS = [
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
