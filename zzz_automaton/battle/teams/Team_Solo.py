from automaton_commons.LibCommon import HoldClick
from automaton_commons.screen.input.GameInput import MouseClick
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Sleep
from zzz_automaton.battle.LibBattle import LibBattle


# Whoever is on the field: charge up once, then basic attacks until the fight ends.
class Team_Solo(LibBattle):

    @classmethod
    def GetCallbacks(cls):
        return {
            "charOrder": [],
            "startChar": False,
            "initialBuffs": cls.InitialBuffs,
            "combatLoop": cls.CombatLoop,
        }

    @staticmethod
    def InitialBuffs():
        Logger.Log("INITIAL BUFFS ----- Solo charge", LogLevel.DEBUG)
        HoldClick(1000)

    @staticmethod
    def CombatLoop():
        MouseClick("left")
        Sleep(25)
