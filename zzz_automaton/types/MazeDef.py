import re

from zzz_automaton.Constants import MazeTile


class MazeDef:
    def __init__(self, name, pattern):
        colCount = len(pattern[0])
        flat = ""
        for row in pattern:
            if len(row) != colCount:
                raise RuntimeError(f"MazeDef '{name}': row '{row}' needs {colCount} chars.")
            flat += row
        if len(re.sub("[^" + MazeTile.FINISH + "]", "", flat)) != 1:
            raise RuntimeError(f"MazeDef '{name}': pattern needs exactly one {MazeTile.FINISH}.")

        finish = flat.index(MazeTile.FINISH) + 1
        self.name = name
        self.pattern = flat
        self.rowCount = len(pattern)
        self.colCount = colCount
        self.goalRow = ((finish - 1) // colCount) + 1
        self.goalCol = ((finish - 1) % colCount) + 1

        # Get reward tiles before goal tiles
        self.rewards = []
        for index in range(1, len(flat) + 1):
            if flat[index - 1] == MazeTile.REWARD:
                self.rewards.append([((index - 1) // colCount) + 1, ((index - 1) % colCount) + 1])
