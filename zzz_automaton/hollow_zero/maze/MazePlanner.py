from zzz_automaton.Constants import MazeTile

# =====================================================
# Plans the keys from the player tile to the goal. Enemies and blocks cost a lot but are used
# when there is no better path.
# =====================================================

class MazePlanner:
    COST_NORMAL = 1
    COST_EVENT = 2

    # Tiles that open a screen on entering, only worth crossing when it saves steps
    SCREEN_TILES = [MazeTile.EVENT, MazeTile.NPC, MazeTile.HEALTH]
    # Tiles the player runs across without stopping
    QUICK_TILES = [MazeTile.OPEN, MazeTile.SHOP, MazeTile.PLAYER]
    COST_AVOID = 100

    # Moves, [row delta, col delta, key]
    MOVES = [
        [-1,  0, "w"],
        [ 0, -1, "a"],
        [ 1,  0, "s"],
        [ 0,  1, "d"]
    ]

    # The tile one key press moves the player to.
    @classmethod
    def StepDestination(cls, player, key):
        for move in cls.MOVES:
            if move[2] == key:
                return [player[0] + move[0], player[1] + move[1]]
        return player

    # Dijkstra algo https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm
    # Rows, columns and cell indices are 1-based like the AHK; the per-cell lists keep an unused slot 0.
    @classmethod
    def PlanKeys(cls, grid, player, goalRow, goalCol, maze=None):
        rows = len(grid)
        cols = len(grid[0])
        total = rows * cols
        unreach = 1000000000
        dist = [unreach] * (total + 1)
        visited = [False] * (total + 1)
        prev = [0] * (total + 1)
        prevKey = [""] * (total + 1)

        startIndex = cls.CellIndex(player[0], player[1], cols)
        goalIndex = cls.CellIndex(goalRow, goalCol, cols)
        dist[startIndex] = 0

        for _ in range(total):
            current = 0
            for index in range(1, total + 1):
                distance = dist[index]
                if (not visited[index]) and (distance < unreach) and ((not current) or (distance < dist[current])):
                    current = index
            if (not current) or (current == goalIndex):
                break
            visited[current] = True

            row = ((current - 1) // cols) + 1
            col = ((current - 1) % cols) + 1
            for move in cls.MOVES:
                nextRow = row + move[0]
                nextCol = col + move[1]
                if (nextRow < 1) or (nextRow > rows) or (nextCol < 1) or (nextCol > cols):
                    continue
                cell = grid[nextRow - 1][nextCol - 1]
                if (cell == MazeTile.EMPTY) or (cell == MazeTile.WALL):
                    continue
                nextIndex = cls.CellIndex(nextRow, nextCol, cols)
                cost = dist[current] + cls.CellCost(cell, maze.pattern[nextIndex - 1] if maze else "")
                if (not visited[nextIndex]) and (cost < dist[nextIndex]):
                    dist[nextIndex] = cost
                    prev[nextIndex] = current
                    prevKey[nextIndex] = move[2]

        if dist[goalIndex] == unreach:
            return False

        keys = []
        index = goalIndex
        while index != startIndex:
            keys.insert(0, prevKey[index])
            index = prev[index]
        return keys

    @classmethod
    def CellCost(cls, cell, registered=""):
        if (cell == MazeTile.ENEMY) or (cell == MazeTile.BLOCK) or (registered == MazeTile.ENEMY):
            return cls.COST_AVOID
        if (cell == MazeTile.FINISH) or (registered == MazeTile.FINISH):
            return cls.COST_AVOID
        if registered == MazeTile.BLOCK:
            return cls.COST_EVENT
        for tile in cls.SCREEN_TILES:
            if (cell == tile) or (registered == tile):
                return cls.COST_EVENT
        return cls.COST_NORMAL

    @staticmethod
    def CellIndex(row, col, cols):
        return ((row - 1) * cols) + col

    @staticmethod
    def JoinKeys(keys):
        joined = ""
        for key in keys:
            joined += key
        return joined
