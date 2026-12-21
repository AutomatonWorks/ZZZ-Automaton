from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Sleep, TickCount
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.hollow_zero.maze.MazeBoard import MazeBoard

# =====================================================
# The fight of a combat stage, once the enemies are reached: charge, then fight until the board is back.
# MazeNavigation is imported inside run: maze_navigation.py imports this module (AHK #Include cycle).
# =====================================================

class MazeFight:
    FIGHT_TIMEOUT = 300000
    FIGHT_GAP_MS = 1500
    GAP_POLL_MS = 50
    CHARGE_DELAY_MS = 1000

    # Returns True when the fight is over, False when it did not end within FIGHT_TIMEOUT.
    @classmethod
    def Run(cls, team):
        from zzz_automaton.hollow_zero.maze.MazeNavigation import MazeNavigation
        Logger.Log("+=+=+ MazeFight.Run +=+=+", LogLevel.DEBUG)
        initialBuffs = team["initialBuffs"]
        combatLoop = team["combatLoop"]

        Sleep(cls.CHARGE_DELAY_MS)
        if MazeNavigation.IsGameActive() and LibBattle.IsInBattle(25):
            initialBuffs()
        else:
            Logger.Log(f"Fight: not on the battlefield after {cls.CHARGE_DELAY_MS} ms, no charge.", LogLevel.DEBUG)

        start = TickCount()
        gapStart = 0
        while (TickCount() - start) < cls.FIGHT_TIMEOUT:
            if not MazeNavigation.IsGameActive():
                Sleep(MazeNavigation.POLL_MS)
                continue
            if LibBattle.IsInBattle(25):
                if gapStart:
                    Logger.Log(f"Fight: HUD back after {TickCount() - gapStart} ms", LogLevel.DEBUG)
                gapStart = 0
                combatLoop()
                continue
            if MazeBoard.SKIP_ICON.Wait(25, MazeBoard.ICON_VARIATION, False):
                Logger.Log(f"Fight over: the board is back after {TickCount() - start} ms", LogLevel.DEBUG)
                return True
            if not gapStart:
                Logger.Log(f"Fight: the battlefield HUD is gone, waiting up to {cls.FIGHT_GAP_MS} ms", LogLevel.DEBUG)
                gapStart = TickCount()
            elif (TickCount() - gapStart) > cls.FIGHT_GAP_MS:
                Logger.Log(f"Fight over: no HUD for {cls.FIGHT_GAP_MS} ms after {TickCount() - start} ms", LogLevel.DEBUG)
                return True
            Sleep(cls.GAP_POLL_MS)
        Logger.Log("Fight timed out.", LogLevel.WARN)
        return False
