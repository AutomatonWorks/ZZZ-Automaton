from automaton_commons.LibCommon import HoldClick, SendKey
from automaton_commons.screen.input.GameInput import MouseClick
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Sleep, TickCount
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.battle.teams.Team import Team
from zzz_automaton.utils.hotkeys.Key import Key


# Remielle flies off-field (Phase Flow) while Phoenix and Velina apply anomalies that fill her 3 balls.
# Whenever her balls are full she is swapped in: ult, charged Luminize, then hold E to fly away again.
class Team_Remielle(LibBattle):

    CHARGE_MS = 1500
    HOLD_SKILL_MS = 800
    VELINA_WAIT_MS = 1000
    PHOENIX_CHARGE_MS = 1000
    REMIELLE_HOLD_TO_SWITCH_MS = 2200
    AUTO_ATTACK_MS = 5000
    LAST_RESORT_MS = 1500
    REMIELLE_INTRO_MS = 1000
    EMPTY_VARIATION = 20

    @classmethod
    def GetCallbacks(cls):
        return {
            "charOrder": [Team.DPS.REMIELLE, Team.SUPPORT.PHOENIX, Team.SUPPORT.VELINA],
            "startChar": Team.DPS.REMIELLE,
            "initialBuffs": cls.InitialBuffs,
            "combatLoop": cls.CombatLoop,
        }

    @classmethod
    def InitialBuffs(cls):
        Logger.Log("INITIAL BUFFS ----- Remielle opener", LogLevel.DEBUG)
        cls.RemielleTurn()

    # Team bar order follows the field: with Phoenix on field Remielle is the 2nd off-field slot, with Velina the 1st
    @classmethod
    def CombatLoop(cls):
        if not cls.IsInBattle(25):
            cls.SkipChainAttack()
            return
        cls.SwitchTo(Team.SUPPORT.PHOENIX)
        if not cls.IsInBattle(25):
            return
        if not cls.PhoenixSkill():
            cls.AutoAttack("Phoenix", cls.LAST_RESORT_MS)
        if cls.TryRemielle(Team.OFF_FIELD_2):
            return
        cls.SwitchTo(Team.SUPPORT.VELINA)
        if not cls.IsInBattle(25):
            return
        if not cls.VelinaSkill():
            cls.AutoAttack("Velina", cls.LAST_RESORT_MS)
        if cls.TryRemielle(Team.OFF_FIELD_1):
            return
        cls.AutoAttack("Velina", cls.AUTO_ATTACK_MS)

    # Her swap-lock lifts once the balls are full, so she is only reachable then
    @classmethod
    def TryRemielle(cls, remielleSlot):
        if not cls.IsInBattle(25):
            return True
        if Team.DPS.OffFieldResource.REMIELLE_LAST_BALL_EMPTY[remielleSlot].Wait(50, cls.EMPTY_VARIATION):
            return False
        Logger.Log("BALLS FULL, SWAPPING IN ----- Remielle", LogLevel.DEBUG)
        cls.SwitchTo(Team.DPS.REMIELLE)
        Sleep(cls.REMIELLE_INTRO_MS)
        cls.RemielleTurn()
        return True

    @classmethod
    def RemielleTurn(cls):
        if cls.RemielleBallsFull() and cls.DoUlt("Remielle"):
            Sleep(50)
        if cls.RemielleBallsFull():
            Logger.Log("CHARGE ----- Remielle", LogLevel.DEBUG)
            HoldClick(cls.CHARGE_MS)
            Sleep(50)
        if not Team.DPS.ActiveResource.REMIELLE_BAR_END_EMPTY.Wait(50, cls.EMPTY_VARIATION):
            Logger.Log("HOLD SKILL ----- Remielle", LogLevel.DEBUG)
            SendKey(Key.SpecialAttack, cls.REMIELLE_HOLD_TO_SWITCH_MS)
            SendKey(Key.SwitchNext, 50)
            return
        Logger.Log("SKILL x2 ----- Remielle", LogLevel.DEBUG)
        SendKey(Key.SpecialAttack, 50)
        Sleep(150)
        SendKey(Key.SpecialAttack, 50)
        Sleep(150)
        cls.AutoAttack("Remielle", cls.LAST_RESORT_MS)

    @classmethod
    def RemielleBallsFull(cls):
        return not Team.DPS.ActiveResource.REMIELLE_LAST_BALL_EMPTY.Wait(50, cls.EMPTY_VARIATION)

    # Returns false when she had nothing to use, so the caller falls back to basic attacks
    @classmethod
    def PhoenixSkill(cls):
        if cls.DoUlt("Phoenix"):
            return True
        acted = False
        if not Team.SUPPORT.ActiveResource.PHOENIX_PYRE_90_EMPTY.Wait(50, cls.EMPTY_VARIATION):
            Logger.Log("CHARGE ----- Phoenix", LogLevel.DEBUG)
            HoldClick(cls.PHOENIX_CHARGE_MS)
            Sleep(50)
            acted = True
        # Two energy skills earn an Ascension, which pays for the next skill
        if not Team.SUPPORT.ActiveResource.PHOENIX_ASCENSION_EMPTY.Wait(50, cls.EMPTY_VARIATION):
            Logger.Log("FREE SKILL ----- Phoenix", LogLevel.DEBUG)
            SendKey(Key.SpecialAttack, 50)
            Sleep(100)
            acted = True
        elif Team.Energy.Check(Team.ON_FIELD):
            Logger.Log("SKILL ----- Phoenix", LogLevel.DEBUG)
            SendKey(Key.SpecialAttack, 50)
            Sleep(100)
            acted = True
        return acted

    # Returns false when she had nothing to use, so the caller falls back to basic attacks
    @classmethod
    def VelinaSkill(cls):
        if cls.DoUlt("Velina"):
            return True
        acted = False
        if not Team.SUPPORT.ActiveResource.VELINA_WINDBLOOM_90_EMPTY.Wait(50, cls.EMPTY_VARIATION):
            Logger.Log("HOLD SKILL ----- Velina", LogLevel.DEBUG)
            SendKey(Key.SpecialAttack, cls.HOLD_SKILL_MS)
            Sleep(cls.VELINA_WAIT_MS)
            acted = True
        if Team.Energy.Check(Team.ON_FIELD):
            Logger.Log("SKILL ----- Velina", LogLevel.DEBUG)
            SendKey(Key.SpecialAttack, 50)
            Sleep(100)
            acted = True
        return acted

    @classmethod
    def AutoAttack(cls, who, ms):
        Logger.Log("AUTO ATTACK ----- " + who, LogLevel.DEBUG)
        endTick = TickCount() + ms
        while (TickCount() < endTick) and cls.IsInBattle(25):
            if not cls.ReactToFlashes():
                MouseClick("left")
            Sleep(25)
