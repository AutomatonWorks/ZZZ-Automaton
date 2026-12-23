from automaton_commons.LibCommon import HoldClick, SendKey
from automaton_commons.screen.input.GameInput import MouseClick
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Sleep
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.battle.teams.Team import Team
from zzz_automaton.utils.hotkeys.Key import Key


# Whoever is on the field: charge up once, then ultimate and held skill when ready, basic attacks otherwise.
class Team_Solo(LibBattle):
    SKILL_HOLD_MS = 1000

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

    @classmethod
    def CombatLoop(cls):
        if cls.DoUlt("Solo"):
            return
        if Team.Energy.Check(Team.ON_FIELD):
            Logger.Log("SKILL ----- Solo", LogLevel.DEBUG)
            SendKey(Key.SpecialAttack, cls.SKILL_HOLD_MS)
        MouseClick("left")
        Sleep(25)
