from automaton_commons.gui.GuiBridge import GuiBridge
from automaton_commons.LibCommon import Click
from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution, _GameWinTitle
from automaton_commons.screen.navigation.ScreenNav import IsInScreen, OpenByKey
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Sleep, WinActivate
from zzz_automaton.battle.Battle import Battle
from zzz_automaton.battle.BattleMaster import BattleMaster
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.battle.teams.Team import Team
from zzz_automaton.Constants import BattleTrialType, CombatOptions
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Compendium import Compendium
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Back, Confirm
from zzz_automaton.utils.hotkeys.Key import Key


class BattleTrial(LibBattle):
    PERMANENT_TRIAL = PixelDef("0xFFFFFF", Position.C, AspectRatio.U, "BattleTrial.SIMULATED_BATTLE_TRIAL", {
        Resolution.FHD: [1805, 485, Offset.NONE],
        Resolution.QHD: [2400, 645, Offset.NONE]
    })
    EVENT_TRIAL = PixelDef("0xFFFFFF", Position.C, AspectRatio.U, "BattleTrial.TIDAL_WAVE", {
        Resolution.FHD: [1805, 729, Offset.NONE],
        Resolution.QHD: [2400, 970, Offset.NONE]
    })

    # "Start Challenge" button at the bottom of the floor select screen
    BOTTOM_RIGHT_BUTTON = PixelDef("", Position.R, AspectRatio.U, "BattleTrial.START_CHALLENGE", {
        Resolution.FHD: [2368, 1030, Offset.NONE],
        Resolution.QHD: [3150, 1370, Offset.NONE]
    })
    UNCHALLENGED = PixelDef("0x1C1C1C", Position.C, AspectRatio.U, "BattleTrial.UNCHALLENGED", {
        Resolution.FHD: [ 827,  177, Offset.NONE],
        Resolution.QHD: [1100,  235, Offset.NONE]
    })

    @staticmethod
    def NavigateToCombatBattleTrial():
        Logger.Log("+=+=+ NavigateToCombatBattleTrial +=+=+", LogLevel.DEBUG)
        if IsInScreen(Game.PHONE_CIRCLE, 25):
            Logger.Log("-- Called During Interactive/Basic auto", LogLevel.DEBUG)
            OpenByKey(Key.Compendium, Compendium.CLOSE_BUTTON, Game.PHONE_CIRCLE, 5000, 50, 20000, 0, 10)
            Compendium.ClickOnCombatTab()
            Compendium.ClickOnCompendiumOption(CombatOptions.BATTLE_TRIAL)

    @classmethod
    def ClickOnPermanentTower(cls):
        Logger.Log("+=+=+ ClickOnPermanentTower +=+=+", LogLevel.DEBUG)
        Click(cls.PERMANENT_TRIAL, 100)
        Confirm.OPTIONS_2.Click(300)

    @classmethod
    def ClickOnEventTower(cls):
        Logger.Log("+=+=+ ClickOnEventTower +=+=+", LogLevel.DEBUG)
        Click(cls.EVENT_TRIAL, 100)
        Confirm.OPTIONS_2.Click(300)

    # Blocks execution until the user picks a floor and clicks Continue, or stops.
    # Returns true to continue, false to stop.
    # AHK: an always-on-top Gui with Stop/Continue at the game center plus BATTLE_TRIAL_DLG_X/Y;
    # the GUI's confirm window has OK/Cancel and places itself.
    @staticmethod
    def WaitForUserFloorSelect(towerName):
        return GuiBridge.Confirm(towerName + "\nSelect a team, then click Continue.\n"
                                 "Close this dialog or click Stop to abort.", towerName)

    @classmethod
    def DoEventTower(cls, btType):
        Logger.Log("+=+=+ DoEventTower +=+=+", LogLevel.DEBUG)
        # Go to the Battle Trial screen
        if IsInScreen(Game.PHONE_CIRCLE, 25):
            cls.NavigateToCombatBattleTrial()
            if btType == BattleTrialType.PERMANENT:
                cls.ClickOnPermanentTower()
            else:
                cls.ClickOnEventTower()
        index = 1  # maybe store it in the state and we keep track of which floor we're on?
        battleResult = 0
        # If we're already in the Battle Trial screen
        if Back.WaitForBackNormalButton(10000):
            # Click the Continue Challenge button
            Click(cls.BOTTOM_RIGHT_BUTTON, 250)
            # AHK `while ... else`: the else runs only when the loop never iterates
            if battleResult >= 0:
                # DoBattleTrial returns None when the battle never started; AHK's "" >= 0 was false
                while (battleResult is not None) and (battleResult >= 0):
                    if cls.UNCHALLENGED.Wait(1001):
                        Sleep(200)
                        # Wait for the user to click continue
                        if cls.WaitForUserFloorSelect(btType):
                            # Click the Start Combat button
                            WinActivate(_GameWinTitle())
                            Click(cls.BOTTOM_RIGHT_BUTTON, 200)

                            Logger.Log("Starting Battle Trial Loop!", LogLevel.INFO)
                            BattleMaster.LoadPreset(Team.YSG_BT)
                            battleResult = Battle.DoBattleTrial(index)
                            index += 1
                        else:
                            return
            else:
                Logger.Log("Pausing!", LogLevel.INFO)
