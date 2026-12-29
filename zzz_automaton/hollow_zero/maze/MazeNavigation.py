from automaton_commons.gui.overlay.StatusOverlay import StatusOverlay
from automaton_commons.i18n.Locale import Locale
from automaton_commons.LibCommon import SendKey
from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution, _GameWinTitle
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Sleep, TickCount, WinActive
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.Constants import MazeTile
from zzz_automaton.hollow_zero.maze.MazeBoard import MazeBoard
from zzz_automaton.hollow_zero.maze.MazeDotReader import MazeDotReader
from zzz_automaton.hollow_zero.maze.MazeIdentifier import MazeIdentifier
from zzz_automaton.hollow_zero.maze.MazeNearMatch import MazeNearMatch
from zzz_automaton.hollow_zero.maze.MazePlanner import MazePlanner
from zzz_automaton.hollow_zero.maze.MazePlayback import MazePlayback
from zzz_automaton.hollow_zero.maze.Mazes import Maze
from zzz_automaton.hollow_zero.maze.MazeTravel import MazeTravel
from zzz_automaton.hollow_zero.MazeCombat import MazeCombat
from zzz_automaton.hollow_zero.MazeEvents import MazeEvents
from zzz_automaton.hollow_zero.MazeFight import MazeFight
from zzz_automaton.screen.Offset import Offset

# =======================================================================================
# Walks the TV boards (5x5 mazes and the 9x7 rest area)
# Tiles are [row, col] 1-based; collected/openedGates/visitedTiles are keyed by 1-based cell index.
# =======================================================================================

