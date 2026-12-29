from automaton_commons.i18n.Locale import Locale
from automaton_commons.types.StageTypeDatabaseCore import StageTypeDatabaseCore
from zzz_automaton.i18n.GameNames import GameNames


class StageEntry:
    """A stage or stage type record (an AHK object literal): its fields as attributes, hashable by identity
    so a type can key the stage index."""

    def __init__(self, **fields) -> None:
        self.__dict__.update(fields)


class StageType:
    AREA_PATROL = 1
    BASIC_MATERIAL = 2
    AGENT_PROMOTION = 3
    WENGINE_MODIFICATION = 4
    AGENT_SKILL = 5
    NOTORIOUS_HUNT = 6
    EXPERT_CHALLENGE = 7


class NotoriousHuntID:
    DEAD_END_BUTCHER = 1
    CORRUPTION_COMPLEX = 2
    TWIN_MARIONETTES = 3
    POMPEY = 4
    BRINGER = 5
    MIASMA_PRIEST = 6
    WANDERING_HUNTER = 7
    YE_SHIYUAN = 8
    SANGUINE_SWEEPER = 9
    GIRTABLULLU = 10
    KUSARIKKU = 11
    NEWBORN_CHAIN = 12


class StageTypeDatabase(StageTypeDatabaseCore):
    _instances: dict = {}

    # One per game language: the names follow it, and a settings save can change it while the app runs.
    @classmethod
    def GetInstance(cls):
        language = Locale.GameLang()
        if language not in cls._instances:
            cls._instances[language] = cls()
        return cls._instances[language]

    # =========================
    # Data load
    # =========================

    def _Add(self, stage) -> None:
        stage.name = GameNames.StageType(stage.id, stage.name)
        super()._Add(stage)

    def _LoadAllStageTypes(self) -> None:
        self._Add(StageEntry(id=1, name="Area Patrol"))
        self._Add(StageEntry(id=2, name="Basic Material"))
        self._Add(StageEntry(id=3, name="Agent Promotion"))
        self._Add(StageEntry(id=4, name="W-Engine Modification"))
        self._Add(StageEntry(id=5, name="Agent Skill"))
        self._Add(StageEntry(id=7, name="Expert Challenge"))
        self._Add(StageEntry(id=6, name="Notorious Hunt"))

    # The preset run (OrchestratorUntilExhausted) only farms Combat Sim and Area Patrol
    def PresetAllowed(self, typeID) -> bool:
        return typeID not in (StageType.EXPERT_CHALLENGE, StageType.NOTORIOUS_HUNT)
