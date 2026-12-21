from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import MacroStopped, SetTimer
from zzz_automaton.battle.BattleMaster import BattleMaster
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.battle.PostBattle import PostBattle
from zzz_automaton.Constants import CombatStatus
from zzz_automaton.utils.reporting.Report import GlobalReport

BATTLE_TOGGLE = False
CURRENTLY_LOCKED = False


class Battle(LibBattle):

    @classmethod
    def DoBattle(cls, presetTeam):
        global BATTLE_TOGGLE, CURRENTLY_LOCKED
        BATTLE_TOGGLE = not BATTLE_TOGGLE  # toggle state

        if not BATTLE_TOGGLE:
            Logger.Log("!!!---!!! Manual Battle stopped by user.", LogLevel.INFO)
            return
        Logger.Log(f"!!!---!!! Manual Battle started! [Status of battleToggle: {int(BATTLE_TOGGLE)}]", LogLevel.DEBUG)
        try:
            BattleMaster.LoadPreset(presetTeam)

            cls.SwitchTo(BattleMaster.GetStartChar())
            BattleMaster.GetPreBattleFn()()
            cls.LockOnEnemy()

            # Repeat until you finish
            while BATTLE_TOGGLE:
                SetTimer(BattleMaster.GetMainLoopFn(), -1)

                if (not cls.IsInBattle(25)) and (PostBattle.EndBattle(1, 1) == CombatStatus.BATTLE_COMPLETED):
                    BATTLE_TOGGLE = False
                    CURRENTLY_LOCKED = False
        except MacroStopped:
            # A stop reloaded the AHK script, which reset both globals; a stopped thread here keeps them
            BATTLE_TOGGLE = False
            CURRENTLY_LOCKED = False
            raise

    # return 1 if user chose to stop after completing the battle
    # return 2 if user chose to stop after dying 3 times
    # return 3 if the manager held the run past its time limit (the runs left are skipped)
    # stopsRun: the macro ends if the team gives up (see PostBattle.KilledInAction)
    @classmethod
    def DoFarming(cls, selectedTypeID, totalRuns, currentRun=1, stopsRun=False):
        global CURRENTLY_LOCKED
        Logger.Log("+=+=+ DoFarming +=+=+", LogLevel.DEBUG)

        battling = cls.WaitingForIsInBattle()
        Logger.Log(f"--- Battle started! ID: {selectedTypeID}. Run: {currentRun}/{totalRuns}", LogLevel.DEBUG)

        # Do once in during combat
        BattleMaster.GetPreBattleFn()()
        cls.LockOnEnemy()

        # Repeat until you finish
        while battling:
            SetTimer(BattleMaster.GetMainLoopFn(), -1)

            # End loop early
            if cls.IsInBattle(10):
                continue

            endStatus = PostBattle.EndBattle(totalRuns, currentRun)
            if endStatus == CombatStatus.BATTLE_COMPLETED:
                battling = False
                CURRENTLY_LOCKED = False
                # stop after completing the battle
                return 1
            elif endStatus == CombatStatus.BATTLE_STOPPED:
                battling = False
                CURRENTLY_LOCKED = False
                return 3
            elif endStatus == CombatStatus.BATTLE_CONTINUE:
                battling = False
                CURRENTLY_LOCKED = False
                currentRun += 1
                # Continue in a new battle - propagate the recursion's 1/2 result
                return cls.DoFarming(selectedTypeID, totalRuns, currentRun, stopsRun)
            kiaStatus = PostBattle.KilledInAction(stopsRun)
            if kiaStatus == CombatStatus.KIA_RETRY:
                battling = False
                CURRENTLY_LOCKED = False
                # Continue after death. NH have 3 rewind chances
                return cls.DoFarming(selectedTypeID, totalRuns, currentRun, stopsRun)
            elif kiaStatus == CombatStatus.KIA_GIVE_UP:
                battling = False
                CURRENTLY_LOCKED = False
                GlobalReport.CombatDied(currentRun)
                # stop after dying 3 times
                return 2

    @classmethod
    def DoBattleTrial(cls, index):
        global CURRENTLY_LOCKED
        Logger.Log("+=+=+ DoBattleTrial +=+=+", LogLevel.DEBUG)

        battling = cls.WaitingForIsInBattle()

        # Do once in during combat
        BattleMaster.GetPreBattleFn()()
        cls.LockOnEnemy()

        # Repeat until you finish
        while battling:
            SetTimer(BattleMaster.GetMainLoopFn(), -1)

            # End loop early
            if cls.IsInBattle(10):
                continue

            endStatus = PostBattle.EndBattleTrialBattle(index)
            match endStatus:
                case CombatStatus.BATTLE_CONTINUE:
                    battling = False
                    CURRENTLY_LOCKED = False
                    index += 1
                    # Continue in a new battle
                    return index
                case CombatStatus.BATTLE_TRIAL_RESTART:
                    battling = False
                    CURRENTLY_LOCKED = False
                    # Repeat same battle - propagate the recursion's index / -1 result
                    return cls.DoBattleTrial(index)
                case CombatStatus.BATTLE_TRIAL_PAUSE:
                    battling = False
                    CURRENTLY_LOCKED = False
                    # stop after completing the battle
                    return -1
            # TODO figure out what happens when you die in the tower
            # kiaStatus = PostBattle.killed_in_action()
            # if kiaStatus == CombatStatus.KIA_RETRY:
            #     battling = False
            #     currentlyLocked = False
            #     # Continue after death. NH have 3 rewind chances
            #     cls.do_farming(selectedTypeID, totalRuns, currentRun)
            # elif kiaStatus == CombatStatus.KIA_GIVE_UP:
            #     battling = False
            #     currentlyLocked = False
            #     GlobalReport.add(Report.DEATH currentRun)
            #     PostBattle.end_battle(currentRun, currentRun)
            #     # stop after dying 3 times
            #     return 2
