"""The New agents workflow's script, on a small database and made-up icons."""

import importlib.util
from pathlib import Path

import pytest
from PIL import Image

from zzz_automaton.types.AgentDatabase import AgentDatabase

SCRIPT = Path(__file__).parents[1] / ".github" / "scripts" / "new_agents.py"
SOURCE = '    AGENTS = [\n        AgentEntry(1, "Anby", "A"),\n    ]\n\n    after = []\n'
ANBY = {"id": 1, "name": "Anby", "rank": "A", "icons": ["IconRole01"]}
NOVA = {"id": 2, "name": "Nova Star", "rank": "S", "icons": ["IconRole02", "IconRole02_01"]}
COLORS = {"01": "red", "02": "green", "02_01": "blue"}


@pytest.fixture
def script():
    spec = importlib.util.spec_from_file_location("new_agents", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _Fetch(unpublished=()):
    def Fetch(name):
        prefix = "IconRoleSelect" if name.startswith("IconRoleSelect") else "IconRoleGeneral"
        number = name.removeprefix(prefix)
        size = (256, 250) if (prefix == "IconRoleSelect") else (180, 64)
        return None if (number in unpublished) else Image.new("RGBA", size, COLORS[number])
    return Fetch


def test_ANewAgentGetsItsEntryPictureAndPortraits(script, tmp_path):
    source, changes = script.update([ANBY, NOVA], SOURCE, tmp_path, _Fetch())
    assert '        AgentEntry(1, "Anby", "A"),\n        AgentEntry(2, "Nova Star", "S"),\n    ]\n' in source
    assert source.endswith("    after = []\n")
    assert Image.open(tmp_path / "agents" / "2.png").size == (180, 176)
    assert [name for name, _ in changes.portraits] == ["NovaStar1", "NovaStar2"]
    assert Image.open(tmp_path / "characters" / "NovaStar1.png").size == (60, 60)


@pytest.mark.parametrize(("specialty", "enabled", "asked"), [
    ("attack", True, False), ("rupture", True, False), ("armorer", True, False),
    ("support", False, False), ("defense", False, False),
    ("anomaly", False, True), ("stun", False, True), (None, False, True),
])
def test_TheSpecialtyDecidesHollowZero(script, tmp_path, specialty, enabled, asked):
    source, changes = script.update([{**NOVA, "specialty": specialty}], SOURCE, tmp_path, _Fetch())
    entry = 'AgentEntry(2, "Nova Star", "S", hollowZero=True),' if enabled else 'AgentEntry(2, "Nova Star", "S"),'
    assert entry in source
    assert ("- [ ] Nova Star" in script.pr_body("9.9", changes)) is asked


def test_ASecondRunFindsNothingNew(script, tmp_path):
    source, _ = script.update([ANBY, NOVA], SOURCE, tmp_path, _Fetch())
    again, changes = script.update([ANBY, NOVA], source, tmp_path, _Fetch())
    assert again == source
    assert (changes.agents, changes.portraits) == ([], [])


def test_ALateSkinIsAddedOnceNanokaHasIt(script, tmp_path):
    source, changes = script.update([NOVA], SOURCE, tmp_path, _Fetch(unpublished=["02_01"]))
    assert [name for name, _ in changes.portraits] == ["NovaStar1"]
    assert changes.missing == ["Nova Star: IconRole02_01"]
    _, changes = script.update([NOVA], source, tmp_path, _Fetch())
    assert [name for name, _ in changes.portraits] == ["NovaStar2"]


def test_APictureThatWasMissingIsProposedOnItsOwn(script, tmp_path):
    source, _ = script.update([NOVA], SOURCE, tmp_path, _Fetch())
    (tmp_path / "agents" / "2.png").unlink()
    again, changes = script.update([NOVA], source, tmp_path, _Fetch())
    assert (again, changes.agents, changes.portraits, changes.pictures) == (source, [], [], [NOVA])
    assert changes.branch() == "picture2"
    assert "`2.png`" in script.pr_body("3.4", changes)


def test_AKnownAgentWithoutPortraitsGetsNone(script, tmp_path):
    _, changes = script.update([ANBY], SOURCE, tmp_path, _Fetch())
    assert changes.portraits == []


@pytest.fixture(autouse=True)
def characters(tmp_path):
    (tmp_path / "characters").mkdir()


# ---- the shipped database --------------------------------------------------------
def test_TheScriptReadsTheShippedDatabase(script):
    found = script.ENTRY.findall(script.DATABASE.read_text(encoding="utf-8"))
    assert found == [(str(agent.id), agent.name) for agent in AgentDatabase.AGENTS]


def test_EveryAgentIsUniqueAndHasItsPicture():
    ids = [agent.id for agent in AgentDatabase.AGENTS]
    assert len(ids) == len(set(ids))
    assert [agent.name for agent in AgentDatabase.AGENTS if not Path(agent.image).exists()] == []
