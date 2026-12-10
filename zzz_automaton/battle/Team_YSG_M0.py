from automaton_commons.LibCommon import SendKey
from automaton_commons.utils import Logger as LoggerModule
from automaton_commons.utils.Logger import Logger, LogLevel
from yorha import Send, Sleep
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.battle.Team import Team
from zzz_automaton.battle.Team__Buffs import Team__Buffs
from zzz_automaton.battle.Team_YSG_Combos import Team_YSG_Combos
from zzz_automaton.utils.Key import Key


class Team_YSG_M0(LibBattle):

    # Covers the whole pulse of the full bar (deep orange to pale yellow); the blue fill never gets close
    FULL_VARIATION = 97
    # After her ult the HUD returns while she still floats and inputs are eaten; 250 lost the first E, 1800 was ~250 too long
    ULT_ENTRY_WAIT_MS = 1500
    ZHAO_EX_TRIES = 3
    # Zhao's entry animation swallows E/Q; wait this long after switching to her before acting
    ZHAO_ENTRY_WAIT_MS = 800

    # ENLIGHTENED_MIND_STATE = False

    @classmethod
    def GetCallbacks(cls):
        return {
            "charOrder": [Team.SUPPORT.SUNNA, Team.SUPPORT.ZHAO, Team.DPS.YSG],
            "startChar": Team.SUPPORT.SUNNA,
            "initialBuffs": cls.InitialBuffs,
            "combatLoop": cls.CombatLoop,
        }

    # BUFFS
    @classmethod
    def InitialBuffs(cls):
        Logger.Log("INITIAL BUFFS ----- Sunna Zhao", LogLevel.DEBUG)

        # Sunna
        Team__Buffs.DoSunnaBuff()
        SendKey(Key.SwitchNext, 50)
        # Zhao: right after Sunna's EX her Frostbite pixel misreads, so she always tries; Wellspring may eat the E
        Sleep(cls.ZHAO_ENTRY_WAIT_MS)
        cls.ZhaoEx()
        SendKey(Key.SwitchNext, 50)
        # Ye Shunguang
        # cls.ENLIGHTENED_MIND_STATE = True
        Sleep(100)

    # Called from YeShunguang after Enlightened Mind ends, or in normal state when a support is ready:
    # every Veil feeds her 3 Qingming Sword Force.
    # Supports ult whenever ready: each character has their own Decibel meter.
    @classmethod
    def RefreshBuffs(cls):
        Logger.Log("REFRESH BUFFS START", LogLevel.DEBUG)
        cls.WaitingForIsInBattle(100, 5000)

        # With YeShunguang on field Sunna is the 1st off-field slot and Zhao the 2nd
        if Team.Energy.Check(Team.OFF_FIELD_1):
            Logger.Log("REFRESH BUFFS ----- Sunna SKILL", LogLevel.DEBUG)
            cls.SwitchTo(Team.SUPPORT.SUNNA)
            Team__Buffs.DoSunnaBuffV2()
            # With Sunna on field Zhao is the 1st off-field slot and YeShunguang is behind her
            if cls.ZhaoCanHelp(Team.OFF_FIELD_1):
                cls.ZhaoTurn(Key.SwitchNext)
            else:
                cls.SwitchTo(Team.DPS.YSG, Key.SwitchPrevious)
        else:
            Logger.Log("REFRESH BUFFS ----- Sunna NO ENERGY", LogLevel.DEBUG)
            if cls.ZhaoCanHelp(Team.OFF_FIELD_2):
                cls.ZhaoTurn(Key.SwitchPrevious)

    # With YeShunguang on field: Sunna (1st off-field slot) has energy, or Zhao (2nd) has energy or a full bar
    @classmethod
    def SupportReady(cls):
        return (Team.Energy.Check(Team.OFF_FIELD_1)
                or Team.Energy.Check(Team.OFF_FIELD_2)
                or Team.SUPPORT.OffFieldResource.ZHAO_BAR_END_FULL[Team.OFF_FIELD_2].Wait(50, cls.FULL_VARIATION))

    # Full Frostbite opens Wellspring on her entry; with energy her EX also adds Frostbite for the next round
    @classmethod
    def ZhaoCanHelp(cls, slot):
        frostbiteFull = bool(Team.SUPPORT.OffFieldResource.ZHAO_BAR_END_FULL[slot].Wait(50, cls.FULL_VARIATION))
        hasEnergy = bool(Team.Energy.Check(slot))
        Logger.Log(f"REFRESH BUFFS ----- Zhao frostbite full: {int(frostbiteFull)} energy: {int(hasEnergy)}", LogLevel.DEBUG)
        return frostbiteFull or hasEnergy

    @classmethod
    def ZhaoTurn(cls, toZhaoKey):
        cls.SwitchTo(Team.SUPPORT.ZHAO, toZhaoKey)
        Sleep(cls.ZHAO_ENTRY_WAIT_MS)
        if not cls.DoUlt("ZHAO"):
            cls.ZhaoEx()
        cls.SwitchTo(Team.DPS.YSG)

    # Her EX and Wellspring keep going off field, so she leaves right away.
    # Entering with full Frostbite plays Wellspring first and eats E presses for ~4.5 s: few tries, then go.
    @classmethod
    def ZhaoEx(cls):
        for _ in range(cls.ZHAO_EX_TRIES):
            if not Team.Energy.Check(Team.ON_FIELD):
                return
            Logger.Log("SKILL ----- ZHAO", LogLevel.DEBUG)
            SendKey(Key.SpecialAttack, 50)
            Sleep(150)

    # This decision tree will choose what actions YeShunguang takes during the battle
    @classmethod
    def CombatLoop(cls):

        if not cls.IsInBattle(25):
            cls.SkipChainAttack()
            return

        if cls.IsCharacter(Team.DPS.YSG, 0, False):
            inNormalState = Team.DPS.ActiveResource.YSG_FRAME.Wait(25, 0, LoggerModule.LOG_WAIT)
            if Team.DPS.ActiveResource.YSG_FULL.Wait(50, 0, LoggerModule.LOG_WAIT) and (not inNormalState):
                Team_YSG_Combos.UltraCombo()
                cls.RefreshBuffs()
            elif Team.DPS.ActiveResource.YSG_FULL.Wait(25, 0, LoggerModule.LOG_WAIT):
                # Hold until successfully entering ysg state
                Logger.Log("NORMAL STATE HOLD ----- YeShunguang", LogLevel.DEBUG)
                Send("{LButton down}")
                while Team.DPS.ActiveResource.YSG_FRAME.Wait(50, 0, LoggerModule.LOG_WAIT):

                    Sleep(500)
                Send("{LButton up}")
                # Straight into the combo: back in the loop the HUD is mid-transition and Q would end Enlightened Mind
                if cls.IsInBattle(25):
                    Team_YSG_Combos.UltraCombo()
                    cls.RefreshBuffs()
            elif inNormalState and cls.DoUlt("YeShunguang"):
                # Her Ultimate enters Enlightened Mind; in Enlightened Mind Q would end it instead
                Team_YSG_Combos.UltraCombo(cls.ULT_ENTRY_WAIT_MS)
                cls.RefreshBuffs()
            elif inNormalState and cls.SupportReady():
                # Without this she only gets support Veils after a combo and builds Qingming alone for half a minute
                Logger.Log("NORMAL STATE SUPPORT TURN ----- YeShunguang", LogLevel.DEBUG)
                cls.RefreshBuffs()
            elif Team.Energy.Check(Team.ON_FIELD):
                Logger.Log("NORMAL STATE SKILL ----- YeShunguang", LogLevel.DEBUG)
                Sleep(50)
                SendKey(Key.SpecialAttack, 50)
                Sleep(150)
            elif cls.ReactToFlashes():
                Sleep(25)
            else:
                Logger.Log("Basic attacking as ----- YeShunguang", LogLevel.DEBUG)
                Team_YSG_Combos.Basic()
        else:
            Logger.Log(f"Not {Team.DPS.YSG.name}, switching character.", LogLevel.DEBUG)
            cls.SwitchTo(Team.DPS.YSG)
