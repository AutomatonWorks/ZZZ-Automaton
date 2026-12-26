from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import TickCount
from zzz_automaton.Constants import MazeTile
from zzz_automaton.hollow_zero.maze.MazeIdentifier import MazeIdentifier


class MazeNearMatch:
    """Accepts a board with one misread tile, once it held still long enough not to be an event or an animation."""

    SETTLE_MS = 2500
    # A longer time without seeing the board starts the wait over
    MAX_GAP_MS = 2000

    seen = False
    since = 0
    lastSeen = 0
    logged = False

    @classmethod
    def Reset(cls):
        cls.seen = False
        cls.logged = False

    # The maze to go on with, or False while the board still has to be treated as an event.
    @classmethod
    def Settled(cls, cached, pattern):
        maze = MazeIdentifier.ResolveNear(cached, pattern)
        if not maze:
            cls.Reset()
            return False
        now = TickCount()
        current = (maze, pattern.find(MazeTile.PLAYER))
        if (current != cls.seen) or ((now - cls.lastSeen) > cls.MAX_GAP_MS):
            cls.Reset()
            cls.seen = current
            cls.since = now
        cls.lastSeen = now
        # With several player dots there is no telling which one is real
        if ((now - cls.since) < cls.SETTLE_MS) or (pattern.count(MazeTile.PLAYER) != 1):
            return False
        if not cls.logged:
            cls.logged = True
            Logger.Log(f"Board accepted as '{maze.name}' with a misread tile. Pattern: {pattern}", LogLevel.DEBUG)
        return maze
