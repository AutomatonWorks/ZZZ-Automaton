from zzz_automaton.types.MazeDef import MazeDef


# Pattern: 5 row strings, top-left first.
# F marks the goal tile, B every tile of a 2x2 block and P the start.
# Full reference in constants.py, class MazeTile
class Maze:
    REST_AREA = MazeDef("Rest area", [
        "...WFW...",
        ".WWVOHWW.",
        "WWOOOOOWR",
        "SGOOVOOGO",
        "WWOOOOOWO",
        ".WWOVOOW.",
        "..WWPWV.."
    ])

    FLOOR_1_A = MazeDef("Floor 1 Variant A", [
        "EOOOO",
        "S.V.O",
        "OVPVO",
        "O...V",
        "OOFOC"
    ])

    FLOOR_1_B = MazeDef("Floor 1 Variant B", [
        "VVVVO",
        "OP.OO",
        "E.BB.",
        "OCBBV",
        "VV.VF"
    ])

    FLOOR_1_C = MazeDef("Floor 1 Variant C", [
        "PVECV",
        "OV...",
        "OVOOV",
        "O....",
        "EVVVF"
    ])

    FLOOR_2_A = MazeDef("Floor 2 Variant A", [
        "C.OOP",
        "VVBBV",
        "V.BBV",
        "H..V.",
        "FOOVS"
    ])

    FLOOR_2_B = MazeDef("Floor 2 Variant B", [
        "FH.O.",
        "SOVVO",
        ".V.O.",
        "VVOEV",
        ".V.VP"
    ])

    # AHK OwnProps() enumerates by name, case-insensitive
    @classmethod
    def All(cls):
        mazes = []
        for name in sorted(vars(cls), key=str.lower):
            value = getattr(cls, name)
            if isinstance(value, MazeDef):
                mazes.append(value)
        return mazes
