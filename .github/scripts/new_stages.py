#!/usr/bin/env python3
"""Appends the stages a patch adds (the published calendar's "new_stages") to StageDatabase.py.

The names come from the patch notes, which do not always match the in-game name, and the stage image and
ocrName are guesses, so the result is meant for a pull request a human checks. Prints that PR's body.

Expert Challenge and Notorious Hunt images come from the nanoka spritesheets, which usually show up some
days after the patch, so --images fetches the ones still missing and prints their names.

A new Notorious Hunt also gets its NotoriousHuntID constant and a GoToArena case on the default walk.

    python .github/scripts/new_stages.py calendar.json zzz_automaton/types/StageDatabase.py
    python .github/scripts/new_stages.py --images zzz_automaton/types/StageDatabase.py
"""

import io
import itertools
import json
import random
import re
import sys
import urllib.error
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
import sprite_generator

IMG_DIR = REPO / "zzz_automaton" / ".img"
STAGE_TYPES = REPO / "zzz_automaton" / "types" / "StageTypeDatabase.py"
HUNT_WALKS = REPO / "zzz_automaton" / "battle" / "modes" / "NotoriousHunt.py"
# The image is a random one of the sheet's first frames, the ones that show the boss whole
FIRST_FRAMES = 5
# Image prefix -> spritesheet file on nanoka; Area Patrol images pair two disc icons and have no sheet
SHEETS = {name.split("-")[0]: url for url, name, _, _ in sprite_generator.PATTERNS}
IMAGE = re.compile(r'image="((\w+)-(\d+))"')

# Published stage type -> (section comment in StageDatabase.py, image prefix)
SECTIONS = {
    "notorious_hunt": ("NOTORIOUS HUNT", "NotoH"),
    "expert_challenge": ("EXPERT CHALLENGE", "ExpCh"),
    "area_patrol": ("AREA PATROL", "Discs"),
}
ENTRY = re.compile(r'self\._Add\(StageEntry\(id=(\d+), type=sType, name="([^"]+)"')
OCR_NAME = re.compile(r'ocrName="([^"]+)"')
STOP_WORDS = {"and", "the", "of", "vs", "a", "an", "to"}


