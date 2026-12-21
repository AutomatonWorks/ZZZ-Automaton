from automaton_commons.LibCommon import Click, SendKey
from automaton_commons.screen.capture.ScreenSnapshot import ScreenSnapshot
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Checkpoint, Sleep, TickCount
from zzz_automaton.Constants import MazeTile
from zzz_automaton.hollow_zero.maze.MazeBoard import MazeBoard
from zzz_automaton.hollow_zero.maze.MazePlanner import MazePlanner
from zzz_automaton.hollow_zero.maze.Mazes import Maze
from zzz_automaton.hollow_zero.MazeEvents import MazeEvents

# =======================================================================================
# Click travel: one click on a far tile replaces several key steps, plus the gates on the way
# MazeNavigation is imported inside the methods: maze_navigation.py imports this module (AHK #Include cycle).
# =======================================================================================

class MazeTravel:
    TRAVEL_FAILURE_LIMIT = 2
    TRAVEL_CLICKS = 2
    GATE_OPEN_MS = 3000
    GATE_IDLE_MS = 1200
    GATE_STILL_MS = 400
    GATE_COLOR_DELTA = 24

    travelFailures = 0

    # One click can replace several steps: the player runs across tiles that do not stop it and stops at the first one that
    # does, a fight or event it collides with. Tiles that do not stop: open ones and shops, and anything the player already
    # passed, a gate once opened, a collected reward. The game picks one of the shortest routes to the clicked tile, so the
    # farthest tile on the plan whose every shortest route is clear is clicked. A block wants its key steps, a closed gate
    # stops the player on the tile before it and the key step then opens it. Returns [row, col] to click, or False.
    @classmethod
    def TravelTarget(cls, player, keys):
        path = []
        row = player[0]
        col = player[1]
        for key in keys:
            for move in MazePlanner.MOVES:
                if move[2] == key:
                    row += move[0]
                    col += move[1]
            path.append([row, col])
        index = len(path)
        while index >= 2:
            if cls.IsClearRun(player, path[index - 1]):
                return path[index - 1]
            index -= 1
        return False

    # The game takes a shortest route to the clicked tile, and goes around what would stop it when it can. So a run is clear
    # when some shortest route has nothing but quick tiles before the target. If the game picks another one, the board is read
    # again wherever the player stops and the plan starts over.
    @classmethod
    def IsClearRun(cls, from_, to):
        from zzz_automaton.hollow_zero.maze.MazeNavigation import MazeNavigation
        toIndex = MazePlanner.CellIndex(to[0], to[1], MazeNavigation.maze.colCount)
        if MazeNavigation.maze.pattern[toIndex - 1] == MazeTile.BLOCK:
            return False
        total = cls.Distances(from_)[toIndex]
        return (total >= 2) and (cls.Distances(from_, to)[toIndex] == total)

    # Steps from a tile to every tile of the maze, -1 where there is no way. With a target, only quick tiles are walked
    # through, the target itself excepted. Indexed by 1-based cell index, slot 0 unused.
    @classmethod
    def Distances(cls, start, target=None):
        from zzz_automaton.hollow_zero.maze.MazeNavigation import MazeNavigation
        cols = MazeNavigation.maze.colCount
        distances = [-1] * (len(MazeNavigation.maze.pattern) + 1)
        distances[MazePlanner.CellIndex(start[0], start[1], cols)] = 0
        queue = [start]
        head = 0
        while head < len(queue):
            current = queue[head]
            head += 1
            for move in MazePlanner.MOVES:
                row = current[0] + move[0]
                col = current[1] + move[1]
                if (row < 1) or (row > MazeNavigation.maze.rowCount) or (col < 1) or (col > cols):
                    continue
                index = MazePlanner.CellIndex(row, col, cols)
                tile = MazeNavigation.maze.pattern[index - 1]
                if (distances[index] >= 0) or (tile == MazeTile.EMPTY) or (tile == MazeTile.WALL):
                    continue
                if target and (not ((row == target[0]) and (col == target[1]))) and (not cls.IsQuickNow(index)):
                    continue
                distances[index] = distances[MazePlanner.CellIndex(current[0], current[1], cols)] + 1
                queue.append([row, col])
        return distances

    @classmethod
    def IsQuickNow(cls, index):
        from zzz_automaton.hollow_zero.maze.MazeNavigation import MazeNavigation
        if (index in MazeNavigation.visitedTiles) or (index in MazeNavigation.openedGates) or (index in MazeNavigation.collected):
            return True
        tile = MazeNavigation.maze.pattern[index - 1]
        for quick in MazePlanner.QUICK_TILES:
            if tile == quick:
                return True
        return False

    # Clicks the tile instead of pressing keys. The board is read again until it settles, wherever the player ended up,
    # through any fight or event on the way. An event popping up as the click lands eats it, so a click that left the
    # player where he was is sent once more. Returns the next board, or False when the player did not move at all.
    @classmethod
    def Travel(cls, player, target):
        from zzz_automaton.hollow_zero.maze.MazeNavigation import MazeNavigation
        rest = MazeNavigation.maze is Maze.REST_AREA
        geometry = MazeBoard.Resolve(MazeBoard.REST if rest else MazeBoard.BOARD)
        offset = (MazeBoard.REST_CLICK if rest else MazeBoard.BOARD_CLICK).Get()
        point = MazeBoard.Point(geometry, target[0], target[1])
        for attempt in range(1, cls.TRAVEL_CLICKS + 1):
            Logger.Log(f"Travel: clicking [{target[0] - 1},{target[1] - 1}] from [{player[0] - 1},{player[1] - 1}] ({attempt}/{cls.TRAVEL_CLICKS})", LogLevel.DEBUG)
            Click([point[0] + offset[0], point[1] + offset[1]])
            start = TickCount()
            while (TickCount() - start) < MazeNavigation.MOVE_TIMEOUT:
                Checkpoint()
                nextBoard = MazeNavigation.WaitForBoard(player, MazeNavigation.STEP_TIMEOUT)
                if nextBoard:
                    return nextBoard
                if MazeNavigation.IsStillOn(player):
                    break
            if not MazeNavigation.IsStillOn(player):
                return False
        return False

    # A gate offers option 1 to the player on the tile next to it and stays open once opened, so it is pressed once per
    # board, before the first step towards the gate and before any click that runs through it.
    @classmethod
    def OpenGateBefore(cls, player, key):
        from zzz_automaton.hollow_zero.maze.MazeNavigation import MazeNavigation
        for move in MazePlanner.MOVES:
            if move[2] != key:
                continue
            row = player[0] + move[0]
            col = player[1] + move[1]
            index = MazePlanner.CellIndex(row, col, MazeNavigation.maze.colCount)
            if (MazeNavigation.maze.pattern[index - 1] != MazeTile.GATE) or (index in MazeNavigation.openedGates):
                return
            MazeNavigation.openedGates[index] = True
            Logger.Log(f"Gate at [{row - 1},{col - 1}]: pressing {MazeEvents.OPTION_KEY} before stepping in", LogLevel.DEBUG)
            before = cls.TileColors(row, col)
            SendKey(MazeEvents.OPTION_KEY)
            cls.WaitForGate(row, col, before)
            return

    # The gate plays an opening animation. Its tile picture changes while it plays and stops changing once it is open, so
    # the wait ends when it has changed and then held still. A picture that never changes ends the wait after GATE_IDLE_MS.
    @classmethod
    def WaitForGate(cls, row, col, before):
        from zzz_automaton.hollow_zero.maze.MazeNavigation import MazeNavigation
        start = TickCount()
        last = before
        changed = False
        stillSince = TickCount()
        while (TickCount() - start) < cls.GATE_OPEN_MS:
            Sleep(MazeNavigation.POLL_MS)
            colors = cls.TileColors(row, col)
            if cls.ColorsDiffer(colors, last):
                stillSince = TickCount()
                changed = changed or cls.ColorsDiffer(colors, before)
            last = colors
            if changed and ((TickCount() - stillSince) >= cls.GATE_STILL_MS):
                Logger.Log(f"Gate: open after {TickCount() - start} ms", LogLevel.DEBUG)
                return
            if (not changed) and ((TickCount() - start) >= cls.GATE_IDLE_MS):
                Logger.Log(f"Gate: its picture did not change, going on after {TickCount() - start} ms", LogLevel.DEBUG)
                return
        Logger.Log(f"Gate: still changing after {cls.GATE_OPEN_MS} ms, going on", LogLevel.DEBUG)

    # Colors of a few pixels over the middle of the tile picture.
    @classmethod
    def TileColors(cls, row, col):
        from zzz_automaton.hollow_zero.maze.MazeNavigation import MazeNavigation
        rest = MazeNavigation.maze is Maze.REST_AREA
        geometry = MazeBoard.Resolve(MazeBoard.REST if rest else MazeBoard.BOARD)
        offset = (MazeBoard.REST_CLICK if rest else MazeBoard.BOARD_CLICK).Get()
        point = MazeBoard.Point(geometry, row, col)
        spread = abs(offset[1]) // 3
        colors = []
        for dx in [-spread, 0, spread]:
            for dy in [-spread, 0, spread]:
                try:
                    colors.append(ScreenSnapshot.PixelGetColor(_Round(point[0] + offset[0] + dx), _Round(point[1] + offset[1] + dy)))
                except OSError:
                    colors.append(0)
        return colors

    @classmethod
    def ColorsDiffer(cls, left, right):
        for index, color in enumerate(left):
            for shift in [0, 8, 16]:
                if abs(((color >> shift) & 0xFF) - ((right[index] >> shift) & 0xFF)) > cls.GATE_COLOR_DELTA:
                    return True
        return False


def _Round(value: float) -> int:
    """AHK Round: halves go away from zero."""
    return int(value + 0.5) if (value >= 0) else -int(-value + 0.5)
