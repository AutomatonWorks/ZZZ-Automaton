from automaton_commons.gui.keyhints.KeyCapStyle import KeyCapStyle
from automaton_commons.utils.hotkeys.QoLKey import QoLKey


class KeyCaps:

    STYLE = KeyCapStyle({
        "shape": "circle",
        "size": 40,
        "gap": 6,
        "fill": 0xFF000000,
        "fillInset": 4,
        "ring": 0xFF323232,
        "ringWidth": 3,
        "accent": 0,
        "text": 0xFFFFFFFF,
        "font": "Segoe UI Black",
        "fontStyle": 0,
        "fontSize": 17,
        "arrowColor": 0xFF9A9A9A,
        "arrowSize": 11,
        "pressedFill": 0xFF8E8E8E,
        "pressedText": 0xFF000000,
        "pressedArrowColor": 0xFF000000,
    })

    @classmethod
    def WasdHint(cls, at) -> dict:
        return {
            "rows": [
                [QoLKey.Cap(QoLKey.Up, "up")],
                [QoLKey.Cap(QoLKey.Left, "left"), QoLKey.Cap(QoLKey.Down, "down"), QoLKey.Cap(QoLKey.Right, "right")],
            ],
            "at": at,
            "style": cls.STYLE,
        }
