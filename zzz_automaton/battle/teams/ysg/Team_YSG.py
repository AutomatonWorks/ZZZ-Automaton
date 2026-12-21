from automaton_commons.LibCommon import SendKey
from automaton_commons.screen.input.GameInput import Send
from automaton_commons.utils.diagnostics import Logger as LoggerModule
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Sleep
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.battle.teams.Team import Team
from zzz_automaton.battle.teams.Team__Buffs import Team__Buffs
from zzz_automaton.battle.teams.ysg.Team_YSG_Combos import Team_YSG_Combos
from zzz_automaton.utils.hotkeys.Key import Key


class Team_YSG(LibBattle):

    ENLIGHTENED_MIND_STATE = False

    @classmethod
    def GetCallbacks(cls):
        return {
            "charOrder": [Team.SUPPORT.LUCIA, Team.SUPPORT.ZHAO, Team.DPS.YSG],
            "startChar": Team.SUPPORT.LUCIA,
            "initialBuffs": cls.InitialBuffs,
            "combatLoop": cls.CombatLoop,
        }

    # BUFFS
    @classmethod
    def InitialBuffs(cls):
        Logger.Log("INITIAL BUFFS ----- Lucia Zhao", LogLevel.DEBUG)

        Team__Buffs.DoLuciaBuff(False)

        cls.SwitchTo(Team.DPS.YSG)
        cls.ENLIGHTENED_MIND_STATE = True
        Sleep(100)

    @classmethod
    def RefreshBuffs(cls):
        Logger.Log("REFRESH BUFFS ----- Lucia Zhao", LogLevel.DEBUG)
        if Team.Energy.Check(Team.OFF_FIELD_1):
            Logger.Log("REFRESH BUFFS ----- Lucia", LogLevel.DEBUG)
            SendKey(Key.SwitchNext, 50)
            Team__Buffs.DoLuciaBuff(True)
        else:
            SendKey(Key.SwitchNext, 50)
            Sleep(300)

        if Team.Energy.Check(Team.OFF_FIELD_1):
            Logger.Log("REFRESH BUFFS ----- Zhao", LogLevel.DEBUG)
            SendKey(Key.SwitchNext, 50)
            Team__Buffs.DoZhaoBuff()
            Sleep(50)
        cls.SwitchTo(Team.DPS.YSG)
        cls.UpdateEnlightenedMindState()

    # This decision tree will choose what actions YeShunguang takes during the battle
    @classmethod
    def CombatLoop(cls):
        Logger.Log(f"Entering combat loop with state: {int(cls.ENLIGHTENED_MIND_STATE)}", LogLevel.DEBUG)

        if not cls.IsInBattle(25):
            cls.SkipChainAttack()
            return

        if cls.IsCharacter(Team.DPS.YSG):
            Logger.Log(" ----- YeShunguang", LogLevel.DEBUG)
            if cls.ENLIGHTENED_MIND_STATE:
                Logger.Log("IN ENLIGHTENED STATE ----- YeShunguang", LogLevel.DEBUG)

                # Ending the state
                if Team.DPS.ActiveResource.VERDICT.Wait(25):
                    Logger.Log("ENDING ENLIGHTENED STATE ----- YeShunguang", LogLevel.DEBUG)
                    SendKey(Key.Ultimate, 50)
                    Sleep(50)
                    cls.RefreshBuffs()
                # Combo
                else:
                    Logger.Log("ENLIGHTENED STATE COMBO ----- YeShunguang", LogLevel.DEBUG)
                    Team_YSG_Combos.Basic()
            elif cls.DoUlt("YeShunguang"):

                Logger.Log("ULTIMATE ----- YeShunguang", LogLevel.DEBUG)

            elif Team.DPS.ActiveResource.YSG_FULL.Wait(50):

                # Hold until successfully entering ysg state
                Logger.Log("NORMAL STATE HOLD ----- YeShunguang", LogLevel.DEBUG)
                Send("{LButton down}")
                while Team.DPS.ActiveResource.YSG_FRAME.Wait(50, 0):
                    Sleep(500)
                Sleep(500)
                Send("{LButton up}")

            elif Team.Energy.Check(Team.ON_FIELD):

                # Spam until Depletion/Full
                Logger.Log("NORMAL STATE SKILL ----- YeShunguang", LogLevel.DEBUG)
                while Team.Energy.Check(Team.ON_FIELD) and (not Team.DPS.ActiveResource.YSG_FULL.Wait(50)):
                    SendKey(Key.SpecialAttack, 50)
                    Sleep(100)

            elif not cls.FindBuffArrow(2):
                cls.RefreshBuffs()
                Sleep(25)
            elif cls.ReactToFlashes():
                Sleep(25)
            else:
                Logger.Log("Basic attacking as ----- YeShunguang", LogLevel.DEBUG)
                Team_YSG_Combos.Basic()
            cls.UpdateEnlightenedMindState()
        else:
            Logger.Log(f"Not {Team.DPS.YSG.name}, switching character.", LogLevel.DEBUG)
            cls.DoUlt()
            SendKey(Key.SwitchNext)
            Sleep(50)

    @classmethod
    def UpdateEnlightenedMindState(cls):
        prevState = cls.ENLIGHTENED_MIND_STATE
        newState = not Team.DPS.ActiveResource.YSG_FRAME.Wait(50, 0, LoggerModule.LOG_WAIT)
        cls.ENLIGHTENED_MIND_STATE = newState
        if prevState != newState:
            Logger.Log("Set Enlightened Mind State to " + ("ENABLED" if newState else "DISABLED"), LogLevel.DEBUG)
