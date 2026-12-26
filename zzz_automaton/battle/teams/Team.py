from dataclasses import dataclass

from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from zzz_automaton.screen.Offset import Offset


@dataclass(frozen=True)
class Agent:
    name: str
    id: int  # its AgentDatabase entry


# Team slot positions; module level so the nested classes below can key their maps by them
# (a Python class body cannot see the enclosing class's names).
ON_FIELD = 1
OFF_FIELD_1 = 2
OFF_FIELD_2 = 3


class Team:
    MIYABI = 1
    YSG = 2
    YSG2 = 3
    REMIELLE = 4
    TEST = 98  # dev mode only
    YSG_BT = 99

    ON_FIELD = ON_FIELD
    OFF_FIELD_1 = OFF_FIELD_1
    OFF_FIELD_2 = OFF_FIELD_2

    class Energy:
        ON = "0xFF0000"
        OFF = "0x848384"

        AREAS = {
            ON_FIELD: PixelDef("", Position.L, AspectRatio.U, "Energy.ON_FIELD", {
                Resolution.FHD: [ 386, 65,  561,  83, Offset.NONE],
                Resolution.QHD: [ 514, 87,  746, 110, Offset.NONE]
            }),
            OFF_FIELD_1: PixelDef("", Position.L, AspectRatio.U, "Energy.OFF_FIELD_1", {
                Resolution.FHD: [ 692, 65,  745,  83, Offset.NONE],
                Resolution.QHD: [ 921, 87,  991, 110, Offset.NONE]
            }),
            OFF_FIELD_2: PixelDef("", Position.L, AspectRatio.U, "Energy.OFF_FIELD_2", {
                Resolution.FHD: [ 877, 65,  927,  83, Offset.NONE],
                Resolution.QHD: [1167, 87, 1233, 110, Offset.NONE]
            })
        }

        # Checks the energy state of a character by their team slot position (1-3, left to right).
        # energyOn=true: returns true if the slot is the ON color
        # energyOn=false: returns true if the slot is the OFF color
        @classmethod
        def Check(cls, characterPosition, energyOn=True):
            if (characterPosition < ON_FIELD) or (characterPosition > OFF_FIELD_2):
                raise RuntimeError(f"Invalid character position: {characterPosition}. Only 1-3 allowed.")
            area = cls.AREAS[characterPosition].Get().Clone()
            color = cls.ON if energyOn else cls.OFF
            Logger.Log(f"Checking energy for position {characterPosition} with color {color}", LogLevel.VERBOSE)
            area.SetColor(color)
            return area.Wait(25)

    class DPS:
        # Portrait area (QHD): 200,68 to 265,133. Images: {name_lowercase}*.png in .img folder.
        # No spaces allowed in the name. Name is used in the left side of the conf ini for mindscape detection.
        MIYABI = Agent("Miyabi", 1091)
        YSG = Agent("YeShunguang", 1431)
        REMIELLE = Agent("Remielle", 1581)

        class ActiveResource:
            # Third of her 3 balls; the balls pulse when filled, so only the empty shade is stable
            REMIELLE_LAST_BALL_EMPTY = PixelDef("0x2C303E", Position.L, AspectRatio.U, "ActiveResource.REMIELLE_LAST_BALL_EMPTY", {
                Resolution.FHD: [192, 135, Offset.NONE],
                Resolution.QHD: [256, 180, Offset.NONE],
                Resolution.WQXGA: [256, 180, Offset.NONE]
            })
            # Right end of her bar: stays the empty shade until the bar is full
            REMIELLE_BAR_END_EMPTY = PixelDef("0x2C303E", Position.L, AspectRatio.U, "ActiveResource.REMIELLE_BAR_END_EMPTY", {
                Resolution.FHD: [204, 121, Offset.NONE],
                Resolution.QHD: [272, 161, Offset.NONE],
                Resolution.WQXGA: [272, 161, Offset.NONE]
            })
            MIYABI_FULL = PixelDef("0xE8FFFF", Position.L, AspectRatio.U, "ActiveResource.MIYABI_FULL", {
                Resolution.FHD: [230, 124, Offset.NONE],
                Resolution.QHD: [309, 165, Offset.NONE],
                Resolution.WQXGA: [309, 165, Offset.NONE]
            })
            YSG_FULL = PixelDef("0xFFFFFF", Position.L, AspectRatio.U, "ActiveResource.YSG_FULL", {
                Resolution.FHD: [217, 130, Offset.NONE],
                Resolution.QHD: [289, 173, Offset.NONE],
                Resolution.WQXGA: [289, 173, Offset.NONE]
            })
            YSG_FRAME = PixelDef("0x4F5064", Position.L, AspectRatio.U, "ActiveResource.YSG_FRAME", {
                Resolution.FHD: [250, 131, Offset.NONE],
                Resolution.QHD: [333, 175, Offset.NONE, "0x4B4C5D"],
                Resolution.WQXGA: [333, 175, Offset.NONE, "0x4B4C5D"]
            })
            VERDICT = PixelDef("0x404040", Position.L, AspectRatio.U, "ActiveResource.VERDICT", {
                Resolution.FHD: [382,  73, Offset.NONE],
                Resolution.QHD: [510, 100, Offset.NONE]
            })

        class OffFieldResource:
            # Third ball of her small gauge in the team bar, per off-field slot; empty shade assumed equal to the on-field one
            REMIELLE_LAST_BALL_EMPTY = {
                OFF_FIELD_1: PixelDef("0x2C303E", Position.L, AspectRatio.U, "OffFieldResource.REMIELLE_LAST_BALL_EMPTY_1", {
                    Resolution.FHD: [614, 104, Offset.NONE],
                    Resolution.QHD: [819, 139, Offset.NONE]
                }),
                OFF_FIELD_2: PixelDef("0x2C303E", Position.L, AspectRatio.U, "OffFieldResource.REMIELLE_LAST_BALL_EMPTY_2", {
                    Resolution.FHD: [795, 104, Offset.NONE],
                    Resolution.QHD: [1060, 139, Offset.NONE]
                })
            }

    class SUPPORT:
        # Portrait area (QHD): 200,68 to 265,133. Images: {name_lowercase}*.png in .img folder.
        YUZUHA = Agent("Yuzuha", 1411)
        ASTRA = Agent("Astra", 1311)
        LUCIA = Agent("Lucia", 1451)
        ZHAO = Agent("Zhao", 1341)
        SUNNA = Agent("Sunna", 1491)
        PHOENIX = Agent("Phoenix", 1641)
        VELINA = Agent("Velina", 1561)

        class ActiveResource:
            ASTRA = PixelDef("0xFFFFFF", Position.L, AspectRatio.U, "ActiveResource.ASTRA", {
                Resolution.FHD: [138, 126, Offset.NONE],
                Resolution.QHD: [185, 168, Offset.NONE],
                Resolution.WQXGA: [185, 168, Offset.NONE]
            })
            VEIL_100 = PixelDef("0x272A2A", Position.L, AspectRatio.U, "ActiveResource.VEIL_100", {
                Resolution.FHD: [220, 123, Offset.NONE],
                Resolution.QHD: [296, 164, Offset.NONE],
                Resolution.WQXGA: [296, 164, Offset.NONE]
            })
            VEIL_75 = PixelDef("0x272A2A", Position.L, AspectRatio.U, "ActiveResource.VEIL_75", {
                Resolution.FHD: [199, 123, Offset.NONE],
                Resolution.QHD: [267, 164, Offset.NONE],
                Resolution.WQXGA: [267, 164, Offset.NONE]
            })
            # Right end of the first Windbloom section (90 of 135): empty shade until she can hold E
            # Right end of the long Pyre section (90 of 120): empty shade until she can hold Basic for Purifying Flame
            PHOENIX_PYRE_90_EMPTY = PixelDef("0x262B29", Position.L, AspectRatio.U, "ActiveResource.PHOENIX_PYRE_90_EMPTY", {
                Resolution.FHD: [183, 125, Offset.NONE],
                Resolution.QHD: [244, 167, Offset.NONE],
                Resolution.WQXGA: [244, 167, Offset.NONE]
            })
            # Round dot at the end of her gauge: lit while she holds an Ascension (free Blazing Slash)
            PHOENIX_ASCENSION_EMPTY = PixelDef("0x262B29", Position.L, AspectRatio.U, "ActiveResource.PHOENIX_ASCENSION_EMPTY", {
                Resolution.FHD: [213, 125, Offset.NONE],
                Resolution.QHD: [284, 167, Offset.NONE],
                Resolution.WQXGA: [284, 167, Offset.NONE]
            })
            VELINA_WINDBLOOM_90_EMPTY = PixelDef("0x313234", Position.L, AspectRatio.U, "ActiveResource.VELINA_WINDBLOOM_90_EMPTY", {
                Resolution.FHD: [173, 126, Offset.NONE],
                Resolution.QHD: [230, 169, Offset.NONE],
                Resolution.WQXGA: [230, 169, Offset.NONE]
            })
            VEIL_0 = PixelDef("0x272A2A", Position.L, AspectRatio.U, "ActiveResource.VEIL_0", {
                Resolution.FHD: [140, 123, Offset.NONE],
                Resolution.QHD: [188, 164, Offset.NONE],
                Resolution.WQXGA: [188, 164, Offset.NONE]
            })

        class OffFieldResource:
            ASTRA = PixelDef("0xFFFFFF", Position.L, AspectRatio.U, "OffFieldResource.ASTRA", {
                Resolution.FHD: [762, 100, Offset.NONE],
                Resolution.QHD: [1024, 133, Offset.NONE]
            })
            ZHAO = PixelDef("0xFF6840", Position.L, AspectRatio.U, "OffFieldResource.ZHAO", {
                Resolution.FHD: [564, 90, 647, 106, Offset.NONE],
                Resolution.QHD: [754, 122, 862, 140, Offset.NONE, "0xFF6131"]
            })
            # Right end of her Frostbite bar per off-field slot: at 100 it pulses deep orange to pale yellow (red always > 0xE0; the blue fill stays < 0x50). Range checked with .tools/hud_dump.py
            # Slot 2 is slot 1 shifted by the same step as REMIELLE_LAST_BALL_EMPTY
            ZHAO_BAR_END_FULL = {
                OFF_FIELD_1: PixelDef("0xE4AE63", Position.L, AspectRatio.U, "OffFieldResource.ZHAO_BAR_END_FULL_1", {
                    Resolution.FHD: [627, 98, Offset.NONE],
                    Resolution.QHD: [836, 131, Offset.NONE]
                }),
                OFF_FIELD_2: PixelDef("0xE4AE63", Position.L, AspectRatio.U, "OffFieldResource.ZHAO_BAR_END_FULL_2", {
                    Resolution.FHD: [808, 98, Offset.NONE],
                    Resolution.QHD: [1077, 131, Offset.NONE]
                })
            }
