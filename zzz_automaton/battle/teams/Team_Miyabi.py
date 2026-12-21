from automaton_commons.LibCommon import HoldClick, SendKey
from automaton_commons.screen.input.GameInput import MouseClick
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Sleep
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.battle.teams.Team import Team
from zzz_automaton.battle.teams.Team__Buffs import Team__Buffs
from zzz_automaton.utils.hotkeys.Key import Key


class Team_Miyabi(LibBattle):

    @classmethod
    def GetCallbacks(cls):
        return {
            "charOrder": [Team.SUPPORT.YUZUHA, Team.SUPPORT.ASTRA, Team.DPS.MIYABI],
            "startChar": Team.SUPPORT.YUZUHA,
            "initialBuffs": cls.InitialBuffs,
            "combatLoop": cls.CombatLoop,
        }

    # BUFFS
    @staticmethod
    def InitialBuffs():
        Logger.Log("INITIAL BUFFS ----- Yuzuha Astra", LogLevel.DEBUG)
        Team__Buffs.DoYuzuhaBuff()
        Team__Buffs.DoAstraBuff()

    @staticmethod
    def RefreshBuffs():
        Logger.Log("REFRESH BUFFS ----- Yuzuha Astra", LogLevel.DEBUG)
        if Team.Energy.Check(Team.OFF_FIELD_1):
            SendKey(Key.SwitchNext, 50)
            Sleep(500)
            Team__Buffs.DoYuzuhaBuff()
            Sleep(50)
        if Team.SUPPORT.OffFieldResource.ASTRA.Wait(25):
            SendKey(Key.SwitchNext, 50)
            Team__Buffs.DoAstraBuff()
            Sleep(50)

    # This decision tree will choose what actions Miyabi takes during the battle
    @classmethod
    def CombatLoop(cls):
        if not cls.IsInBattle(25):
            cls.DoChainAttack()
            return

        if cls.IsCharacter(Team.DPS.MIYABI):
            if Team.DPS.ActiveResource.MIYABI_FULL.Wait(50):
                Logger.Log("HOLD ----- Miyabi", LogLevel.DEBUG)
                HoldClick(3900)
            elif cls.DoUlt():
                Sleep(50)
            elif Team.Energy.Check(Team.ON_FIELD):
                Logger.Log("SKILL ----- Miyabi", LogLevel.DEBUG)
                Sleep(50)
                SendKey(Key.SpecialAttack, 50)
                Sleep(150)
            elif not cls.FindBuffArrow(2):
                Sleep(100)
                cls.RefreshBuffs()
            elif cls.ReactToFlashes():
                Sleep(25)
            else:
                MouseClick("left")
                Sleep(25)
        else:
            Logger.Log(f"Not {Team.DPS.MIYABI.name}, switching character.", LogLevel.DEBUG)
            cls.DoUlt()
            Sleep(50)
            SendKey(Key.SwitchNext, 50)
            Sleep(50)
