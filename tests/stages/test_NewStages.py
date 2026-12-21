"""The workflow script that appends the stages a patch adds to StageDatabase.py."""

import importlib.util
import io
import os
import re
import urllib.error

import pytest
from PIL import Image

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "..", ".github", "scripts", "new_stages.py")
DATABASE = os.path.join(os.path.dirname(__file__), "..", "..", "zzz_automaton", "types", "StageDatabase.py")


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


def LastID(source, imagePrefix):
    """The highest stage id of a section, read from its image names; the database grows every patch."""
    return max(int(number) for number in re.findall(rf'image="{imagePrefix}-(\d+)"', source))


def test_NewStagesGetTheNextIdInTheirSection(newStages, source):
    updated, added = newStages.add_stages(source, [
        Stage("notorious_hunt", "Gilded Lantern"),
        Stage("expert_challenge", "Fractured - Ophira"),
        Stage("area_patrol", "Lanterns and Ledgers"),
    ])
    namespace = {}
    exec(compile(updated, DATABASE, "exec"), namespace)  # the edited file still parses and runs its imports
    expertID = LastID(source, "ExpCh") + 1
    assert [(stage["name"], stageID) for stage, stageID, _ in added] == [
        ("Gilded Lantern", LastID(source, "NotoH") + 1),
        ("Fractured - Ophira", expertID),
        ("Lanterns and Ledgers", LastID(source, "Discs") + 1)]
    assert 'name="Fractured - Ophira", shortName="Ophira"' in updated
    assert f'image="ExpCh-{expertID:03d}"))' in updated


def test_StagesTheNotesShortenAreAlreadyKnown(newStages, source):
    updated, added = newStages.add_stages(source, [
        Stage("expert_challenge", "Avarus"),
        Stage("notorious_hunt", "The Thrall"),
        Stage("expert_challenge", "Miasma Walker - Scorpse"),
        Stage("area_patrol", "Words and Weapons"),
    ])
    assert (updated, added) == (source, [])


def test_OcrNameIsAWordNoOtherStageUses(newStages, source):
    # "Newborn" is longer but Newborn Chain already uses it
    _, added = newStages.add_stages(source, [Stage("notorious_hunt", "Newborn Lantern")])
    assert added[0][2] == "Lantern"


def test_OtherTypesAreIgnored(newStages, source):
    assert newStages.add_stages(source, [Stage("combat_simulation", "Light Tuning Test")]) == (source, [])


STAGE_TYPES = os.path.join(os.path.dirname(__file__), "..", "..", "zzz_automaton", "types", "StageTypeDatabase.py")
HUNT_WALKS = os.path.join(os.path.dirname(__file__), "..", "..", "zzz_automaton", "battle", "modes", "NotoriousHunt.py")


def Read(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return handle.read()


def test_NewHuntGetsAnIdAndADefaultWalk(newStages):
    idSource, huntSource = newStages.add_hunt_walks(
        Read(STAGE_TYPES), Read(HUNT_WALKS), [("Corrupted Overlord - Gilded Lantern", 99)])
    namespace = {}
    exec(compile(idSource, STAGE_TYPES, "exec"), namespace)
    assert namespace["NotoriousHuntID"].GILDED_LANTERN == 99
    compile(huntSource, HUNT_WALKS, "exec")
    assert ("            case NotoriousHuntID.GILDED_LANTERN:\n"
            "                cls.WalkByDefault()\n"
            "            case _:\n") in huntSource


def test_KnownHuntIdIsLeftAlone(newStages):
    sources = (Read(STAGE_TYPES), Read(HUNT_WALKS))
    assert newStages.add_hunt_walks(*sources, [("Kusarikku", 11)]) == sources


SHEET_TILE = 8
SHEET_IMAGES = 'image="ExpCh-017" image="NotoH-012" image="Discs-016" image="ExpCh-001"'


def SheetBytes():
    """A 16x2 sheet whose tile n is filled with the gray level n, so a frame tells which tile it came from."""
    sheet = Image.new("RGBA", (16 * SHEET_TILE, 2 * SHEET_TILE))
    for n in range(32):
        row, col = divmod(n, 16)
        box = (col * SHEET_TILE, row * SHEET_TILE, (col + 1) * SHEET_TILE, (row + 1) * SHEET_TILE)
        sheet.paste((n, n, n, 255), box)
    buffer = io.BytesIO()
    sheet.save(buffer, "PNG")
    return buffer.getvalue()


def FakeNanoka(published):
    """fetch() serving a sheet for the published file names and a 404 for the rest."""
    requested = []

    def fetch(url):
        requested.append(url.rsplit("/", 1)[-1])
        if requested[-1] in published:
            return SheetBytes()
        raise urllib.error.HTTPError(url, 404, "Not Found", None, None)
    return fetch, requested


def test_MissingImagesComeFromTheirPublishedSheet(newStages, tmp_path):
    (tmp_path / "ExpCh-001.png").write_bytes(b"")
    fetch, requested = FakeNanoka({"ExSmallBoss017Big.webp"})
    fetched = newStages.fetch_images(SHEET_IMAGES, tmp_path, fetch=fetch, pick=lambda count: 3)
    assert requested == ["ExSmallBoss017Big.webp", "ExBigBoss012Big.webp"]  # Area Patrol has no sheet
    assert fetched == ["ExpCh-017"]
    image = Image.open(tmp_path / "ExpCh-017.png")
    assert image.size == (360, 152)
    assert image.getpixel((180, 76)) == (3, 3, 3, 255)


def test_FrameIsOneOfTheFirstFive(newStages, tmp_path):
    counts = []
    fetch, _ = FakeNanoka({"ExSmallBoss017Big.webp"})
    newStages.fetch_images('image="ExpCh-017"', tmp_path, fetch=fetch, pick=lambda count: counts.append(count) or 0)
    assert counts == [5]


def test_PrBodyTellsWhichImagesAreStillMissing(newStages, source):
    _, added = newStages.add_stages(source, [
        Stage("notorious_hunt", "Gilded Lantern"), Stage("expert_challenge", "Fractured - Ophira")])
    hunt = f"NotoH-{added[0][1]:03d}"
    expert = f"ExpCh-{added[1][1]:03d}"
    body = newStages.pr_body("3.5", added, [expert])
    assert f"`{hunt}.png` missing |" in body
    assert f"`{expert}.png` added |" in body