def _normalized(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _section_lines(lines, title):
    """Indexes of the entry lines in the section that the "# TITLE" comment opens."""
    start = next(index for index, line in enumerate(lines) if line.strip() == f"# {title}")
    indexes = []
    for index in range(start + 1, len(lines)):
        if ENTRY.search(lines[index]):
            indexes.append(index)
        elif indexes and (lines[index].strip() == ""):
            break
    return indexes


def _known(lines, indexes, name):
    """The notes' name is already in the section: equal to, or part of, an existing stage name."""
    wanted = _normalized(name)
    return any(wanted in _normalized(ENTRY.search(lines[index]).group(2)) for index in indexes)


def _ocr_name(name, source):
    """The longest word of the name that no other stage uses, so OCR can tell it apart."""
    taken = {word.lower() for word in re.findall(r"[A-Za-z]+", " ".join(
        re.findall(r'name="([^"]+)"', source) + OCR_NAME.findall(source)))}
    words = [word for word in re.findall(r"[A-Za-z]+", name) if word.lower() not in STOP_WORDS]
    unique = [word for word in words if word.lower() not in taken]
    return max(unique or words, key=len)


def _image_name(stage_type, stage_id):
    return f"{SECTIONS[stage_type][1]}-{stage_id:03d}"


def _entry_line(stage_type, stage_id, name, ocr_name):
    fields = [f"id={stage_id}", "type=sType", f'name="{name}"']
    if stage_type != "area_patrol":
        short = name.split(" - ")[-1]
        fields.append(f'shortName="{short}"')
    fields += [f'ocrName="{ocr_name}"', f'image="{_image_name(stage_type, stage_id)}"']
    return f"        self._Add(StageEntry({', '.join(fields)}))\n"


def add_stages(source, stages):
    """Returns (new source, [(stage, id, ocrName) added])."""
    added = []
    for stage in stages:
        if stage["type"] not in SECTIONS:
            continue
        lines = source.splitlines(keepends=True)
        indexes = _section_lines(lines, SECTIONS[stage["type"]][0])
        if _known(lines, indexes, stage["name"]):
            continue
        last = indexes[-1]
        stage_id = int(ENTRY.search(lines[last]).group(1)) + 1
        ocr_name = _ocr_name(stage["name"], source)
        lines.insert(last + 1, _entry_line(stage["type"], stage_id, stage["name"], ocr_name))
        source = "".join(lines)
        added.append((stage, stage_id, ocr_name))
    return source, added


def hunt_constant(name):
    """The NotoriousHuntID constant of a hunt: its short name in UPPER_SNAKE ("Corrupted Overlord - Pompey" -> POMPEY)."""
    return re.sub(r"[^A-Z0-9]+", "_", name.split(" - ")[-1].upper()).strip("_")


def add_hunt_walks(id_source, hunt_source, hunts):
    """Adds each (name, id) to NotoriousHuntID and gives it a GoToArena case on the default walk.

    Returns (new StageTypeDatabase.py source, new NotoriousHunt.py source).
    """
    for name, stage_id in hunts:
        constant = hunt_constant(name)
        if re.search(rf"^\s+{constant} = ", id_source, re.MULTILINE):
            continue
        id_lines = id_source.splitlines(keepends=True)
        start = id_lines.index("class NotoriousHuntID:\n")
        last = start
        while re.match(r"\s+\w+ = \d+$", id_lines[last + 1]):
            last += 1
        id_lines.insert(last + 1, f"    {constant} = {stage_id}\n")
        id_source = "".join(id_lines)
        default_case = "            case _:\n"
        hunt_source = hunt_source.replace(
            default_case,
            f"            case NotoriousHuntID.{constant}:\n"
            "                cls.WalkByDefault()\n" + default_case, 1)
    return id_source, hunt_source


def _sheet_image(data, pick):
    """One of the sheet's first frames, as the 360x152 stage image."""
    sheet = Image.open(io.BytesIO(data)).convert("RGBA")
    return next(itertools.islice(sprite_generator.sheet_frames(sheet), pick(FIRST_FRAMES), None))


def fetch_images(source, img_dir, fetch=sprite_generator.fetch_bytes, pick=random.randrange):
    """Saves the missing images of the stages in source whose sheet nanoka has published, returns their names."""
    fetched = []
    for match in IMAGE.finditer(source):
        name, prefix, number = match.groups()
        target = img_dir / f"{name}.png"
        if (prefix not in SHEETS) or target.exists():
            continue
        try:
            data = fetch(sprite_generator.BASE_URL + SHEETS[prefix].format(n=int(number)))
        except urllib.error.HTTPError as error:
            if error.code == 404:
                continue
            raise
        _sheet_image(data, pick).save(target, "PNG")
        fetched.append(name)
    return fetched


def _image_row(stage, stage_id, ocr_name, fetched):
    image = _image_name(stage["type"], stage_id)
    state = "added" if (image in fetched) else "missing"
    return (f"| {SECTIONS[stage['type']][0].title()} | {stage_id} | {stage['name']} | `{ocr_name}` | "
            f"`{image}.png` {state} |")


def pr_body(version, added, fetched):
    rows = "\n".join(_image_row(stage, stage_id, ocr_name, fetched) for stage, stage_id, ocr_name in added)
    notes = "\n".join(f"> {stage['text']}" for stage, _, _ in added)
    return (f"Stages added in version {version}, from the patch notes via the published calendar.\n\n"
            "| Type | id | Name | ocrName | Image |\n|---|---|---|---|---|\n"
            f"{rows}\n\n"
            "Expert Challenge and Notorious Hunt images come from nanoka's spritesheets. While this PR is open, "
            "the workflow checks every day for the missing ones and adds them here. Area Patrol images are "
            "never fetched.\n\n"
            "Each new Notorious Hunt gets a `NotoriousHuntID` constant and a `GoToArena` case that uses the default "
            "walk until someone writes its steps.\n\n"
            "Before merging:\n"
            "- [ ] Names match the game (the notes sometimes shorten them)\n"
            "- [ ] Each ocrName is a word OCR reads on that stage's card\n"
            "- [ ] Every image is in `zzz_automaton/.img`\n\n"
            f"From the notes:\n\n{notes}\n")


def _read(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return handle.read()


def _write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)


def main():
    if sys.argv[1] == "--images":
        print("\n".join(fetch_images(_read(sys.argv[2]), IMG_DIR)))
        return 0
    calendar_path, database_path = sys.argv[1], sys.argv[2]
    with open(calendar_path, encoding="utf-8") as handle:
        calendar = json.load(handle)
    source, added = add_stages(_read(database_path), calendar.get("new_stages", []))
    if not added:
        return 0
    _write(database_path, source)
    hunts = [(stage["name"], stage_id) for stage, stage_id, _ in added if stage["type"] == "notorious_hunt"]
    if hunts:
        id_source, hunt_source = add_hunt_walks(_read(STAGE_TYPES), _read(HUNT_WALKS), hunts)
        _write(STAGE_TYPES, id_source)
        _write(HUNT_WALKS, hunt_source)
    fetched = fetch_images(source, IMG_DIR)
    print(pr_body(calendar["version"], added, fetched))
    return 0


if __name__ == "__main__":
    sys.exit(main())