class MazeNavigation:
    # The rest area reward tile, purple while it still gives a reward, greyed out once the week's rewards are all taken
    REST_REWARD_TILE = PixelDef("0x6050D0", Position.C, AspectRatio.U, "MazeNavigation.REST_REWARD_TILE", {
        Resolution.FHD: [1800, 335, 1875, 395, Offset.NONE],
        Resolution.QHD: [2413, 447, 2513, 527, Offset.NONE]
    })
    REWARD_TILE_VARIATION = 40

    # Timing
    POLL_MS = 100
    # Second read of a board, the one that confirms the first: long enough for a running player to leave the tile
    CONFIRM_MS = 250
    # Poll while an event or a dialogue is on screen, the keys that dismiss it go out on every poll
    EVENT_POLL_MS = 20
    # The board is up, stable and the player is still on the tile he started from: the move did not go through
    STILL_MS = 900
    MOVE_TIMEOUT = 120000
    STUCK_LIMIT = 3
    GOAL_PRESS_MS = 500
    GOAL_TIMEOUT = 10000
    OPTION_PRESS_MS = 800
    STEP_TIMEOUT = 4000
    STEP_RETRIES = 3
    REWARD_SETTLE_MS = 1500

    maze = False
    collected = {}
    openedGates = {}
    visitedTiles = {}
    rewardsTaken = 0
    floorsCleared = 0
    # The tile the move in progress heads for (travel target or the step's next tile), False between moves
    moveDestination = False
    # Set when a rest area shows its reward greyed out, the run stops right there
    rewardsCapped = False
    # Set once the goal of a rest area was pressed, until another maze shows up
    restAreaLeft = False
    restAreasEntered = 0
    # Put in front of the overlay step, the caller sets it to say which run this is
    stepPrefix = ""

    # =====================================================
    # Main loop
    # =====================================================

    # Pass a maze to skip identifying the first board. The rest area is recognized on its own too.
    # With a reward limit the run stops once that many rewards were collected, counted over every board.
    @classmethod
    def Run(cls, fixedMaze=False, rewardLimit=0):
        Logger.Log("+=+=+ MazeNavigation.Run +=+=+", LogLevel.DEBUG)
        cls.ResetRunState(fixedMaze)
        stuck = 0

        grid = cls.WaitForBoard()
        while grid:
            player = MazeBoard.FindPlayer(grid)
            pattern = MazeBoard.GridToString(grid)
            resolved = MazeIdentifier.ResolveNear(cls.maze, pattern)
            if not cls.OnMazeResolved(resolved):
                return True

            cls.MarkVisited(player)
            if rewardLimit and (cls.rewardsTaken >= rewardLimit):
                Logger.Log(f"Reward {cls.rewardsTaken}/{rewardLimit} collected, the maze run is done.", LogLevel.INFO)
                # The reward popup opens a moment after stepping on the tile, it is cleared before handing over.
                Sleep(cls.REWARD_SETTLE_MS)
                cls.WaitForBoard()
                return True
            target = cls.NextTarget(grid, player)

            if (player[0] == target[0]) and (player[1] == target[1]):
                Logger.Log("Maze goal reached: " + cls.maze.name, LogLevel.INFO)
                if not cls.EnterGoal():
                    return False
                # The Gatekeeper fight and its rewards are handled while waiting, then the next floor is identified again.
                cls.LeaveMaze(True)
                grid = cls.WaitForBoard()
                if not grid:
                    Logger.Log("No board after the goal, the run is over.", LogLevel.INFO)
                    return True
                continue

            keys = MazePlanner.PlanKeys(grid, player, target[0], target[1], cls.maze)
            if not keys:
                Logger.Log(f"No path to [{target[0] - 1},{target[1] - 1}] in '{cls.maze.name}'. Pattern: {pattern}", LogLevel.ERROR)
                return False
            Logger.Log(f"Player [{player[0] - 1},{player[1] - 1}] to [{target[0] - 1},{target[1] - 1}] plan: {MazePlanner.JoinKeys(keys)}", LogLevel.DEBUG)

            nextBoard = cls.MoveTowards(player, keys)
            if not nextBoard:
                stuck += 1
                if stuck >= cls.STUCK_LIMIT:
                    Logger.Log(f"Player did not move after {stuck} attempts.", LogLevel.ERROR)
                    return False
                nextBoard = cls.WaitForBoard()
            else:
                stuck = 0
            grid = nextBoard

        Logger.Log("Maze board never became ready.", LogLevel.ERROR)
        return False

    @classmethod
    def ResetRunState(cls, fixedMaze):
        cls.maze = fixedMaze
        MazeNearMatch.Reset()
        cls.collected = {}
        cls.openedGates = {}
        MazeTravel.travelFailures = 0
        cls.visitedTiles = {}
        cls.rewardsTaken = 0
        cls.rewardsCapped = False
        cls.restAreaLeft = False
        cls.restAreasEntered = 0
        cls.floorsCleared = 0

    # Takes the maze the board was identified as, resetting the per-maze state when it is a new one.
    # Returns False when the rest area shows its reward greyed out, the run stops right there.
    @classmethod
    def OnMazeResolved(cls, resolved):
        if resolved is not cls.maze:
            Logger.Log("Maze identified: " + resolved.name, LogLevel.DEBUG)
            # The rest area the goal press is still leaving: its reward tile is greyed because this run took it
            if (resolved is Maze.REST_AREA) and cls.restAreaLeft:
                Logger.Log("Still the rest area that was just left, the goal is pressed again.", LogLevel.DEBUG)
            else:
                cls.collected = {}
                cls.openedGates = {}
                cls.visitedTiles = {}
                if resolved is Maze.REST_AREA:
                    cls.restAreasEntered += 1
                if (resolved is Maze.REST_AREA) and (not cls.REST_REWARD_TILE.Wait(25, cls.REWARD_TILE_VARIATION, False)):
                    Logger.Log("The rest area reward is greyed out, this week's rewards are all taken.", LogLevel.INFO)
                    cls.rewardsCapped = True
                    return False
        if resolved is not Maze.REST_AREA:
            cls.restAreaLeft = False
        cls.maze = resolved
        if cls.maze is Maze.REST_AREA:
            StatusOverlay.Step(cls.stepPrefix + Locale.Get("step.in_rest_area").replace("{n}", str(cls.restAreasEntered)))
        else:
            StatusOverlay.Step(f"{cls.stepPrefix}{Locale.Get('step.in_maze')} ({cls.maze.name})")
        return True

    # One move along the plan: travelling when it is worth it, the keys otherwise. Returns the next board or False.
    @classmethod
    def MoveTowards(cls, player, keys):
        MazeTravel.OpenGateBefore(player, keys[0])
        nextBoard = False
        travel = MazeTravel.TravelTarget(player, keys) if (MazeTravel.travelFailures < MazeTravel.TRAVEL_FAILURE_LIMIT) else False
        try:
            if travel:
                cls.moveDestination = travel
                nextBoard = MazeTravel.Travel(player, travel)
                if nextBoard:
                    MazeTravel.travelFailures = 0
                else:
                    MazeTravel.travelFailures += 1
                    Logger.Log(f"Travel: the player did not move ({MazeTravel.travelFailures}/{MazeTravel.TRAVEL_FAILURE_LIMIT}), back to the keys", LogLevel.DEBUG)
            if not nextBoard:
                cls.moveDestination = MazePlanner.StepDestination(player, keys[0])
                nextBoard = cls.Step(player, keys[0])
        finally:
            cls.moveDestination = False
        return nextBoard

    # A move onto the goal can enter it on its own: the keys that dismiss what looks like an event press option 1 too.
    # The fight that starts then is the floor's boss, and it gets the boss route like a goal entered on purpose.
    @classmethod
    def EnteredGoalOnTheWay(cls):
        if (not cls.maze) or (cls.maze is Maze.REST_AREA) or (not cls.moveDestination):
            return False
        return (cls.moveDestination[0] == cls.maze.goalRow) and (cls.moveDestination[1] == cls.maze.goalCol)

    # The current maze was left through its goal. The boss route is only set for a fight that is still to come.
    @classmethod
    def LeaveMaze(cls, fightAhead):
        if cls.maze is not Maze.REST_AREA:
            cls.floorsCleared += 1
            if fightAhead:
                MazeCombat.route = MazeCombat.BOSS_ROUTES.get(cls.floorsCleared, False)
        cls.restAreaLeft = cls.maze is Maze.REST_AREA
        cls.maze = False

    # Rewards count as collected once the player stood on them.
    @classmethod
    def MarkVisited(cls, player):
        index = MazePlanner.CellIndex(player[0], player[1], cls.maze.colCount)
        cls.visitedTiles[index] = True
        if (cls.maze.pattern[index - 1] == MazeTile.REWARD) and (index not in cls.collected):
            cls.collected[index] = True
            cls.rewardsTaken += 1
            Logger.Log(f"Reward collected at [{player[0] - 1},{player[1] - 1}] ({cls.rewardsTaken} this run)", LogLevel.DEBUG)

    # The closest reward still to collect, or the goal once there are none left.
    @classmethod
    def NextTarget(cls, grid, player):
        best = False
        bestLength = 0
        for reward in cls.maze.rewards:
            if MazePlanner.CellIndex(reward[0], reward[1], cls.maze.colCount) in cls.collected:
                continue
            keys = MazePlanner.PlanKeys(grid, player, reward[0], reward[1], cls.maze)
            if not keys:
                Logger.Log(f"No path to the reward at [{reward[0] - 1},{reward[1] - 1}], skipping it.", LogLevel.WARN)
                cls.collected[MazePlanner.CellIndex(reward[0], reward[1], cls.maze.colCount)] = True
                continue
            if (not best) or (len(keys) < bestLength):
                best = reward
                bestLength = len(keys)
        return best if best else [cls.maze.goalRow, cls.maze.goalCol]

    # Presses the move key and waits for the player to leave the tile, through any fight or event on the way.
    # When the board is back with the player still on the same tile the move did not go through: an event
    # that popped up as the key was pressed ate it, or something on the board asks first (a closed gate
    # offers to open as option 1). So option 1 is pressed and the move sent again.
    # Returns the next board, or False when the player does not move at all.
    @classmethod
    def Step(cls, player, key):
        Logger.Log(f"Step: pressing {key} from [{player[0] - 1},{player[1] - 1}]", LogLevel.DEBUG)
        SendKey(key)
        retries = 0
        start = TickCount()
        while (TickCount() - start) < cls.MOVE_TIMEOUT:
            nextBoard = cls.WaitForBoard(player, cls.STEP_TIMEOUT)
            if nextBoard:
                return nextBoard
            if not cls.IsStillOn(player):
                Logger.Log("Step: the board is busy, still waiting", LogLevel.VERBOSE)
                continue
            if retries >= cls.STEP_RETRIES:
                Logger.Log(f"Step: still on [{player[0] - 1},{player[1] - 1}] after {retries} retries", LogLevel.DEBUG)
                return False
            retries += 1
            if MazeEvents.IsStorePrompt():
                Logger.Log(f"Step: the Enter Store prompt is up, pressing {key} without option {MazeEvents.OPTION_KEY} ({retries}/{cls.STEP_RETRIES})", LogLevel.DEBUG)
                SendKey(key)
                continue
            Logger.Log(f"Step: did not move, pressing {MazeEvents.OPTION_KEY} then {key} ({retries}/{cls.STEP_RETRIES})", LogLevel.DEBUG)
            SendKey(MazeEvents.OPTION_KEY)
            Sleep(cls.OPTION_PRESS_MS)
            SendKey(key)
        Logger.Log(f"Step: no board after {cls.MOVE_TIMEOUT} ms", LogLevel.DEBUG)
        return False

    # The goal offers its way out as option 1 (the Gatekeeper fight, the rest area's exit), pressed until the
    # player is no longer on it. The rest area exit goes straight to the next floor's board without hiding
    # the board, so waiting for the board to go away is not enough.
    @classmethod
    def EnterGoal(cls):
        goal = [cls.maze.goalRow, cls.maze.goalCol]
        start = TickCount()
        while (TickCount() - start) < cls.GOAL_TIMEOUT:
            if not cls.IsGameActive():
                Sleep(cls.POLL_MS)
                continue
            Logger.Log("Goal: pressing " + MazeEvents.OPTION_KEY, LogLevel.DEBUG)
            SendKey(MazeEvents.OPTION_KEY)
            pressed = TickCount()
            while (TickCount() - pressed) < cls.GOAL_PRESS_MS:
                Sleep(cls.POLL_MS)
                if not cls.IsStillOn(goal):
                    Logger.Log("Goal: the player left the goal", LogLevel.DEBUG)
                    return True
                if cls.IsOtherMazeShown():
                    Logger.Log("Goal: another maze is on screen", LogLevel.DEBUG)
                    return True
        Logger.Log("The goal option did not take.", LogLevel.ERROR)
        return False

    @classmethod
    def IsStillOn(cls, player):
        grid = cls.ReadCurrentBoard()
        if not grid:
            return False
        current = MazeBoard.FindPlayer(grid)
        return (current[0] == player[0]) and (current[1] == player[1])

    # A registered 5x5 maze on screen that is not the current one. The rest area reader alone is not enough
    # to tell, bright tile pictures of a 5x5 board can land on its player dot spots.
    @classmethod
    def IsOtherMazeShown(cls):
        grid = MazeBoard.ReadBoard()
        if not grid:
            return False
        shown = MazeIdentifier.Identify(MazeBoard.GridToString(grid), False)
        return bool(shown) and (shown is not cls.maze)

    # Polls until the board is readable, identical on two reads in a row (the camera is still moving
    # otherwise) and, when `from_` is given, the player left that tile. While the board is hidden, fights
    # and events are handled. Returns the grid, or False after `timeout` ms (MOVE_TIMEOUT when 0).
    @classmethod
    def WaitForBoard(cls, from_=False, timeout=0):
        limit = timeout if timeout else cls.MOVE_TIMEOUT
        start = TickCount()
        previous = ""
        screen = ""
        stillSince = 0
        while (TickCount() - start) < limit:
            if not cls.IsGameActive():
                screen = cls.LogScreen(screen, "the game is not the active window")
                previous = ""
                stillSince = 0
                Sleep(cls.POLL_MS)
                continue

            grid, screen, from_, fought = cls.ClassifyScreen(screen, from_)
            if fought:
                start = TickCount()

            current = MazeBoard.GridToString(grid) if grid else ""
            moved = True
            if grid:
                player = MazeBoard.FindPlayer(grid)
                moved = (not from_) or (player[0] != from_[0]) or (player[1] != from_[1])
                if (current == previous) and moved:
                    Logger.Log(f"Board read: {current}, player at [{player[0] - 1},{player[1] - 1}]", LogLevel.DEBUG)
                    return grid
            if grid and (not moved):
                stillSince = stillSince if stillSince else TickCount()
                if (TickCount() - stillSince) >= cls.STILL_MS:
                    Logger.Log(f"Board is up and the player is still on [{from_[0] - 1},{from_[1] - 1}]", LogLevel.DEBUG)
                    return False
            else:
                stillSince = 0
            previous = current
            if grid:
                Sleep(cls.CONFIRM_MS)
            else:
                Sleep(cls.EVENT_POLL_MS if (screen == "event") else cls.POLL_MS)
        Logger.Log(f"No board after {limit} ms (last screen: {screen})", LogLevel.DEBUG)
        return False

    # Tells what is on screen and acts on it: reads the board, fights, turns the playback speed down or
    # dismisses an event. Returns (grid, screen, from_, fought): the grid when a board is shown, False otherwise;
    # `from_` is cleared when the board turns out to be another maze, `fought` says a fight ran so the caller
    # restarts its timeout. AHK passed screen, from and fought ByRef.
    @classmethod
    def ClassifyScreen(cls, screen, from_):
        fought = False
        grid = False
        # Before the board: the agent portrait overlaps the >>| icon area, and light hair passes for the icon
        if LibBattle.IsInBattle(25):
            screen = cls.LogScreen(screen, "battlefield")
            cls.Fight()
            fought = True
        elif MazeBoard.SKIP_ICON.Wait(25, MazeBoard.ICON_VARIATION, False):
            MazeCombat.lastFightEnd = 0
            grid = cls.ReadCurrentBoard()
            nextMaze = cls.ReadNextMaze(grid)
            if nextMaze:
                grid = nextMaze
                from_ = False
            # The reward screen keeps the >>| icon and its bright pictures pass for LEDs and a player dot
            pattern = MazeBoard.GridToString(grid) if grid else ""
            if grid and (not MazeIdentifier.Resolve(cls.maze, pattern, False)) and (not MazeNearMatch.Settled(cls.maze, pattern)):
                screen = cls.LogScreen(screen, "unrecognised board, treated as an event. Pattern: " + pattern)
                grid = False
                MazeEvents.Dismiss()
            else:
                screen = cls.LogScreen(screen, "board" if grid else "board without a player dot")
        elif MazePlayback.DisableAcceleration():
            screen = cls.LogScreen(screen, "accelerated playback")
        elif MazeDotReader.IsDotVisible():
            screen = cls.LogScreen(screen, "battlefield, HUD not shown yet")
            cls.Fight()
            fought = True
        else:
            screen = cls.LogScreen(screen, "event")
            MazeEvents.Dismiss()
        return grid, screen, from_, fought

    # A fight that does not end in time fails the run, otherwise the board wait would start another one.
    @classmethod
    def Fight(cls):
        if cls.EnteredGoalOnTheWay():
            Logger.Log(f"Fight on the way into the goal of '{cls.maze.name}': the floor's boss", LogLevel.DEBUG)
            cls.LeaveMaze(True)
        StatusOverlay.Step(cls.stepPrefix + Locale.Get("step.in_combat"))
        if not MazeCombat.Run():
            raise RuntimeError(f"The fight did not end in {MazeFight.FIGHT_TIMEOUT} ms")

    # Logs what is on screen when it changes, not on every poll.
    @staticmethod
    def LogScreen(last, now):
        if now != last:
            Logger.Log("Screen: " + now, LogLevel.DEBUG)
        return now

    # Keys and clicks must never go to another window.
    @staticmethod
    def IsGameActive():
        title = _GameWinTitle()
        return (title != "") and bool(WinActive(title))

    # Reads the board of the current maze. With no maze yet (start, or a new floor after a goal) a 5x5 read
    # only counts when it is a registered maze, otherwise the rest area is tried. The other way around fails:
    # bright tile pictures of a 5x5 board land on the rest area's player dot spots.
    @classmethod
    def ReadCurrentBoard(cls):
        if cls.maze is Maze.REST_AREA:
            return MazeBoard.ReadRestAreaBoard(cls.maze)
        if cls.maze:
            return MazeBoard.ReadBoard()
        grid = MazeBoard.ReadBoard()
        if grid and MazeIdentifier.Identify(MazeBoard.GridToString(grid), False):
            return grid
        rest = MazeBoard.ReadRestAreaBoard(Maze.REST_AREA)
        return rest if rest else grid

    # The goal can be taken while waiting for the board: the keys that dismiss an event press its option 1 too.
    # The board that comes back is then the next maze, which the current maze's reader never reads. Returns
    # that board once two reads agree, with the current maze left, or False.
    @classmethod
    def ReadNextMaze(cls, grid):
        if (not cls.maze) or (grid and MazeIdentifier.Resolve(cls.maze, MazeBoard.GridToString(grid), False)):
            return False
        first = cls.ReadOtherBoard()
        if not first:
            return False
        Sleep(cls.CONFIRM_MS)
        second = cls.ReadOtherBoard()
        if (not second) or (MazeBoard.GridToString(second) != MazeBoard.GridToString(first)):
            return False
        Logger.Log(f"Another maze is on screen, '{cls.maze.name}' was left while waiting.", LogLevel.DEBUG)
        cls.LeaveMaze(False)
        return second

    # The rest area from a 5x5 maze, a registered 5x5 maze from the rest area.
    @classmethod
    def ReadOtherBoard(cls):
        if cls.maze is not Maze.REST_AREA:
            return MazeBoard.ReadRestAreaBoard(Maze.REST_AREA)
        grid = MazeBoard.ReadBoard()
        return grid if (grid and MazeIdentifier.Identify(MazeBoard.GridToString(grid), False)) else False
