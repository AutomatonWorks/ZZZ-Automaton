from yorha import Sleep, TickCount
from zzz_automaton.hollow_zero.maze.MazeBoard import MazeBoard
from zzz_automaton.hollow_zero.maze.MazeIdentifier import MazeIdentifier


# A registered 5x5 board, waited on like a pixel. The >>| icon alone also matches during loads and animations.
class MazeBoardMarker:
    name = "MazeBoardMarker"
    POLL_MS = 50

    @classmethod
    def Wait(cls, timeout=50, variation=0, log=True):
        start = TickCount()
        while True:
            grid = MazeBoard.ReadBoard()
            if grid and MazeIdentifier.Identify(MazeBoard.GridToString(grid), False):
                return True
            if (TickCount() - start) >= timeout:
                return False
            Sleep(cls.POLL_MS)
