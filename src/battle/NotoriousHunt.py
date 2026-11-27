import traceback

from automaton_commons.LibCommon import Click, FindExclamation, MoveCamera, SendKey, SendModKey
from automaton_commons.screen.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.ScreenNav import BackToScreen, IsInScreen, OpenByKey, ScreenNavError
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.Logger import Logger, LogLevel
from yorha import SetTimer, Sleep
from zzz_automaton.battle import Battle as battle_module
from zzz_automaton.battle.BattleMaster import BattleMaster
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.battle.PostBattle import PostBattle
from zzz_automaton.Constants import CombatStatus, TrainingOptions
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Compendium import Compendium
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Back
from zzz_automaton.utils.Key import Key
from zzz_automaton.utils.Report import GlobalReport, Report

# ========================================
# Notorious Hunts functions
# ========================================


class NotoriousHunt(LibBattle):
    RESONIA_SCREEN = PixelDef("0xC01C00", Position.L, AspectRatio.U, "NotoriousHunt.RESONIA_SCREEN", {
        Resolution.FHD: [26, 540, Offset.NONE],
        Resolution.QHD: [35, 720, Offset.NONE]
    })
    EXCLAMATION = PixelDef("0xFF0100", Position.L, AspectRatio.U, "NotoriousHunt.EXCLAMATION", {
        Resolution.FHD: [160,  967, Offset.NONE],
        Resolution.QHD: [215, 1289, Offset.NONE]
    })
    WEEKLY_CHALLENGE = PixelDef("0xFF0100", Position.C, AspectRatio.U, "NotoriousHunt.WEEKLY_CHALLENGE", {
        Resolution.FHD: [1673, 366, Offset.NONE],
        Resolution.QHD: [2243, 486, Offset.NONE]
    })
    CLAIM_ALL = PixelDef("",         Position.C, AspectRatio.U, "NotoriousHunt.CLAIM_ALL", {
        Resolution.FHD: [1640, 360, Offset.NONE],
        Resolution.QHD: [2204, 480, Offset.NONE]
    })

    # Special case for Notorious Hunt battles that always retry on death
    # return 1 if user chose to stop after completing the battle
    # return 2 if user chose to stop after dying 3 times
    @classmethod
    def DoNotoriousHunt(cls, selectedStageID, totalRuns, currentRun=1, doWalk=True):
        Logger.Log("+=+=+ DoNotoriousHunt +=+=+", LogLevel.DEBUG)

        battling = cls.WaitingForIsInBattle()
        Logger.Log(f"--- Notorious Hunt Battle started! Run: {currentRun}/{totalRuns}", LogLevel.DEBUG)

        if doWalk:
            cls.GoToArena(selectedStageID)

        # Do once in during combat
        BattleMaster.GetPreBattleFn()()
        cls.LockOnEnemy()

        # Repeat until you finish. OR DIE.
        while battling:
            SetTimer(BattleMaster.GetMainLoopFn(), -1)

            # End loop early
            if cls.IsInBattle(10):
                continue

            endStatus = PostBattle.EndBattle(totalRuns, currentRun)
            if endStatus == CombatStatus.BATTLE_COMPLETED:
                battling = False
                battle_module.CURRENTLY_LOCKED = False
                # stop after completing the battle
                return 1
            elif endStatus == CombatStatus.BATTLE_CONTINUE:
                battling = False
                battle_module.CURRENTLY_LOCKED = False
                currentRun += 1
                # Continue in a new battle - propagate the recursion's 1/2 result
                return cls.DoNotoriousHunt(selectedStageID, totalRuns, currentRun, True)
            kiaStatus = PostBattle.KilledInAction()
            if kiaStatus == CombatStatus.KIA_RETRY:
                battling = False
                battle_module.CURRENTLY_LOCKED = False
                # Continue after death. NH have 3 rewind chances
                return cls.DoNotoriousHunt(selectedStageID, totalRuns, currentRun, False)
            elif kiaStatus == CombatStatus.KIA_GIVE_UP:
                battling = False
                battle_module.CURRENTLY_LOCKED = False
                GlobalReport.CombatDied(currentRun)
                PostBattle.EndBattle(currentRun, currentRun)
                # stop after dying 3 times
                return 2

    @classmethod
    def GoToArena(cls, notoriousHuntID):
        Logger.Log(f"--- Walk to the battle arena. NotoHunt ID: {notoriousHuntID}", LogLevel.INFO)
        if notoriousHuntID == 1:
            Logger.Log("--- Dead End Butcher", LogLevel.INFO)
            MoveCamera(-200)
            SendKey("w", 700)
            cls.PickNHResonia(1)
            Sleep(1500)
            cls.RunToArena(200, 2000)
        elif notoriousHuntID == 2:
            Logger.Log("--- Unknown Corruption Complex", LogLevel.INFO)
            MoveCamera(150)
            SendKey("w", 1000)
            cls.PickNHResonia(2)
            Sleep(200)
            cls.RunToArena(0, 1800)
        elif notoriousHuntID == 3:
            Logger.Log("--- Twin Marionettes", LogLevel.INFO)
            SendKey("a", 200)
            MoveCamera(-50)
            SendKey("w", 600)
            cls.PickNHResonia(2)
            Sleep(1500)
            cls.RunToArena(200, 1400)
        elif notoriousHuntID == 4:
            Logger.Log("--- Pompey", LogLevel.INFO)
            MoveCamera(200)
            SendKey("w", 1200)

            cls.PickNHResonia(2)
            cls.RunToArena(-150, 1500)
        elif notoriousHuntID == 5:
            Logger.Log("--- Bringer", LogLevel.INFO)
            SendKey("a", 400)
            # MoveCamera(-200)
            SendKey("w", 500)

            cls.PickNHResonia(1)
            Sleep(500)
            cls.RunToArena(100, 700)
        elif notoriousHuntID == 6:
            Logger.Log("--- Miasma Priest", LogLevel.INFO)
            SendKey("a", 400)
            # MoveCamera(-200)
            SendKey("w", 500)

            cls.PickNHResonia(2)
            Sleep(500)
            cls.RunToArena(105, 2300)
        elif notoriousHuntID == 7:
            Logger.Log("--- Wandering Hunter", LogLevel.INFO)
            SendKey("a", 600)
            # MoveCamera(-200)
            SendKey("w", 500)

            cls.PickNHResonia(2)
            Sleep(500)
            cls.RunToArena(135, 1000)
        elif notoriousHuntID == 8:
            Logger.Log("--- Ye Shiyuan the Thrall", LogLevel.INFO)
            SendKey("w", 1000)
            SendKey("a", 1200)

            cls.PickNHResonia(2)
            Sleep(800)
            cls.RunToArena(450, 1500)
            Logger.Log("Waiting for the boss to land.", LogLevel.DEBUG)
            Sleep(5700)
            SendKey("LShift")
            Sleep(1850)
            SendKey(Key.SwitchPrevious, 50)
            Sleep(1800)
            SendKey(Key.SwitchNext, 50)
            Logger.Log("Boss landed!", LogLevel.DEBUG)
        elif notoriousHuntID == 9:
            Logger.Log("--- Sanguine Sweeper", LogLevel.INFO)
            SendKey("a", 400)
            SendKey("w", 600)

            cls.PickNHResonia(2)
            Sleep(500)
            cls.RunToArena(100, 1500)
        elif notoriousHuntID == 10:
            Logger.Log("--- Girtablullu", LogLevel.INFO)
            SendKey("a", 400)
            SendKey("w", 600)

            cls.PickNHResonia(3)
            Sleep(500)
            cls.RunToArena(100, 500)
            Sleep(4000)
        elif notoriousHuntID == 11:
            Logger.Log("--- Kusarikku", LogLevel.INFO)
            SendKey("a", 550)
            SendKey("w", 600)

            cls.PickNHResonia(3)
            Sleep(500)
            cls.RunToArena(250, 400)
            Sleep(200)
        else:
            Logger.Log("Unknown Notorious Hunt ID. Starting battle via default method.", LogLevel.INFO)
            cls.RunToArena(0, 2300)

    @classmethod
    def PickNHResonia(cls, resonia):
        SendKey(Key.Interact)
        Sleep(1300)
        if NotoriousHunt.RESONIA_SCREEN.Wait(2000):
            if resonia == 1:
                SendKey("1")
            elif resonia == 2:
                SendKey("2")
            elif resonia == 3:
                SendKey("3")

    @classmethod
    def RunToArena(cls, xCameraMovement, time):
        if cls.WaitingForIsInBattle():
            MoveCamera(xCameraMovement)
            Sleep(50)
            SendModKey("LShift", "w", time)
            Sleep(50)

    @classmethod
    def ClaimNotoriousHuntRewards(cls):
        Logger.Log("----> ClaimNotoriousHuntRewards Start", LogLevel.DEBUG)

        try:
            if IsInScreen(Game.PHONE_CIRCLE, 200):
                if Game.CompendiumEXChecker():
                    OpenByKey(Key.Compendium, Compendium.CLOSE_BUTTON, Game.PHONE_CIRCLE, 5000, 50, 20000, 0, 10)
                else:
                    return
            if IsInScreen(Compendium.CLOSE_BUTTON, 200, 10) and FindExclamation(Compendium.TRAINING_TAB, 200, 0):
                Logger.Log("-- Called During Interactive/Basic auto", LogLevel.DEBUG)
                Compendium.ClickOnTrainingTab()
                Compendium.ClickOnCompendiumOption(TrainingOptions.NOTORIOUS_HUNT)
                if cls.WEEKLY_CHALLENGE.Wait(1001, 10):
                    Click(cls.WEEKLY_CHALLENGE)
                    Sleep(400)
                    Click(cls.CLAIM_ALL)
                    GlobalReport.AddItem("done", Report.NOTOHUNT)
                Logger.Log("<---- ClaimNotoriousHuntRewards End", LogLevel.DEBUG)
                return
            if Back.WaitForBackNormalButton(200) and cls.EXCLAMATION.Wait(200):
                Logger.Log("-- Called after notoHunt!", LogLevel.DEBUG)
                Click(cls.EXCLAMATION)
                Sleep(400)
                Click(cls.CLAIM_ALL)
                GlobalReport.AddItem("done", Report.NOTOHUNT)
            else:
                GlobalReport.AddItem("locked", Report.NOTOHUNT, Report.ALREADY_CLAIMED)
            Logger.Log("<---- ClaimNotoriousHuntRewards End", LogLevel.DEBUG)
            return
        except Exception as e:
            Logger.Log(str(e), LogLevel.ERROR)
            Logger.Log(traceback.format_exc(), LogLevel.ERROR)
            try:
                BackToScreen(Game.PHONE_CIRCLE, 10, 1000, 400)
            except ScreenNavError as navErr:
                GlobalReport.AddError(navErr)
            Game.EndScreen()

            # Report (including Error)
            GlobalReport.AddError(e)
            GlobalReport.EndReport()
