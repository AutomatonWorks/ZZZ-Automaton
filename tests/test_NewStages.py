"""The workflow script that appends the stages a patch adds to StageDatabase.py."""

import importlib.util
import os

import pytest

SCRIPT = os.path.join(os.path.dirname(__file__), "..", ".github", "scripts", "new_stages.py")
DATABASE = os.path.join(os.path.dirname(__file__), "..", "src", "types", "StageDatabase.py")


@pytest.fixture(scope="module")
def newStages():
    spec = importlib.util.spec_from_file_location("new_stages", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def source():
    with open(DATABASE, encoding="utf-8", newline="") as handle:
        return handle.read()


def Stage(stageType, name):
    return {"type": stageType, "name": name, "text": f"Adds {name}."}


def test_NewStagesGetTheNextIdInTheirSection(newStages, source):
    updated, added = newStages.add_stages(source, [
        Stage("notorious_hunt", "Newborn Chain"),
        Stage("expert_challenge", "Rewritten - Truvia"),
        Stage("area_patrol", "Attendant and Bodyguard"),
    ])
    namespace = {}
    exec(compile(updated, DATABASE, "exec"), namespace)  # the edited file still parses and runs its imports
    assert [(stage["name"], stageID) for stage, stageID, _ in added] == [
        ("Newborn Chain", 12), ("Rewritten - Truvia", 17), ("Attendant and Bodyguard", 16)]
    assert 'name="Rewritten - Truvia", shortName="Truvia"' in updated
    assert 'image="ExpCh-017", burnout=False' in updated


def test_StagesTheNotesShortenAreAlreadyKnown(newStages, source):
    updated, added = newStages.add_stages(source, [
        Stage("expert_challenge", "Avarus"),
        Stage("notorious_hunt", "The Thrall"),
        Stage("expert_challenge", "Miasma Walker - Scorpse"),
        Stage("area_patrol", "Words and Weapons"),
    ])
    assert (updated, added) == (source, [])


def test_OcrNameIsAWordNoOtherStageUses(newStages, source):
    _, added = newStages.add_stages(source, [Stage("notorious_hunt", "Newborn Chain")])
    assert added[0][2] == "Chain"


def test_OtherTypesAreIgnored(newStages, source):
    assert newStages.add_stages(source, [Stage("combat_simulation", "Light Tuning Test")]) == (source, [])
