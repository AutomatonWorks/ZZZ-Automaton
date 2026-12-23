from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.battle.teams.Team import Agent

CORIN = Agent("Corin", 1061)
NEKOMATA = Agent("Nekomata", 1021)
PIPER = Agent("Piper", 1281)


# Dev mode only: a squad that never acts, so every fight ends in defeat and the whole
# death flow (rewinds, give-up, end of the suite) can be run on purpose.
class Team_Test(LibBattle):

    @classmethod
    def GetCallbacks(cls):
        return {
            "charOrder": [CORIN, NEKOMATA, PIPER],
            "startChar": CORIN,
            "initialBuffs": cls.StandStill,
            "combatLoop": cls.StandStill,
        }

    @staticmethod
    def StandStill():
        pass
