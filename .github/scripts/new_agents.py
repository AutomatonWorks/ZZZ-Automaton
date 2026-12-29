#!/usr/bin/env python3
"""Adds the agents and skins the published calendar's "agents" lists and this repo lacks.

A new agent gets its AgentDatabase.py entry, its picture for the GUI and its battle portraits. Its specialty decides
whether it starts enabled for Hollow Zero; where that says too little, the pull request asks. An agent that already
has battle portraits gets the ones of its new skins.
The pictures are the game's own icons, from nanoka; the ones it has not published yet are left for a later run.

    python .github/scripts/new_agents.py calendar.json body.md

Writes the pull request's body and prints a name for its branch, or nothing when there is nothing new.
"""

import io
import json
import re
import sys
import urllib.error
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
import sprite_generator

DATABASE = REPO / "zzz_automaton" / "types" / "AgentDatabase.py"
IMG_DIR = REPO / "zzz_automaton" / ".img"
ENTRY = re.compile(r'^        AgentEntry\((\d+), "([^"]+)"', re.MULTILINE)
LIST_END = "    ]\n"

# Specialties whose agents clear Hollow Zero alone, and the ones that never do. Of the others (anomaly, stun, one
# the scraper does not know yet) only some can: they start off and the pull request asks
ALONE = {"attack", "rupture", "armorer"}
NEVER_ALONE = {"support", "defense"}

# Icon name prefixes of nanoka: the vertical art and the strip the battle HUD draws
ICON, VERTICAL, HUD = "IconRole", "IconRoleSelect", "IconRoleGeneral"
# Twice the size the GUI draws it at
PICTURE_SIZE = (180, 176)
# Where LibBattle.PORTRAIT falls on the HUD strip, fitted against 13 screenshots: they score 0.955 to 0.975 in
# ImageComparator, which needs 0.90
PORTRAIT_SIZE = 60
PORTRAIT_X, PORTRAIT_Y, PORTRAIT_SCALE = 40.6, 3.0, 0.968
HUD_BACKGROUND = (0x33, 0x33, 0x33, 255)
# A portrait this close to one the agent has is the same skin
SAME_PORTRAIT = 0.95
# Agents whose portraits are saved under a shorter name (Team.py)
PORTRAIT_NAMES = {"Astra Yao": "Astra"}


@dataclass
class Changes:
    agents: list = field(default_factory=list)
    portraits: list = field(default_factory=list)
    # of agents already in the database, whose picture nanoka had not published when they were added
    pictures: list = field(default_factory=list)
    missing: list = field(default_factory=list)

    def branch(self):
        names = ([str(agent["id"]) for agent in self.agents] + [name for name, _ in self.portraits]
                 + [f"picture{agent['id']}" for agent in self.pictures])
        return "-".join(names).lower()[:80]


def fetch_icon(name):
    """The icon, or None while nanoka has not published it."""
    try:
        data = sprite_generator.fetch_bytes(f"{sprite_generator.BASE_URL}{name}.webp")
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise
    return Image.open(io.BytesIO(data)).convert("RGBA")


def picture_image(icon):
    return icon.resize(PICTURE_SIZE, Image.Resampling.LANCZOS)


def portrait_image(icon):
    strip = Image.new("RGBA", icon.size, HUD_BACKGROUND)
    strip.alpha_composite(icon)
    box = (PORTRAIT_SCALE, 0, PORTRAIT_X, 0, PORTRAIT_SCALE, PORTRAIT_Y)
    return strip.convert("RGB").transform((PORTRAIT_SIZE, PORTRAIT_SIZE), Image.Transform.AFFINE, box,
                                          Image.Resampling.BILINEAR)


def similarity(first, second):
    """ImageComparator's score: the shared part of the 16-bin histograms of each channel."""
    shares = []
    for image in (first, second):
        counts = image.convert("RGB").histogram()
        pixels = image.width * image.height
        shares.append([sum(counts[start:start + 16]) / pixels for start in range(0, 768, 16)])
    return sum(min(pair) for pair in zip(*shares)) / 3


def portrait_name(agent_name):
    return re.sub(r"[^A-Za-z0-9]", "", PORTRAIT_NAMES.get(agent_name, agent_name))


def portraits_of(name, folder):
    return sorted(path for path in folder.glob(f"{name}*.png") if re.fullmatch(rf"{re.escape(name)}\d+", path.stem))


def hollow_zero(agent):
    """"on", "off", or "?" when a person has to decide."""
    specialty = agent.get("specialty")
    if specialty in ALONE:
        return "on"
    return "off" if specialty in NEVER_ALONE else "?"


