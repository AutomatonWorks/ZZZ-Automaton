import traceback

from automaton_commons.LibCommon import (
    Click,
    FindExclamation,
    MoveCamera,
    SendKey,
    SendModKey,
)
from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.navigation.ScreenNav import (
    BackToScreen,
    IsInScreen,
    OpenByKey,
    ScreenNavError,
)
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.macros.DryRun import DryRun
from yorha import SetTimer, Sleep
from zzz_automaton.battle import Battle as battle_module
from zzz_automaton.battle.BattleMaster import BattleMaster
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.battle.PostBattle import PostBattle
from zzz_automaton.Constants import CombatStatus, TrainingOptions
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.types.StageDatabase import StageDatabase
from zzz_automaton.types.StageTypeDatabase import NotoriousHuntID, StageType
from zzz_automaton.ui_navigation.Compendium import Compendium
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Back
from zzz_automaton.utils.hotkeys.Key import Key
from zzz_automaton.utils.reporting.Report import GlobalReport, Report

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
    # stopsRun: the macro ends if the team gives up (see PostBattle.KilledInAction)
    @classmethod
    def DoNotoriousHunt(cls, selectedStageID, totalRuns, currentRun=1, doWalk=True, stopsRun=False):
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
            elif endStatus == CombatStatus.BATTLE_STOPPED:
                battling = False
                battle_module.CURRENTLY_LOCKED = False
                return 3
            elif endStatus == CombatStatus.BATTLE_CONTINUE:
                battling = False
                battle_module.CURRENTLY_LOCKED = False
                currentRun += 1
                # Continue in a new battle - propagate the recursion's 1/2 result
                return cls.DoNotoriousHunt(selectedStageID, totalRuns, currentRun, True, stopsRun)
            kiaStatus = PostBattle.KilledInAction(stopsRun)
            if kiaStatus == CombatStatus.KIA_RETRY:
                battling = False
                battle_module.CURRENTLY_LOCKED = False
                # Continue after death. NH have 3 rewind chances
                return cls.DoNotoriousHunt(selectedStageID, totalRuns, currentRun, False, stopsRun)
            elif kiaStatus == CombatStatus.KIA_GIVE_UP:
                battling = False
                battle_module.CURRENTLY_LOCKED = False
                GlobalReport.CombatDied(currentRun)
                # stop after dying 3 times
                return 2

    @classmethod
    def GoToArena(cls, notoriousHuntID):
        bossName = StageDatabase.GetInstance().GetNameByID(StageType.NOTORIOUS_HUNT, notoriousHuntID)
        Logger.Log(f"--- Walk to the battle arena: {bossName} (ID {notoriousHuntID})", LogLevel.INFO)
        match notoriousHuntID:
            case NotoriousHuntID.DEAD_END_BUTCHER:
                MoveCamera(-200)
                SendKey("w", 700)
                cls.PickNHResonia(1)
                Sleep(1500)
                cls.RunToArena(200, 2000)
            case NotoriousHuntID.CORRUPTION_COMPLEX:
                MoveCamera(150)
                SendKey("w", 1000)
                cls.PickNHResonia(2)
                Sleep(200)
                cls.RunToArena(0, 1800)
            case NotoriousHuntID.TWIN_MARIONETTES:
                SendKey("a", 200)
                MoveCamera(-50)
                SendKey("w", 600)
                cls.PickNHResonia(2)
                Sleep(1500)
                cls.RunToArena(200, 1400)
            case NotoriousHuntID.POMPEY:
                MoveCamera(200)
                SendKey("w", 1200)
                cls.PickNHResonia(2)
                cls.RunToArena(-150, 1500)
            case NotoriousHuntID.BRINGER:
                SendKey("a", 400)
                # MoveCamera(-200)
                SendKey("w", 500)
                cls.PickNHResonia(1)
                Sleep(500)
                cls.RunToArena(100, 700)
            case NotoriousHuntID.MIASMA_PRIEST:
                SendKey("a", 400)
                # MoveCamera(-200)
                SendKey("w", 500)
                cls.PickNHResonia(2)
                Sleep(500)
                cls.RunToArena(105, 2300)
            case NotoriousHuntID.WANDERING_HUNTER:
                SendKey("a", 600)
                # MoveCamera(-200)
                SendKey("w", 500)
                cls.PickNHResonia(2)
                Sleep(500)
                cls.RunToArena(135, 1000)
            case NotoriousHuntID.YE_SHIYUAN:
                SendKey("w", 1000)
                SendKey("a", 1200)
                cls.PickNHResonia(2)
                Sleep(800)
                cls.RunToArena(450, 1500)
                cls.WaitForYeShiyuanToLand()
            case NotoriousHuntID.SANGUINE_SWEEPER:
                SendKey("a", 400)
                SendKey("w", 600)
                cls.PickNHResonia(2)
                Sleep(500)
                cls.RunToArena(100, 1500)
            case NotoriousHuntID.GIRTABLULLU:
                SendKey("a", 400)
                SendKey("w", 600)
                cls.PickNHResonia(3)
                Sleep(500)
                cls.RunToArena(100, 500)
                Sleep(4000)
            case NotoriousHuntID.KUSARIKKU:
                SendKey("a", 550)
                SendKey("w", 600)
                cls.PickNHResonia(3)
                Sleep(500)
                cls.RunToArena(250, 400)
                Sleep(200)
            case NotoriousHuntID.NEWBORN_CHAIN:
                SendKey("a", 350)
                SendKey("w", 200)
                cls.PickNHResonia(3)
                Sleep(1000)
                cls.RunToArena(300, 1000)
                Sleep(200)
            case _:
                cls.WalkByDefault()

    @classmethod
    def WalkByDefault(cls):
        Logger.Log("No walk for this Notorious Hunt. Starting battle via default method.", LogLevel.INFO)
        cls.RunToArena(0, 2300)

    @staticmethod
    def WaitForYeShiyuanToLand():
        Logger.Log("Waiting for the boss to land.", LogLevel.DEBUG)
        Sleep(5700)
        SendKey("LShift")
        Sleep(1850)
        SendKey(Key.SwitchPrevious, 50)
        Sleep(1800)
        SendKey(Key.SwitchNext, 50)
        Logger.Log("Boss landed!", LogLevel.DEBUG)

    @classmethod
    def PickNHResonia(cls, resonia):
        SendKey(Key.Interact)
        Sleep(1000)
        if NotoriousHunt.RESONIA_SCREEN.Wait(5000):
            Sleep(200)
            SendKey(str(resonia))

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
            if IsInScreen(Compendium.CLOSE_BUTTON, 200, 10) and FindExclamation(Compendium.Tabs().TRAINING, 200, 0):
                Logger.Log("-- Called During Interactive/Basic auto", LogLevel.DEBUG)
                Compendium.ClickOnTrainingTab()
                Compendium.ClickOnCompendiumOption(TrainingOptions.NOTORIOUS_HUNT)
                if cls.WEEKLY_CHALLENGE.Wait(1001, 10):
                    Click(cls.WEEKLY_CHALLENGE)
                    Sleep(400)
                    if not DryRun.Skip("claim the Notorious Hunt weekly rewards", cls.CLAIM_ALL):
                        Click(cls.CLAIM_ALL)
                    GlobalReport.AddItem("done", Report.NOTOHUNT)
                Logger.Log("<---- ClaimNotoriousHuntRewards End", LogLevel.DEBUG)
                return
            if Back.WaitForBackNormalButton(200) and cls.EXCLAMATION.Wait(200):
                Logger.Log("-- Called after notoHunt!", LogLevel.DEBUG)
                Click(cls.EXCLAMATION)
                Sleep(400)
                if not DryRun.Skip("claim the Notorious Hunt rewards", cls.CLAIM_ALL):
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
                BackToScreen(Game.PHONE_CIRCLE, 10, 1400, 0)
            except ScreenNavError as navErr:
                GlobalReport.AddError(navErr)
            Game.EndScreen()

            # Report (including Error)
            GlobalReport.AddError(e)
            GlobalReport.EndReport()
