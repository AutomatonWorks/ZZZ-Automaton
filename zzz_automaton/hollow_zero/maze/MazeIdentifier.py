from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from zzz_automaton.Constants import MazeTile
from zzz_automaton.hollow_zero.maze.Mazes import Maze

# =======================================================================================
# Finds out which registered maze a board pattern belongs to.
# =======================================================================================

class MazeIdentifier:
    MAX_MISMATCHES = 0
    # Something drawn over the board can hide or fake one LED
    NEAR_MISMATCHES = 1

    # Keeps the cached maze while it still matches, otherwise identifies again.
    # Returns False if unknown.
    @classmethod
    def Resolve(cls, cached, pattern, log=True):
        if cached and (cls.Mismatches(cached.pattern, pattern) <= cls.MAX_MISMATCHES):
            return cached
        return cls.Identify(pattern, log)

    # The same with one misread tile allowed, an exact match goes first.
    @classmethod
    def ResolveNear(cls, cached, pattern):
        exact = cls.Resolve(cached, pattern, False)
        if exact:
            return exact
        if cached and (cls.Mismatches(cached.pattern, pattern) <= cls.NEAR_MISMATCHES):
            return cached
        return cls.Identify(pattern, False, cls.NEAR_MISMATCHES)

    @classmethod
    def Identify(cls, pattern, log=True, maxMismatches=MAX_MISMATCHES):
        best = False
        bestScore = maxMismatches + 1
        tied = False
        for candidate in Maze.All():
            if len(candidate.pattern) != len(pattern):
                continue
            score = cls.Mismatches(candidate.pattern, pattern)
            if score < bestScore:
                best = candidate
                bestScore = score
                tied = False
            elif (score == bestScore) and best:
                tied = True

        if not best:
            if log:
                Logger.Log("Unknown maze. Pattern: " + pattern, LogLevel.WARN)
            return False
        if tied:
            if log:
                Logger.Log("Ambiguous maze, several match equally. Pattern: " + pattern, LogLevel.WARN)
            return False
        if log:
            Logger.Log(f"Maze identified: {best.name} ({bestScore} mismatches)", LogLevel.DEBUG)
        return best

    # Tile types are not on the screen, only no tile, a lit tile, the player or a block are.
    @staticmethod
    def Observable(tile):
        if (tile == MazeTile.EMPTY) or (tile == MazeTile.WALL):
            return MazeTile.EMPTY
        if (tile == MazeTile.PLAYER) or (tile == MazeTile.BLOCK):
            return tile
        return MazeTile.OPEN

    @classmethod
    def Mismatches(cls, registered, observed):
        count = 0
        for index in range(len(registered)):
            expected = cls.Observable(registered[index])
            actual = cls.Observable(observed[index] if (index < len(observed)) else "")
            if (expected == MazeTile.PLAYER) or (actual == MazeTile.PLAYER):
                continue
            if (expected == MazeTile.BLOCK) and (actual != MazeTile.EMPTY):
                continue
            if expected != actual:
                count += 1
        return count
