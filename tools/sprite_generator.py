#!/usr/bin/env python3
"""
Builds ZZZ sprite images from static.nanoka.cc onto a 360x152 transparent canvas.

Two jobs share the same download, skip and compositing plumbing:

    SERIES  numbered spritesheets (ExSmallBoss001Big.webp) sliced into a 16-column
            grid of square tiles, each scaled to 150x150 and saved as its own frame PNG.
    DUOS    a pair of named assets scaled to 100x100 and placed side by side.

Anything already present in .img/ is skipped, so re-running only fetches
what is genuinely missing.

Usage: python sprite_generator.py
"""

import io
import shutil
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image

# -- Config --------------------------------------------------------------------

BASE_URL  = "https://static.nanoka.cc/assets/zzz/"
CANVAS    = (360, 152)

# sheets come at 4096x2048 or 2048x1024; the 16-column layout is what stays fixed
SHEET_COLS  = 16
FRAME_SIZE  = (150, 150)
SPRITE_SIZE = (100, 100)
GAP         = 25

FETCH_TIMEOUT = 30

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) "
        "AppleWebKit/605.1.15 (KHTML, like Gecko) "
        "Version/18.0 Mobile/15E148 Safari/604.1"
    )
}

# (url pattern, save name template, start, end)
PATTERNS = [
    ("ExSmallBoss{n:03d}Big.webp", "ExpCh-{n:03d}", 1, 100),
    ("ExBigBoss{n:03d}Big.webp",   "NotoH-{n:03d}", 1, 100),
]

# (left template, right template, output template, suffixes)
# A suffix is used on both sides; a pair spells out a left/right that differ.
DUO_PATTERNS = [
    ("AvatarRank{s}03",  "AvatarRank{s}02", "Promo-{n:03d}.png",
    ["Ruin", "Damage", "Stun", "Buff", "Support", "Shield", "Armorer"]),

    ("WeaponRank{s}03",  "WeaponRank{s}02", "W-Eng-{n:03d}.png",
    ["Ruin", "Damage", "Stun", "Buff", "Support", "Shield", "Armorer"]),

    ("RoleSkillExp{s}01", "AvatarSkill{s}02", "Skill-{n:03d}.png",
    [("PhysDmg", "Phys"), "Fire", "Ice", "Thunder", "Ether", "Wind", "Light"]),
]

# Pairs with no shared naming scheme, spelled out in full.
# (left slug, right slug, output filename)
DUOS = [
    ("SuitChaosMetal",            "SuitSwingJazz",              "Discs-001.png"),
    ("SuitFangedMetal",           "SuitHormonePunk",            "Discs-002.png"),
    ("SuitThunderMetal",          "SuitShockstarDisco",         "Discs-003.png"),
    ("SuitWoodpeckerElectro",     "SuitSoulRock",               "Discs-004.png"),
    ("SuitInfernoMetal",          "SuitPufferElectro",          "Discs-005.png"),
    ("SuitPolarMetal",            "SuitFreedomBlues",           "Discs-006.png"),
    ("SuitChaosJazz",             "SuitProtoPunk",              "Discs-007.png"),
    ("SuitBranch&BladeSong",      "SuitAstralVoice",            "Discs-008.png"),
    ("SuitShadow",                "SuitSavior",                 "Discs-009.png"),
    ("SuitYunkuiTales",           "SuitKingoftheSummit",        "Discs-010.png"),
    ("SuitDawnsBloom",            "SuitMoonlightLullaby",       "Discs-011.png"),
    ("SuitWhiteWaterBallad",      "SuitShiningAria",            "Discs-012.png"),
    ("SuitBunnyinWonderland",     "SuitNotesFromtheChained",    "Discs-013.png"),
    ("SuitWutheringSalon",        "SuitTheSkyAblaze",           "Discs-014.png"),
    ("SuitFeatheredFate",         "SuitThornedRose",            "Discs-015.png"),
    ("SuitMonumentoftheStar",     "SuitBloodwingNocturne",      "Discs-016.png"),
]

# -- Paths ---------------------------------------------------------------------

out_dir = Path(__file__).parent / "downloads"

img_dir = Path(__file__).parent.parent / "zzz_automaton" / ".img"

# -- Helpers -------------------------------------------------------------------

def expand_duos():
    """Flattens DUO_PATTERNS into (left, right, out_file) and appends DUOS."""
    pairs = []
    for left_t, right_t, out_t, suffixes in DUO_PATTERNS:
        for n, suffix in enumerate(suffixes, start=1):
            left_s, right_s = suffix if isinstance(suffix, tuple) else (suffix, suffix)
            pairs.append((left_t.format(s=left_s),
                        right_t.format(s=right_s),
                        out_t.format(n=n)))
    return pairs + DUOS

