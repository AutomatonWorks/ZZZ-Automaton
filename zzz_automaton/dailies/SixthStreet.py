import copy

from automaton_commons.LibCommon import Click, SendKey
from automaton_commons.screen.LibScreen import AspectRatio, GetGameCenter, Position, Resolution
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.Logger import Logger, LogLevel
from yorha import Sleep
from zzz_automaton.Constants import Coffee
from zzz_automaton.dailies.LibDailies import DailyDescriptor, LibDailies
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Back, Confirm
from zzz_automaton.utils.Key import Key


# TODO
class SixthStreet:
    class Coffee:
        LOCKED = PixelDef("0x101110", Position.C, AspectRatio.U, "Coffee.LOCKED", {
            Resolution.FHD: [ 855,  885, Offset.NONE],
            Resolution.QHD: [1155, 1180, Offset.NONE]
        })
        COFFEE_1 = PixelDef("", Position.C, AspectRatio.U, "Coffee.COFFEE_1", {
            Resolution.FHD: [670,  850, Offset.NONE],
            Resolution.QHD: [900, 1150, Offset.NONE]
        })
        COFFEE_2 = PixelDef("", Position.C, AspectRatio.U, "Coffee.COFFEE_2", {
            Resolution.FHD: [ 870,  850, Offset.NONE],
            Resolution.QHD: [1170, 1150, Offset.NONE]
        })
        ORDER = PixelDef("0xFFC300", Position.R, AspectRatio.U, "Coffee.ORDER", {
            Resolution.FHD: [2313,  983, Offset.NONE],
            Resolution.QHD: [3111, 1311, Offset.NONE]
        })

    class Howl:
        SCRATCH_CARD = PixelDef("", Position.R, AspectRatio.U, "Howl.SCRATCH_CARD", {
            Resolution.FHD: [140,  937, Offset.NONE],
            Resolution.QHD: [185, 1250, Offset.NONE]
        })

    @classmethod
    def GetDailies(cls):
        return [
            DailyDescriptor("sixthstreet.coffee", cls.GetCoffee, True),
            DailyDescriptor("sixthstreet.howl", cls.ClaimHowl, True),
            DailyDescriptor("sixthstreet.video", cls.VideoStore, True),
        ]

    @classmethod
    def GetCoffee(cls):
        Logger.Log("----> GetCoffee 6th Street Start", LogLevel.DEBUG)

        coffeeSelection = LibDailies.ReadCoffeeSelection()

        # # Walk forward a bit
        SendKey("w", 400)
        # Talk to Coff
        SendKey(Key.Interact)

        coffeeCoords = cls.Coffee.COFFEE_1 if coffeeSelection == Coffee.SPECIAL else cls.Coffee.COFFEE_2
        # Wait for the coffee choices to appear
        if Back.WaitForBackNormalButton():
            Sleep(350)
            # Defaulting to coffee1 in case the Special coffee wasn't unlocked.
            if cls.Coffee.LOCKED.Wait(201):
                Logger.Log("Special coffee is locked, defaulting to espresso.", LogLevel.WARN)
                coffeeCoords = cls.Coffee.COFFEE_1
            Click(copy.copy(coffeeCoords), 300)
            Click(cls.Coffee.ORDER, 500)
            # Wait for the coffee animation to start and become skippable
            Game.Dialogue.SKIP.Click(5005, 0, 300)
        Logger.Log("<---- GetCoffee 6th Street End", LogLevel.DEBUG)

    @classmethod
    def ClaimHowl(cls):
        Logger.Log("----> ClaimHowl 6th Street Start", LogLevel.DEBUG)
        # # Walk forward a bit
        SendKey("w", 800)
        # Talk to the Doggo
        SendKey(Key.Interact)
        # Wait for the doggo screen
        if Back.WaitForBackNormalButton():
            Sleep(350)
            # Click on the scratch card
            Click(cls.Howl.SCRATCH_CARD, 400)
            Sleep(200)

            # Scratch the card!
            center = GetGameCenter()
            centerW = center[0]
            centerH = center[1] + 25
            LibDailies.MouseSpiral(centerW, centerH, 8, 10, 0, 1, 250)

            # Wait for the dog reward screen to appear
            Confirm.OPTION_1.Wait(5006)
        Logger.Log("<---- ClaimHowl 6th Street End", LogLevel.DEBUG)

    @staticmethod
    def VideoStore():
        Logger.Log("----> VideoStore 6th Street Start", LogLevel.DEBUG)

        # Walk forward a bit
        SendKey("w", 200)
        # Talk to Twentie
        SendKey(Key.Interact)

        LibDailies.OpenVideoStore()

        Logger.Log("<---- VideoStore 6th Street End", LogLevel.DEBUG)
