from automaton_commons.types.StageTypeDatabaseCore import StageTypeDatabaseCore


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


class StageTypeDatabase(StageTypeDatabaseCore):
    # =========================
    # Data load
    # =========================

    def _LoadAllStageTypes(self) -> None:
        self._Add(StageEntry(id=1, name="Area Patrol"))
        self._Add(StageEntry(id=2, name="Basic Material"))
        self._Add(StageEntry(id=3, name="Agent Promotion"))
        self._Add(StageEntry(id=4, name="W-Engine Modification"))
        self._Add(StageEntry(id=5, name="Agent Skill"))
        self._Add(StageEntry(id=7, name="Expert Challenge"))
        self._Add(StageEntry(id=6, name="Notorious Hunt"))
