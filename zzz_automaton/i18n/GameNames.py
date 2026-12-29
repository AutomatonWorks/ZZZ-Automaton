from automaton_commons.i18n.Locale import Locale
from zzz_automaton.i18n.GameNames_de import GameNames_de


# Stage and agent names as the game shows them. The databases hold the English ones.
class GameNames:
    LANGS = {"de": GameNames_de}

    @classmethod
    def _Names(cls):
        return cls.LANGS.get(Locale.GameLang())

    @classmethod
    def StageType(cls, typeID: int, english: str) -> str:
        names = cls._Names()
        return names.STAGE_TYPES.get(typeID, english) if names else english

    # (name, ocrName), None when the English ones hold
    @classmethod
    def Stage(cls, typeID: int, stageID: int):
        names = cls._Names()
        return names.STAGES.get(typeID, {}).get(stageID) if names else None

    @classmethod
    def Agent(cls, agentID: int, english: str) -> str:
        names = cls._Names()
        return names.AGENTS.get(agentID, english) if names else english
