from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.markers.AllMarkers import AllMarkers
from automaton_commons.screen.markers.PixelMarker import PixelMarker
from automaton_commons.screen.navigation.ButtonKeys import ButtonKeys
from automaton_commons.screen.navigation.ItemGrid import ItemGrid
from automaton_commons.screen.navigation.TabKeys import TabKeys
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.hotkeys.QoLKey import QoLKey
from yorha.vision.PixelGroup import AnyOf
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.keyhints.KeyCaps import KeyCaps
from zzz_automaton.ui_navigation.Navigation import Back


# The bag (W-Engines, Drive Discs, Materials, Key Items): WASD walks the item grid, Previous/Next step through
# the four category icons, MainAction opens View on the W-Engine and Drive Disc categories.
# A bag screen is the back button plus one highlighted category icon; the highlight pulses (see AgentTabs).
class BagScreens:

    FIRST_TILE = PixelDef("", Position.C, AspectRatio.U, "BagScreens.FIRST_TILE", {
        Resolution.FHD: [226, 275, Offset.BAG_GRID_TWO_COLUMNS.Neg()],
        Resolution.QHD: [301, 366, Offset.BAG_GRID_TWO_COLUMNS.Neg()],
    })
    LAST_TILE = PixelDef("", Position.C, AspectRatio.U, "BagScreens.LAST_TILE", {
        Resolution.FHD: [1849, 800, Offset.BAG_GRID_TWO_COLUMNS],
        Resolution.QHD: [2465, 1066, Offset.BAG_GRID_TWO_COLUMNS],
    })
    # Left of the game's own "R Discard" hint.
    KEY_HINT = PixelDef("", Position.R, AspectRatio.U, "BagScreens.KEY_HINT", {
        Resolution.FHD: [2096, 1031, Offset.NONE],
        Resolution.QHD: [2821, 1375, Offset.NONE],
    })

    # The View button sits a little further left on W-Engines than on Drive Discs; this point is on both.
    VIEW = PixelDef("", Position.R, AspectRatio.U, "BagScreens.VIEW", {
        Resolution.FHD: [2259, 835, Offset.NONE],
        Resolution.QHD: [3039, 1113, Offset.NONE],
    })
    VIEW_HINT = PixelDef("", Position.R, AspectRatio.U, "BagScreens.VIEW_HINT", {
        Resolution.FHD: [2173, 835, Offset.NONE],
        Resolution.QHD: [2924, 1113, Offset.NONE],
    })

    W_ENGINES = PixelDef("", Position.R, AspectRatio.U, "BagScreens.W_ENGINES", {
        Resolution.FHD: [2028, 169, Offset.BAG_CATEGORY_ROW.Neg()],
        Resolution.QHD: [2730, 225, Offset.BAG_CATEGORY_ROW.Neg()],
    })
    DRIVE_DISCS = PixelDef("", Position.R, AspectRatio.U, "BagScreens.DRIVE_DISCS", {
        Resolution.FHD: [2121, 169, Offset.BAG_CATEGORY_ROW.Neg()],
        Resolution.QHD: [2855, 225, Offset.BAG_CATEGORY_ROW.Neg()],
    })
    MATERIALS = PixelDef("", Position.R, AspectRatio.U, "BagScreens.MATERIALS", {
        Resolution.FHD: [2216, 169, Offset.BAG_CATEGORY_ROW.Neg()],
        Resolution.QHD: [2981, 225, Offset.BAG_CATEGORY_ROW.Neg()],
    })
    KEY_ITEMS = PixelDef("", Position.R, AspectRatio.U, "BagScreens.KEY_ITEMS", {
        Resolution.FHD: [2310, 169, Offset.BAG_CATEGORY_ROW.Neg()],
        Resolution.QHD: [3106, 225, Offset.BAG_CATEGORY_ROW.Neg()],
    })

    W_ENGINES_OPEN = PixelDef("0xC8CC00", Position.R, AspectRatio.U, "BagScreens.W_ENGINES_OPEN", {
        Resolution.FHD: [1999, 169, Offset.BAG_CATEGORY_ROW.Neg()],
        Resolution.QHD: [2692, 225, Offset.BAG_CATEGORY_ROW.Neg()],
    })
    DRIVE_DISCS_OPEN = PixelDef("0xC8CC00", Position.R, AspectRatio.U, "BagScreens.DRIVE_DISCS_OPEN", {
        Resolution.FHD: [2093, 169, Offset.BAG_CATEGORY_ROW.Neg()],
        Resolution.QHD: [2817, 225, Offset.BAG_CATEGORY_ROW.Neg()],
    })
    MATERIALS_OPEN = PixelDef("0xC8CC00", Position.R, AspectRatio.U, "BagScreens.MATERIALS_OPEN", {
        Resolution.FHD: [2187, 169, Offset.BAG_CATEGORY_ROW.Neg()],
        Resolution.QHD: [2943, 225, Offset.BAG_CATEGORY_ROW.Neg()],
    })
    KEY_ITEMS_OPEN = PixelDef("0xC8CC00", Position.R, AspectRatio.U, "BagScreens.KEY_ITEMS_OPEN", {
        Resolution.FHD: [2281, 169, Offset.BAG_CATEGORY_ROW.Neg()],
        Resolution.QHD: [3068, 225, Offset.BAG_CATEGORY_ROW.Neg()],
    })

    PREVIOUS_HINT = PixelDef("", Position.R, AspectRatio.U, "BagScreens.PREVIOUS_HINT", {
        Resolution.FHD: [1896, 169, Offset.BAG_CATEGORY_ROW.Neg()],
        Resolution.QHD: [2555, 225, Offset.BAG_CATEGORY_ROW.Neg()],
    })
    NEXT_HINT = PixelDef("", Position.R, AspectRatio.U, "BagScreens.NEXT_HINT", {
        Resolution.FHD: [2442, 169, Offset.BAG_CATEGORY_ROW.Neg()],
        Resolution.QHD: [3282, 225, Offset.BAG_CATEGORY_ROW.Neg()],
    })
    DETAIL_STROKE = PixelDef("0x2E2E2E", Position.R, AspectRatio.U, "BagScreens.DETAIL_STROKE", {
        Resolution.FHD: [1996, 245, Offset.NONE],
        Resolution.QHD: [2687, 326, Offset.NONE],
    })
    DETAIL_HOLE = PixelDef("0x000000", Position.R, AspectRatio.U, "BagScreens.DETAIL_HOLE", {
        Resolution.FHD: [2000, 245, Offset.NONE],
        Resolution.QHD: [2691, 327, Offset.NONE],
    })

    VARIATION = 70
    DETAIL_VARIATION = 10
    WHEEL_NOTCHES = 1

    # Built after each settings save: the keys are QoL keys.
    @classmethod
    def All(cls) -> list:
        tabs = [(cls.W_ENGINES_OPEN, cls.W_ENGINES), (cls.DRIVE_DISCS_OPEN, cls.DRIVE_DISCS),
                (cls.MATERIALS_OPEN, cls.MATERIALS), (cls.KEY_ITEMS_OPEN, cls.KEY_ITEMS)]
        detailMarker = PixelMarker([cls.DETAIL_STROKE, cls.DETAIL_HOLE], cls.DETAIL_VARIATION)
        bagMarker = AllMarkers(PixelMarker([Back.NORMAL, AnyOf(*[openPixel for openPixel, _ in tabs])], cls.VARIATION),
                               detailMarker)
        viewMarker = AllMarkers(PixelMarker([Back.NORMAL, AnyOf(cls.W_ENGINES_OPEN, cls.DRIVE_DISCS_OPEN)],
                                            cls.VARIATION), detailMarker)
        grid = ItemGrid("Bag", bagMarker, cls.FIRST_TILE, cls.LAST_TILE, {AspectRatio.U: 13, AspectRatio.W: 9}, 4, KeyCaps.WasdHint(cls.KEY_HINT),
                        cls.WHEEL_NOTCHES)
        categories = TabKeys("Bag categories", bagMarker, tabs, QoLKey.Previous, QoLKey.Next,
                             {QoLKey.Previous: cls.PREVIOUS_HINT, QoLKey.Next: cls.NEXT_HINT}, KeyCaps.STYLE,
                             cls.VARIATION)
        view = ButtonKeys("Bag view", viewMarker, {QoLKey.MainAction: cls.VIEW}, KeyCaps.STYLE,
                          {QoLKey.MainAction: cls.VIEW_HINT})
        return [grid, categories, view]