def fetch_bytes(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=FETCH_TIMEOUT) as response:
        return response.read()


def fetch_image(url):
    return Image.open(io.BytesIO(fetch_bytes(url))).convert("RGBA")


def compose(tiles, size):
    """Scales each tile to size and lays them out centered in a row on CANVAS."""
    scaled = [t.resize(size, Image.Resampling.LANCZOS) for t in tiles]

    content_w = len(scaled) * size[0] + (len(scaled) - 1) * GAP
    x = (CANVAS[0] - content_w) // 2
    y = (CANVAS[1] - size[1]) // 2

    canvas = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    for tile in scaled:
        canvas.paste(tile, (x, y))
        x += size[0] + GAP
    return canvas


def sheet_frames(sheet):
    """Yields each square tile of the sheet, left to right and top to bottom, centered on CANVAS."""
    w, h = sheet.size
    tile = w // SHEET_COLS
    for row in range(h // tile):
        for col in range(SHEET_COLS):
            box = (col * tile, row * tile,
                   (col + 1) * tile, (row + 1) * tile)
            yield compose([sheet.crop(box)], FRAME_SIZE)


def slice_spritesheet(data, frames_dir):
    """Slices a spritesheet into centered frame PNGs, returns the frame count."""
    sheet = Image.open(io.BytesIO(data)).convert("RGBA")
    w, h = sheet.size
    tile = w // SHEET_COLS
    cols, rows = SHEET_COLS, h // tile
    print(f"({w}x{h} -> {cols}x{rows} grid of {tile}px) ", end="", flush=True)

    frames_dir.mkdir(exist_ok=True)
    n = 0
    try:
        for frame in sheet_frames(sheet):
            frame.save(frames_dir / f"{frames_dir.name}_frame_{n:03d}.png", "PNG")
            n += 1
    except BaseException:
        # a half-filled folder would be skipped as "already sliced" on the next run
        shutil.rmtree(frames_dir, ignore_errors=True)
        raise
    return n

# -- Jobs ----------------------------------------------------------------------

def build_series(counts):
    for url_pattern, name_pattern, start, end in PATTERNS:
        series = url_pattern.split("{")[0]
        print(f"\n--- {series}* (#{start:03d} -> #{end:03d}) ---")

        for n in range(start, end + 1):
            filename = url_pattern.format(n=n)
            name     = name_pattern.format(n=n)
            frames_dir = out_dir / name

            if (img_dir / f"{name}.png").exists():
                print(f"  skip     {name} (already in .img)")
                counts["skipped"] += 1
                continue
            if frames_dir.is_dir():
                print(f"  skip     {name} (already sliced)")
                counts["skipped"] += 1
                continue

            try:
                data = fetch_bytes(BASE_URL + filename)
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    print(f"  404      {filename} - stopping this series")
                    break
                print(f"  FAILED   {filename} - HTTP {e.code}: {e.reason}")
                counts["failed"] += 1
                continue
            except Exception as e:
                print(f"  FAILED   {filename} - {e}")
                counts["failed"] += 1
                continue

            print(f"  slicing  {filename} -> {name}/ ... ", end="", flush=True)
            try:
                frames = slice_spritesheet(data, frames_dir)
                print(f"done ({frames} frames)")
                counts["built"] += 1
            except Exception as e:
                print(f"FAILED - {e}")
                # keep the raw sheet so the failure can be inspected
                (out_dir / f"{name}.webp").write_bytes(data)
                counts["failed"] += 1


def build_duos(counts):
    duos = expand_duos()
    print(f"\n--- duos ({len(duos)}) ---")

    for left_name, right_name, out_file in duos:
        if (img_dir / out_file).exists():
            print(f"  skip     {out_file} (already in .img)")
            counts["skipped"] += 1
            continue
        if (out_dir / out_file).exists():
            print(f"  skip     {out_file} (already built)")
            counts["skipped"] += 1
            continue

        print(f"  building {out_file}  [{left_name}] + [{right_name}] ... ", end="", flush=True)
        try:
            tiles  = [fetch_image(BASE_URL + f"{slug}.webp") for slug in (left_name, right_name)]
            result = compose(tiles, SPRITE_SIZE)
            result.save(out_dir / out_file, "PNG")
            print("done")
            counts["built"] += 1
        except Exception as e:
            print(f"FAILED - {e}")
            counts["failed"] += 1

# -- Main ----------------------------------------------------------------------

def main():
    out_dir.mkdir(exist_ok=True)
    counts = {"built": 0, "skipped": 0, "failed": 0}
    build_series(counts)
    build_duos(counts)
    print(f"\nDone. Built: {counts['built']}  |  "
        f"Skipped: {counts['skipped']}  |  Failed: {counts['failed']}")


if __name__ == "__main__":
    main()
