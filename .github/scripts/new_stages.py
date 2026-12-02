#!/usr/bin/env python3
"""Appends the stages a patch adds (the published calendar's "new_stages") to StageDatabase.py.

The names come from the patch notes, which do not always match the in-game name, and the stage image and
ocrName are guesses, so the result is meant for a pull request a human checks. Prints that PR's body.

    python .github/scripts/new_stages.py calendar.json src/types/StageDatabase.py
"""

import json
import re
import sys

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


def _entry_line(stage_type, stage_id, name, ocr_name):
    prefix = SECTIONS[stage_type][1]
    fields = [f"id={stage_id}", "type=sType", f'name="{name}"']
    if stage_type != "area_patrol":
        short = name.split(" - ")[-1]
        fields.append(f'shortName="{short}"')
    fields += [f'ocrName="{ocr_name}"', f'image="{prefix}-{stage_id:03d}"']
    if stage_type == "expert_challenge":
        fields.append("burnout=False")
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


def pr_body(version, added):
    rows = "\n".join(
        f"| {SECTIONS[stage['type']][0].title()} | {stage_id} | {stage['name']} | `{ocr_name}` | "
        f"`{SECTIONS[stage['type']][1]}-{stage_id:03d}.png` |"
        for stage, stage_id, ocr_name in added)
    notes = "\n".join(f"> {stage['text']}" for stage, _, _ in added)
    return (f"Stages added in version {version}, from the patch notes via the published calendar.\n\n"
            "| Type | id | Name | ocrName | Image |\n|---|---|---|---|---|\n"
            f"{rows}\n\n"
            "Before merging:\n"
            "- [ ] Names match the game (the notes sometimes shorten them)\n"
            "- [ ] Each ocrName is a word OCR reads on that stage's card\n"
            "- [ ] Images added to `src/.img`\n"
            "- [ ] Expert Challenge `burnout` set right (defaults to False)\n\n"
            f"From the notes:\n\n{notes}\n")


def main():
    calendar_path, database_path = sys.argv[1], sys.argv[2]
    with open(calendar_path, encoding="utf-8") as handle:
        calendar = json.load(handle)
    with open(database_path, encoding="utf-8", newline="") as handle:
        source = handle.read()
    source, added = add_stages(source, calendar.get("new_stages", []))
    if not added:
        return 0
    with open(database_path, "w", encoding="utf-8", newline="") as handle:
        handle.write(source)
    print(pr_body(calendar["version"], added))
    return 0


if __name__ == "__main__":
    sys.exit(main())
