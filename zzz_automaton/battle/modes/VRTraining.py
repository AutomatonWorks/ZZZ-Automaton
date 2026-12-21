from automaton_commons.gui.GuiBridge import GuiBridge
from automaton_commons.LibCommon import AddOffset, Click, MouseWheel, SendKeyUntil
from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.input.GameInput import MouseMove
from automaton_commons.screen.navigation.ScreenNav import IsInScreen, ScreenNavError
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Sleep
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Navigation import Back

MISSING_COORDINATES_RULE = "-" * 45


class VRTraining:

    SWITCH_CHARACTER = PixelDef("0x37A626", Position.R, AspectRatio.U, "VRTraining.SWITCH_CHARACTER", {
        Resolution.FHD: [1835,  977, 2586, 1083, Offset.NONE],
        Resolution.QHD: [2440, 1300, 3440, 1440, Offset.NONE]
    })

    class Characters:
        FILTER = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "Characters.FILTER", {
            Resolution.FHD: [2326,  47, Offset.NONE],
            Resolution.QHD: [3093,  63, Offset.NONE]
        })
        THIRD = PixelDef("", Position.R, AspectRatio.U, "Characters.THIRD", {
            Resolution.FHD: [2205, 150, Offset.NONE],
            Resolution.QHD: [2933, 199, Offset.NONE]
        })
        SELECT = PixelDef("", Position.R, AspectRatio.U, "Characters.SELECT", {
            Resolution.FHD: [2494, 543, Offset.NONE],
            Resolution.QHD: [3317, 722, Offset.NONE]
        })

    class Settings:
        ENEMY_TYPE = PixelDef("", Position.R, AspectRatio.U, "Settings.ENEMY_TYPE", {
            Resolution.FHD: [2150, 241, Offset.NONE],
            Resolution.QHD: [2900, 320, Offset.NONE]
        })

        MOVING_ENEMIES = PixelDef("", Position.R, AspectRatio.U, "Settings.MOVING_ENEMIES", {
            Resolution.FHD: [2150, 332, Offset.NONE],
            Resolution.QHD: [2900, 441, Offset.NONE]
        })

        ENEMY_INVULNERABLE = PixelDef("", Position.R, AspectRatio.U, "Settings.ENEMY_INVULNERABLE", {
            Resolution.FHD: [2150, 411, Offset.NONE],
            Resolution.QHD: [2900, 547, Offset.NONE]
        })

        STUNNABLE_ENEMIES = PixelDef("", Position.R, AspectRatio.U, "Settings.STUNNABLE_ENEMIES", {
            Resolution.FHD: [2150, 495, Offset.NONE],
            Resolution.QHD: [2900, 658, Offset.NONE]
        })

        ENEMY_LEVEL = PixelDef("", Position.R, AspectRatio.U, "Settings.ENEMY_LEVEL", {
            Resolution.FHD: [2150, 577, Offset.NONE],
            Resolution.QHD: [2900, 767, Offset.NONE]
        })

        MAX_ER = PixelDef("", Position.R, AspectRatio.U, "Settings.MAX_ER", {
            Resolution.FHD: [2150, 663, Offset.NONE],
            Resolution.QHD: [2900, 882, Offset.NONE]
        })

        MAX_ASSIST_POINTS = PixelDef("", Position.R, AspectRatio.U, "Settings.MAX_ASSIST_POINTS", {
            Resolution.FHD: [2150, 744, Offset.NONE],
            Resolution.QHD: [2900, 988, Offset.NONE]
        })

        MAX_DECIBEL = PixelDef("", Position.R, AspectRatio.U, "Settings.MAX_DECIBEL", {
            Resolution.FHD: [2150,  829, Offset.NONE],
            Resolution.QHD: [2900, 1103, Offset.NONE]
        })

    @staticmethod
    def OpenSettings():
        Logger.Log("+=+=+ OpenSettings +=+=+", LogLevel.INFO)
        if IsInScreen(Back.NORMAL, 1000):
            Logger.Log("Already in Settings", LogLevel.INFO)
        else:
            LibBattle.WaitingForIsInBattle()
            Logger.Log("Opening Settings", LogLevel.INFO)
            if not SendKeyUntil("esc", Back.NORMAL):
                raise ScreenNavError("Couldn't open Settings")

    @staticmethod
    def ChangeSetting(pixel, option, scrolls=0):
        Logger.Log("+=+=+ ChangeSetting +=+=+", LogLevel.INFO)
        Click(pixel)

        # Scrolling part (if needed)
        if scrolls:
            pos = AddOffset(pixel.Get(), Offset.NONE, Offset.SETTINGS_OPTION.Get()).GetCoords()
            MouseMove(pos[0], pos[1])  # Move mouse to the right of the setting to prevent misclicks
            Sleep(300)
            MouseWheel("WheelDown", scrolls)

        # Clicking part
        calcedOffset = Offset.SETTINGS_OPTION.Get() * option
        pos = AddOffset(pixel.Get(), Offset.NONE, calcedOffset).GetCoords()
        Click(pos, 300)
        Sleep(500)

    @classmethod
    def PrepareSettings(cls):
        Logger.Log("+=+=+ PrepareSettings +=+=+", LogLevel.INFO)

        # First open the settings
        cls.OpenSettings()

        # Next toggle the specific setting options to the default options
        cls.ChangeSetting(cls.Settings.ENEMY_TYPE, 4, 7)
        cls.ChangeSetting(cls.Settings.MOVING_ENEMIES, 2)
        cls.ChangeSetting(cls.Settings.ENEMY_INVULNERABLE, 1)
        cls.ChangeSetting(cls.Settings.STUNNABLE_ENEMIES, 2)
        cls.ChangeSetting(cls.Settings.ENEMY_LEVEL, 3, 5)
        cls.ChangeSetting(cls.Settings.MAX_ER, 1)

        # Open Battle again to apply the MAX ER setting
        LibBattle.BackToBattle()

        # Open settings again to disable the MAX ER setting again
        cls.OpenSettings()
        cls.ChangeSetting(cls.Settings.MAX_ER, 2)

    # When not using any parameters, the function will end in a specific screen and tell you what you need to do via a MsgBox
    # Else its manually doable by:
    # X and Y are the coordinates of the third teammate in the following screen and situation:
    # - in the characters screen, when clicking on SWITCH CHARACTER
    # - unselected so that the current team only consists of Chara 1 and Chara 2
    # Press via ShowPixelHK on that characters position and use the coordinates
    @classmethod
    def ResetTeamRessources(cls, x=0, y=0):
        Logger.Log("+=+=+ ResetTeamRessources +=+=+", LogLevel.INFO)
        CHARACTER_POSITION = [x, y]

        # Open settings
        cls.OpenSettings()

        # Click the reset team ressources button
        cls.SWITCH_CHARACTER.Click(1000)
        if cls.Characters.FILTER.Wait(2000):
            Click(cls.Characters.THIRD, 500)
            Click(cls.Characters.SELECT, 500)

        IsInScreen(Back.NORMAL, 3000)
        cls.SWITCH_CHARACTER.Click(1000)
        if cls.Characters.FILTER.Wait(2000):
            if (x == 0) or (y == 0):
                GuiBridge.Alert(
                    "⚠  Coordinates for the third character are not set!\n\n"
                    + MISSING_COORDINATES_RULE + "\n\n"
                    + "To fix this, follow these steps:\n\n"
                    + "  1.  Hover over the third character in your team\n"
                    + "       and press the ShowPixelHK key.\n\n"
                    + "  2.  Write down the X and Y coordinates shown.\n\n"
                    + "  3.  Switch to the third character, then open\n"
                    + "       suites/macro_suites.py.\n\n"
                    + "  4.  In handle_current_context(), change:\n\n"
                    + "        VRTraining.reset_team_ressources()\n\n"
                    + "       to:\n\n"
                    + "        VRTraining.reset_team_ressources(X, Y)\n\n"
                    + "  5.  Save the file, reload the script and retry.\n\n"
                    + MISSING_COORDINATES_RULE,
                    "Battle Setup - Missing Coordinates")
                return
            Click(CHARACTER_POSITION, 500)
            Click(cls.Characters.SELECT, 500)

        IsInScreen(Back.NORMAL, 3000)
        Sleep(1000)
        cls.ChangeSetting(cls.Settings.MAX_ER, 1)

        # Open Battle again to apply the MAX ER setting
        LibBattle.BackToBattle()

        # Open settings again to disable the MAX ER setting again
        cls.OpenSettings()
        cls.ChangeSetting(cls.Settings.MAX_ER, 2)