def entry_line(agent):
    enabled = ", hollowZero=True" if hollow_zero(agent) == "on" else ""
    return f'        AgentEntry({agent["id"]}, "{agent["name"]}", "{agent["rank"]}"{enabled}),\n'


def add_entries(source, agents):
    """AgentDatabase.py with the agents it lacks at the end of the list, which is in release order."""
    known = {int(number) for number, _ in ENTRY.findall(source)}
    added = [agent for agent in agents if agent["id"] not in known]
    lines = "".join(entry_line(agent) for agent in added)
    head, end, tail = source.partition(LIST_END)
    return head + lines + end + tail, added


def add_picture(agent, folder, fetch):
    target = folder / f"{agent['id']}.png"
    if target.exists():
        return True
    icon = fetch(agent["icons"][0].replace(ICON, VERTICAL))
    if icon is None:
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    picture_image(icon).save(target, "PNG", optimize=True)
    return True


def add_portraits(agent, folder, fetch, changes):
    name = portrait_name(agent["name"])
    known = [Image.open(path) for path in portraits_of(name, folder)]
    for icon_name in agent["icons"]:
        icon = fetch(icon_name.replace(ICON, HUD))
        if icon is None:
            changes.missing.append(f"{agent['name']}: {icon_name}")
            continue
        portrait = portrait_image(icon)
        if any(similarity(portrait, other) >= SAME_PORTRAIT for other in known):
            continue
        number = 1
        while (folder / f"{name}{number}.png").exists():
            number += 1
        portrait.save(folder / f"{name}{number}.png", "PNG")
        known.append(portrait)
        changes.portraits.append((f"{name}{number}", icon_name))


def update(agents, source, img_dir, fetch=fetch_icon):
    """Returns (new AgentDatabase.py source, Changes) after saving the new images."""
    source, added = add_entries(source, agents)
    changes = Changes(agents=added)
    added_ids = {agent["id"] for agent in added}
    portraits = img_dir / "characters"
    for agent in agents:
        had_picture = (img_dir / "agents" / f"{agent['id']}.png").exists()
        if not add_picture(agent, img_dir / "agents", fetch):
            changes.missing.append(f"{agent['name']}: picture for the GUI")
        elif (not had_picture) and (agent["id"] not in added_ids):
            changes.pictures.append(agent)
        if (agent["id"] in added_ids) or portraits_of(portrait_name(agent["name"]), portraits):
            add_portraits(agent, portraits, fetch, changes)
    return source, changes


def specialty_name(agent):
    return (agent.get("specialty") or "unknown").capitalize()


def pr_body(version, changes):
    parts = [f"Agents and skins published for version {version}, with the game's icons from nanoka.\n"]
    if changes.agents:
        rows = "\n".join(f"| {agent['id']} | {agent['name']} | {agent['rank']} | {specialty_name(agent)} "
                         f"| {hollow_zero(agent)} |" for agent in changes.agents)
        parts.append("New agents:\n\n| id | Name | Rank | Specialty | Hollow Zero |\n|---|---|---|---|---|\n"
                     f"{rows}\n")
    if changes.portraits:
        rows = "\n".join(f"- `{name}.png` from `{icon}`" for name, icon in changes.portraits)
        parts.append(f"Battle portraits:\n\n{rows}\n")
    if changes.pictures:
        rows = "\n".join(f"- `{agent['id']}.png` for {agent['name']}" for agent in changes.pictures)
        parts.append(f"Pictures for the GUI of agents that lacked one:\n\n{rows}\n")
    if changes.missing:
        rows = "\n".join(f"- {text}" for text in changes.missing)
        parts.append(f"Not on nanoka yet, added by a later pull request:\n\n{rows}\n")
    questions = "".join(f"- [ ] {agent['name']} ({specialty_name(agent)}) starts off: if it clears Hollow Zero alone, "
                        "add `hollowZero=True` in `AgentDatabase.py`\n"
                        for agent in changes.agents if hollow_zero(agent) == "?")
    parts.append(f"Before merging:\n{questions}- [ ] The names match the squad screen in the game\n")
    return "\n".join(parts)


def main():
    calendar_path, body_path = sys.argv[1], sys.argv[2]
    calendar = json.loads(Path(calendar_path).read_text(encoding="utf-8"))
    with open(DATABASE, encoding="utf-8", newline="") as handle:
        original = handle.read()
    source, changes = update(calendar.get("agents", []), original, IMG_DIR)
    if not (changes.agents or changes.portraits or changes.pictures):
        return 0
    with open(DATABASE, "w", encoding="utf-8", newline="") as handle:
        handle.write(source)
    Path(body_path).write_text(pr_body(calendar["version"], changes), encoding="utf-8")
    print(changes.branch())
    return 0


if __name__ == "__main__":
    sys.exit(main())
