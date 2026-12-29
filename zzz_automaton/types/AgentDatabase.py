from dataclasses import dataclass
from pathlib import Path

IMAGES = Path(__file__).resolve().parents[1] / ".img" / "agents"


@dataclass(frozen=True)
class AgentEntry:
    id: int  # the game's own
    name: str  # in English
    rank: str
    hollowZero: bool = False  # clears Hollow Zero alone, so it starts enabled

    # as the squad screen shows it
    @property
    def gameName(self) -> str:
        from zzz_automaton.i18n.GameNames import GameNames
        return GameNames.Agent(self.id, self.name)

    @property
    def image(self) -> str:
        return str(IMAGES / f"{self.id}.png")


class AgentDatabase:
    # In release order. New agents come from .github/scripts/new_agents.py, at the end
    AGENTS = [
        AgentEntry(1011, "Anby", "A"),
        AgentEntry(1021, "Nekomata", "S", hollowZero=True),
        AgentEntry(1031, "Nicole", "A"),
        AgentEntry(1041, "Soldier 11", "S", hollowZero=True),
        AgentEntry(1061, "Corin", "A", hollowZero=True),
        AgentEntry(1081, "Billy", "A", hollowZero=True),
        AgentEntry(1101, "Koleda", "S"),
        AgentEntry(1111, "Anton", "A", hollowZero=True),
        AgentEntry(1121, "Ben", "A"),
        AgentEntry(1131, "Soukaku", "A"),
        AgentEntry(1141, "Lycaon", "S", hollowZero=True),
        AgentEntry(1151, "Lucy", "A"),
        AgentEntry(1181, "Grace", "S"),
        AgentEntry(1191, "Ellen", "S", hollowZero=True),
        AgentEntry(1211, "Rina", "S"),
        AgentEntry(1281, "Piper", "A"),
        AgentEntry(1241, "Zhu Yuan", "S", hollowZero=True),
        AgentEntry(1251, "Qingyi", "S"),
        AgentEntry(1261, "Jane", "S", hollowZero=True),
        AgentEntry(1271, "Seth", "A"),
        AgentEntry(1071, "Caesar", "S"),
        AgentEntry(1171, "Burnice", "S", hollowZero=True),
        AgentEntry(1221, "Yanagi", "S", hollowZero=True),
        AgentEntry(1161, "Lighter", "S", hollowZero=True),
        AgentEntry(1091, "Miyabi", "S", hollowZero=True),
        AgentEntry(1201, "Harumasa", "S", hollowZero=True),
        AgentEntry(1311, "Astra Yao", "S"),
        AgentEntry(1321, "Evelyn", "S", hollowZero=True),
        AgentEntry(1381, "Soldier 0 - Anby", "S", hollowZero=True),
        AgentEntry(1351, "Pulchra", "A"),
        AgentEntry(1361, "Trigger", "S"),
        AgentEntry(1331, "Vivian", "S"),
        AgentEntry(1291, "Hugo", "S", hollowZero=True),
        AgentEntry(1371, "Yixuan", "S", hollowZero=True),
        AgentEntry(1421, "Pan Yinhu", "A"),
        AgentEntry(1391, "Ju Fufu", "S"),
        AgentEntry(1411, "Yuzuha", "S"),
        AgentEntry(1401, "Alice", "S", hollowZero=True),
        AgentEntry(1461, "Seed", "S", hollowZero=True),
        AgentEntry(1301, "Orphie & Magus", "S", hollowZero=True),
        AgentEntry(1451, "Lucia", "S"),
        AgentEntry(1441, "Manato", "A", hollowZero=True),
        AgentEntry(1051, "Yidhari", "S", hollowZero=True),
        AgentEntry(1481, "Dialyn", "S", hollowZero=True),
        AgentEntry(1471, "Banyue", "S", hollowZero=True),
        AgentEntry(1431, "Ye Shunguang", "S", hollowZero=True),
        AgentEntry(1341, "Zhao", "S"),
        AgentEntry(1491, "Sunna", "S"),
        AgentEntry(1501, "Aria", "S", hollowZero=True),
        AgentEntry(1511, "Nangong Yu", "S"),
        AgentEntry(1521, "Cissia", "S", hollowZero=True),
        AgentEntry(1541, "Promeia", "S", hollowZero=True),
        AgentEntry(1531, "Starlight - Billy", "S", hollowZero=True),
        AgentEntry(1561, "Velina", "S", hollowZero=True),
        AgentEntry(1551, "Pyrois", "S", hollowZero=True),
        AgentEntry(1571, "Norma", "S", hollowZero=True),
        AgentEntry(1581, "Remielle", "S", hollowZero=True),
        AgentEntry(1591, "Sigrid", "S", hollowZero=True),
        AgentEntry(1611, "Claret", "S", hollowZero=True),
        AgentEntry(1621, "Roxy", "S"),
        AgentEntry(1641, "Phoenix", "S", hollowZero=True),
        AgentEntry(1631, "Severian", "S", hollowZero=True),
        AgentEntry(1601, "Sunbringer", "S", hollowZero=True),
        AgentEntry(1661, "Robin", "S"),
        AgentEntry(1651, "Kafka", "S", hollowZero=True),
    ]

    @classmethod
    def ImageOf(cls, agentID: int) -> str:
        return next(agent.image for agent in cls.AGENTS if agent.id == agentID)

    @classmethod
    def HollowZeroDefaults(cls) -> set[int]:
        return {agent.id for agent in cls.AGENTS if agent.hollowZero}
