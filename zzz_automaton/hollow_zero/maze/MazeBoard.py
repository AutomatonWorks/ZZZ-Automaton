from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.capture.ScreenSnapshot import ScreenSnapshot
from automaton_commons.screen.resolution.OffsetDef import OffsetDef
from automaton_commons.types.PixelDef import PixelDef
from zzz_automaton.Constants import MazeTile
from zzz_automaton.hollow_zero.maze.MazePlanner import MazePlanner
from zzz_automaton.screen.Offset import Offset

# =======================================================================================
# Reads the TV boards (5x5 mazes and the 9x7 rest area) from the screen pixels
# Rows and columns are 1-based like the AHK; grid[row - 1][col - 1] holds tile [row, col].
# =======================================================================================

class MazeBoard:
    # Board detection, >>| icon, grey while playback is normal
    SKIP_ICON = PixelDef("0xCACACA", Position.L, AspectRatio.U, "MazeBoard.SKIP_ICON", {
        Resolution.FHD: [194, 44, 224, 60, Offset.NONE], Resolution.WUXGA: [194, 104, 224, 120, Offset.NONE],
        Resolution.QHD: [258, 58, 299, 80, Offset.NONE], Resolution.WQXGA: [258, 138, 299, 160, Offset.NONE]
    })

    # Board geometry, fitted offline on docs/*.png (.tools/hz_geometry). A tile is placed from the CENTER tile of its board,
    # never from a corner. With dc = column - center column and dr = row - center row (zero-based), the main LED of a tile sits at
    #   anchor + sum of coef * dc ^ a * dr ^ b      for every [a, b] of terms and its coef, once per axis.
    # The player dot is a fixed offset from the main LED, so is the single LED of a 2x2 block (under the block's bottom-right
    # cell). Half sizes make the search areas, offsets are [x, y]. Only valid once the camera has settled.
    BOARD = {
        "centerCol": 2, "centerRow": 2,
        "anchor": PixelDef("", Position.C, AspectRatio.U, "MazeBoard.BOARD.anchor", {
            Resolution.FHD: [1266.55, 562.82, Offset.NONE],
            Resolution.QHD: [1702.07, 750.42, Offset.NONE]
        }),
        "termsX": [[1, 0]],
        "termsY": [[0, 1]],
        "coefX": OffsetDef({Resolution.FHD: [196.666], Resolution.QHD: [262.2213]}),
        "coefY": OffsetDef({Resolution.FHD: [173.8175], Resolution.QHD: [231.7566]}),
        "ledHalf": OffsetDef({Resolution.FHD: [3.75, 3.75], Resolution.QHD: [5, 5]}),
        "dotOffset": OffsetDef({Resolution.FHD: [82.34, -0.08], Resolution.QHD: [109.78, -0.11]}),
        "dotHalf": OffsetDef({Resolution.FHD: [5.25, 2.25], Resolution.QHD: [7, 3]}),
        "blockOffset": OffsetDef({Resolution.FHD: [84.64, -6.71], Resolution.QHD: [112.85, -8.95]}),
        "blockHalf": OffsetDef({Resolution.FHD: [3, 3.75], Resolution.QHD: [4, 5]})
    }
    REST = {
        "centerCol": 4, "centerRow": 3,
        "anchor": PixelDef("", Position.C, AspectRatio.U, "MazeBoard.REST.anchor", {
            Resolution.FHD: [1270.29, 543.62, Offset.NONE],
            Resolution.QHD: [1707.06, 724.82, Offset.NONE]
        }),
        "termsX": [[1, 0]],
        "termsY": [[0, 1]],
        "coefX": OffsetDef({Resolution.FHD: [140.2167], Resolution.QHD: [186.9556]}),
        "coefY": OffsetDef({Resolution.FHD: [123.8345], Resolution.QHD: [165.1127]}),
        "ledHalf": OffsetDef({Resolution.FHD: [3.75, 3.75], Resolution.QHD: [5, 5]}),
        "dotOffset": OffsetDef({Resolution.FHD: [58.54, 0.32], Resolution.QHD: [78.05, 0.42]}),
        "dotHalf": OffsetDef({Resolution.FHD: [2.25, 3.75], Resolution.QHD: [3, 5]})
    }
    # Where a tile is clicked, from its main LED to the middle of its picture, measured on docs/*.png, good to about 5 px
    BOARD_CLICK = OffsetDef({Resolution.FHD: [13.5, -83.5], Resolution.QHD: [18, -111]})
    REST_CLICK = OffsetDef({Resolution.FHD: [10.5, -60], Resolution.QHD: [14, -80]})

    # Rest area tiles [row, col] out of reach of a 5x5 board, both lit only on the rest area
    REST_EDGE_TILES = [[4, 1], [4, 9]]
    # On 16:9 and 16:10 the white key of the option 1 prompt (a closed gate's Open) covers the dot spot of this tile
    REST_PROMPT_KEY_TILE = [6, 7]

    # LED colors
    GREEN_LED = "0x2BF53F"
    RED_LED = "0xF02A30"
    WHITE_LED = "0xE0E0E0"
    LED_VARIATION = 40
    WHITE_VARIATION = 32
    ICON_VARIATION = 20
    SIZE = 5

    # Returns 5 rows of 5 MazeTile chars, or False when the board is hidden or no player dot is found.
    # The geometry is resolved once per read, not once per tile.
    @classmethod
    def ReadBoard(cls):
        if not cls.SKIP_ICON.Wait(25, cls.ICON_VARIATION, False):
            return False

        return cls.ReadFromOneCapture(cls.ReadBoardTiles)

    # A capture waits for the display's next frame whatever its size: at 60 Hz one per tile takes over half a second
    @staticmethod
    def ReadFromOneCapture(readTiles):
        ScreenSnapshot.Take()
        try:
            return readTiles()
        finally:
            ScreenSnapshot.Drop()

    @classmethod
    def ReadBoardTiles(cls):
        geometry = cls.Resolve(cls.BOARD)
        grid = []
        for row in cls.Range(cls.SIZE):
            cells = []
            for col in cls.Range(cls.SIZE):
                cells.append(cls.ReadCell(cls.DotRect(geometry, row, col), cls.LedRect(geometry, row, col)))
            grid.append(cells)

        if not cls.FindPlayer(grid):
            return False
        cls.MarkBlocks(grid, geometry)
        return grid

    @classmethod
    def ReadCell(cls, dot, led):
        if cls.RectHasColor(dot, cls.WHITE_LED, cls.WHITE_VARIATION):
            return MazeTile.PLAYER
        if cls.HasLed(led):
            return MazeTile.OPEN
        return MazeTile.EMPTY

    # A block shows no LED on its four cells, only one under its bottom-right cell.
    @classmethod
    def MarkBlocks(cls, grid, geometry):
        for row in cls.Range(cls.SIZE - 1):
            for col in cls.Range(cls.SIZE - 1):
                r, c = row - 1, col - 1
                if ((grid[r][c] != MazeTile.EMPTY) or (grid[r][c + 1] != MazeTile.EMPTY)
                        or (grid[r + 1][c] != MazeTile.EMPTY) or (grid[r + 1][c + 1] != MazeTile.EMPTY)):
                    continue
                if cls.HasLed(cls.BlockLedRect(geometry, row + 1, col + 1)):
                    grid[r][c] = MazeTile.BLOCK
                    grid[r][c + 1] = MazeTile.BLOCK
                    grid[r + 1][c] = MazeTile.BLOCK
                    grid[r + 1][c + 1] = MazeTile.BLOCK

    # The rest area layout is fixed, only the player dot is read, and exactly one has to show. Its outer
    # tiles must be lit too, a 5x5 board has nothing there, but its bright tile pictures can land on the
    # rest area's player dot spots. The registered start is a plain tile here.
    @classmethod
    def ReadRestAreaBoard(cls, maze):
        if not cls.SKIP_ICON.Wait(25, cls.ICON_VARIATION, False):
            return False

        return cls.ReadFromOneCapture(lambda: cls.ReadRestAreaTiles(maze))

    @classmethod
    def ReadRestAreaTiles(cls, maze):
        geometry = cls.Resolve(cls.REST)
        for tile in cls.REST_EDGE_TILES:
            if not cls.HasLed(cls.LedRect(geometry, tile[0], tile[1])):
                return False

        grid = []
        dots = []
        for row in cls.Range(maze.rowCount):
            cells = []
            for col in cls.Range(maze.colCount):
                tile = maze.pattern[MazePlanner.CellIndex(row, col, maze.colCount) - 1]
                if tile == MazeTile.PLAYER:
                    tile = MazeTile.OPEN
                if ((tile != MazeTile.EMPTY) and (tile != MazeTile.WALL)
                        and cls.RectHasColor(cls.DotRect(geometry, row, col), cls.WHITE_LED, cls.WHITE_VARIATION)):
                    dots.append([row, col])
                cells.append(tile)
            grid.append(cells)
        if (len(dots) == 2) and (cls.REST_PROMPT_KEY_TILE in dots):
            dots.remove(cls.REST_PROMPT_KEY_TILE)
        if len(dots) != 1:
            return False
        row, col = dots[0]
        grid[row - 1][col - 1] = MazeTile.PLAYER
        return grid

    # Returns [row, col] 1-based, or False.
    @classmethod
    def FindPlayer(cls, grid):
        for row in cls.Range(len(grid)):
            for col in cls.Range(len(grid[0])):
                if grid[row - 1][col - 1] == MazeTile.PLAYER:
                    return [row, col]
        return False

    @staticmethod
    def GridToString(grid):
        flat = ""
        for cells in grid:
            for cell in cells:
                flat += cell
        return flat

    # The geometry of a board with every per-resolution value looked up, so it is done once per read.
    @staticmethod
    def Resolve(geometry):
        anchor = geometry["anchor"].Get().GetCoords()
        resolved = {
            "centerCol": geometry["centerCol"], "centerRow": geometry["centerRow"],
            "anchorX": anchor[0], "anchorY": anchor[1],
            "termsX": geometry["termsX"], "coefX": geometry["coefX"].Get(),
            "termsY": geometry["termsY"], "coefY": geometry["coefY"].Get(),
            "ledHalf": geometry["ledHalf"].Get(),
            "dotOffset": geometry["dotOffset"].Get(), "dotHalf": geometry["dotHalf"].Get()
        }
        if "blockOffset" in geometry:
            resolved["blockOffset"] = geometry["blockOffset"].Get()
            resolved["blockHalf"] = geometry["blockHalf"].Get()
        return resolved

    # Main LED center of tile [row, col], 1-based.
    @classmethod
    def Point(cls, geometry, row, col):
        dc = col - 1 - geometry["centerCol"]
        dr = row - 1 - geometry["centerRow"]
        return [geometry["anchorX"] + cls.Polynomial(geometry["termsX"], geometry["coefX"], dc, dr),
                geometry["anchorY"] + cls.Polynomial(geometry["termsY"], geometry["coefY"], dc, dr)]

    @staticmethod
    def Polynomial(terms, coefs, dc, dr):
        total = 0
        for index, term in enumerate(terms):
            value = coefs[index]
            for _ in range(term[0]):
                value *= dc
            for _ in range(term[1]):
                value *= dr
            total += value
        return total

    # [x1, y1, x2, y2] around a point, half = [half width, half height].
    @staticmethod
    def AreaAround(point, half):
        return [_Round(point[0] - half[0]), _Round(point[1] - half[1]), _Round(point[0] + half[0]), _Round(point[1] + half[1])]

    @classmethod
    def LedRect(cls, geometry, row, col):
        return cls.AreaAround(cls.Point(geometry, row, col), geometry["ledHalf"])

    @classmethod
    def DotRect(cls, geometry, row, col):
        point = cls.Point(geometry, row, col)
        return cls.AreaAround([point[0] + geometry["dotOffset"][0], point[1] + geometry["dotOffset"][1]], geometry["dotHalf"])

    # The single LED of a 2x2 block, [row, col] being the block's bottom-right cell.
    @classmethod
    def BlockLedRect(cls, geometry, row, col):
        point = cls.Point(geometry, row, col)
        return cls.AreaAround([point[0] + geometry["blockOffset"][0], point[1] + geometry["blockOffset"][1]], geometry["blockHalf"])

    @classmethod
    def HasLed(cls, rect):
        return (cls.RectHasColor(rect, cls.RED_LED, cls.LED_VARIATION)
                or cls.RectHasColor(rect, cls.GREEN_LED, cls.LED_VARIATION))

    # One search, no waiting: the board is read many times a second.
    @staticmethod
    def RectHasColor(rect, color, variation):
        if ScreenSnapshot.IsActive():
            return ScreenSnapshot.Search(rect[0], rect[1], rect[2], rect[3], color, variation) != ""
        try:
            return ScreenSnapshot.PixelSearch(rect[0], rect[1], rect[2], rect[3], color, variation) is not None
        except OSError:
            return False

    @staticmethod
    def Range(count):
        return list(range(1, count + 1))


def _Round(value: float) -> int:
    """AHK Round: halves go away from zero."""
    return int(value + 0.5) if (value >= 0) else -int(-value + 0.5)
