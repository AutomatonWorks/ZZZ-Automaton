from automaton_commons.LibCommon import SendKey
from automaton_commons.screen.input.GameInput import MouseClick, Send
from automaton_commons.utils.diagnostics import Logger as LoggerModule
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Sleep
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.battle.teams.Team import Team
from zzz_automaton.battle.teams.Team__Buffs import Team__Buffs
from zzz_automaton.battle.teams.ysg.Team_YSG_Combos import Team_YSG_Combos
from zzz_automaton.utils.hotkeys.Key import Key


class Team_YSG_BT(LibBattle):

    # ENLIGHTENED_MIND_STATE = False

    @classmethod
    def GetCallbacks(cls):
        return {
            "charOrder": [Team.DPS.YSG, Team.SUPPORT.ZHAO, Team.SUPPORT.SUNNA],
            "startChar": Team.DPS.YSG,
            "initialBuffs": cls.InitialBuffs,
            "combatLoop": cls.CombatLoop,
        }

    # BUFFS
    @classmethod
    def InitialBuffs(cls):
        Logger.Log("INITIAL BUFFS ----- Sunna Zhao", LogLevel.DEBUG)

        # Check for any useful stuff to do
        cls.RefreshBuffs()

        # cls.update_enlightened_mind_state()

        Logger.Log("Finished initial buffs, starting combat loop!", LogLevel.DEBUG)

    @classmethod
    def RefreshBuffs(cls):
        Logger.Log("REFRESH BUFFS START", LogLevel.DEBUG)

        # Wait for being in battle first just in case
        cls.WaitingForIsInBattle(100, 5000)

        onfieldYSG = True
        zhaoPassive = Team.SUPPORT.OffFieldResource.ZHAO.Wait(25)
        zhaoBuffs = Team.Energy.Check(Team.OFF_FIELD_1)
        sunnaBuffs = Team.Energy.Check(Team.OFF_FIELD_2)
        sunnaIncomplete = (not sunnaBuffs) and (not Team.Energy.Check(Team.OFF_FIELD_2, False))

        # Zhao
        if zhaoPassive:
            Logger.Log("REFRESH BUFFS ----- Zhao", LogLevel.DEBUG)
            onfieldYSG = False
        elif zhaoBuffs:
            Logger.Log("REFRESH BUFFS ----- Zhao", LogLevel.DEBUG)
            cls.SwitchTo(Team.SUPPORT.ZHAO)
            Team__Buffs.DoZhaoBuff()
            onfieldYSG = False

        # Sunna
        if sunnaBuffs or sunnaIncomplete:
            Logger.Log("REFRESH BUFFS ----- Sunna", LogLevel.DEBUG)

            if not onfieldYSG:
                cls.SwitchTo(Team.SUPPORT.SUNNA)
            else:
                cls.SwitchTo(Team.SUPPORT.SUNNA, Key.SwitchPrevious)

            Team__Buffs.DoSunnaBuff()
            onfieldYSG = False

        # Ye Shunguang
        if not onfieldYSG:
            if zhaoPassive and (not (sunnaBuffs or sunnaIncomplete)):
                SendKey(Key.SwitchNext, 50)
            cls.SwitchTo(Team.DPS.YSG)

    # This decision tree will choose what actions YeShunguang takes during the battle
    @classmethod
    def CombatLoop(cls):
        # Logger.log(f"Entering combat loop with state: {cls.ENLIGHTENED_MIND_STATE}", LogLevel.DEBUG)

        if not cls.IsInBattle(25):
            cls.SkipChainAttack()
            return

        if cls.IsCharacter(Team.DPS.YSG):
            Logger.Log(" ----- YeShunguang", LogLevel.DEBUG)
            if Team.DPS.ActiveResource.YSG_FULL.Wait(50, 0, LoggerModule.LOG_WAIT) and (not Team.DPS.ActiveResource.YSG_FRAME.Wait(25, 0, LoggerModule.LOG_WAIT)):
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
                    Team_YSG_Combos.UltraCombo()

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

            elif cls.ReactToFlashes():
                Sleep(25)
                return
            else:
                MouseClick("left")
                Sleep(25)
                cls.RefreshBuffs()

            # cls.update_enlightened_mind_state()
        else:
            Logger.Log("CORRECTING CHARACTER TO YSG", LogLevel.DEBUG)
            cls.SwitchTo(Team.DPS.YSG)

    # @classmethod
    # def UpdateEnlightenedMindState(cls):
    #     prevState = cls.ENLIGHTENED_MIND_STATE
    #     newState = not Team.DPS.ActiveResource.YSG_FRAME.wait(50, 0)
    #     cls.ENLIGHTENED_MIND_STATE = newState
    #     if prevState != newState:
    #         Logger.log("Set Enlightened Mind State to " + ("ENABLED" if newState else "DISABLED"), LogLevel.DEBUG)
