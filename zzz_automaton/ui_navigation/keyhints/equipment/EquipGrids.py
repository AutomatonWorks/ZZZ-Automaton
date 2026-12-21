from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.markers.AllMarkers import AllMarkers
from automaton_commons.screen.markers.OcrMarker import OcrMarker
from automaton_commons.screen.markers.PixelMarker import PixelMarker
from automaton_commons.screen.navigation.ButtonKeys import ButtonKeys
from automaton_commons.screen.navigation.ItemGrid import ItemGrid
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.hotkeys.QoLKey import QoLKey
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.keyhints.equipment.DiscSlots import DiscSlots
from zzz_automaton.ui_navigation.keyhints.KeyCaps import KeyCaps


# Neither screen has a title, so each is told apart by a button only it shows.
class EquipGrids:

    FIRST_TILE = PixelDef("", Position.L, AspectRatio.U, "EquipGrids.FIRST_TILE", {
        Resolution.FHD: [139, 180, Offset.NONE],
        Resolution.QHD: [185, 240, Offset.NONE],
    })
    LAST_TILE = PixelDef("", Position.L, AspectRatio.U, "EquipGrids.LAST_TILE", {
        Resolution.FHD: [659, 863, Offset.EQUIP_GRID_COLUMN],
        Resolution.QHD: [878, 1151, Offset.EQUIP_GRID_COLUMN],
    })

    DISMANTLE_BUTTON = PixelDef("", Position.R, AspectRatio.U, "EquipGrids.DISMANTLE_BUTTON", {
        Resolution.FHD: [2055, 28, 2240, 78, Offset.NONE], Resolution.WUXGA: [2055, 88, 2240, 138, Offset.NONE],
        Resolution.QHD: [2765, 40, 3010, 100, Offset.NONE], Resolution.WQXGA: [2765, 120, 3010, 180, Offset.NONE],
    })
    # The blue icon of the Dismantle button: the cheap check before the OCR reads the button.
    DISMANTLE_ICON = PixelDef("0x00BAFF", Position.R, AspectRatio.U, "EquipGrids.DISMANTLE_ICON", {
        Resolution.FHD: [2034, 52, Offset.NONE], Resolution.WUXGA: [2034, 112, Offset.NONE],
        Resolution.QHD: [2738, 69, Offset.NONE], Resolution.WQXGA: [2738, 149, Offset.NONE],
    })
    RECYCLE_BUTTON = PixelDef("", Position.R, AspectRatio.U, "EquipGrids.RECYCLE_BUTTON", {
        Resolution.FHD: [2324, 28, 2492, 78, Offset.NONE], Resolution.WUXGA: [2324, 88, 2492, 138, Offset.NONE],
        Resolution.QHD: [3125, 40, 3350, 100, Offset.NONE], Resolution.WQXGA: [3125, 120, 3350, 180, Offset.NONE],
    })
    # The blue icon of the Recycle button; the disc screen has its orange Customization icon there.
    RECYCLE_ICON = PixelDef("0x00BAFF", Position.R, AspectRatio.U, "EquipGrids.RECYCLE_ICON", {
        Resolution.FHD: [2289, 52, Offset.NONE], Resolution.WUXGA: [2289, 112, Offset.NONE],
        Resolution.QHD: [3079, 69, Offset.NONE], Resolution.WQXGA: [3079, 149, Offset.NONE],
    })

    KEY_HINT = PixelDef("", Position.R, AspectRatio.U, "EquipGrids.KEY_HINT", {
        Resolution.FHD: [1681, 51, Offset.NONE], Resolution.WUXGA: [1681, 111, Offset.NONE],
        Resolution.QHD: [2268, 69, Offset.NONE], Resolution.WQXGA: [2268, 149, Offset.NONE],
    })

    # Disc screen buttons; the middle one reads Replace or Remove depending on the selected disc.
    REPLACE_BUTTON = PixelDef("", Position.R, AspectRatio.U, "EquipGrids.REPLACE_BUTTON", {
        Resolution.FHD: [2121, 1028, Offset.NONE],
        Resolution.QHD: [2855, 1371, Offset.NONE],
    })
    REPLACE_HINT = PixelDef("", Position.R, AspectRatio.U, "EquipGrids.REPLACE_HINT", {
        Resolution.FHD: [2039, 1028, Offset.NONE],
        Resolution.QHD: [2745, 1371, Offset.NONE],
    })
    ENHANCE_BUTTON = PixelDef("", Position.R, AspectRatio.U, "EquipGrids.ENHANCE_BUTTON", {
        Resolution.FHD: [2377, 1028, Offset.NONE],
        Resolution.QHD: [3196, 1371, Offset.NONE],
    })
    ENHANCE_HINT = PixelDef("", Position.R, AspectRatio.U, "EquipGrids.ENHANCE_HINT", {
        Resolution.FHD: [2294, 1028, Offset.NONE],
        Resolution.QHD: [3085, 1371, Offset.NONE],
    })

    # AHK built WASD_HINT, DISCS and W_ENGINES once at load; they read the QoL keys, so all() builds them after
    # each settings save. Pixels tell a screen apart cheaply every tick; the OCR only confirms it.
    @classmethod
    def All(cls) -> list:
        wasdHint = KeyCaps.WasdHint(cls.KEY_HINT)
        discsMarker = AllMarkers(PixelMarker(cls.DISMANTLE_ICON, 25), OcrMarker(cls.DISMANTLE_BUTTON, "screen.dismantle"))
        wEnginesMarker = AllMarkers(PixelMarker(cls.RECYCLE_ICON, 25), OcrMarker(cls.RECYCLE_BUTTON, "screen.recycle"))
        discs = ItemGrid("Drive Discs", discsMarker,
                         cls.FIRST_TILE, cls.LAST_TILE, {AspectRatio.U: 5, AspectRatio.W: 4}, 5, wasdHint, ItemGrid.LEARN_WHEEL_NOTCHES)
        wEngines = ItemGrid("W-Engines", wEnginesMarker,
                             cls.FIRST_TILE, cls.LAST_TILE, {AspectRatio.U: 5, AspectRatio.W: 4}, 5, wasdHint, ItemGrid.LEARN_WHEEL_NOTCHES)
        discButtons = {QoLKey.Next: cls.REPLACE_BUTTON, QoLKey.MainAction: cls.ENHANCE_BUTTON} | DiscSlots.Buttons()
        discHints = {QoLKey.Next: cls.REPLACE_HINT, QoLKey.MainAction: cls.ENHANCE_HINT} | DiscSlots.HintPositions()
        discActions = ButtonKeys("Disc actions", discsMarker, discButtons, KeyCaps.STYLE, discHints)
        # The W-Engine screen has the same Remove/Enhance buttons and disc slots as the disc screen.
        wEngineActions = ButtonKeys("W-Engine actions", wEnginesMarker, discButtons, KeyCaps.STYLE, discHints)
        return [discs, wEngines, discActions, wEngineActions]
