from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.markers.PixelMarker import PixelMarker
from automaton_commons.screen.navigation.TabKeys import TabKeys
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.hotkeys.QoLKey import QoLKey
from yorha.vision.PixelGroup import AllOf, AnyOf
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Compendium import Compendium
from zzz_automaton.ui_navigation.keyhints.compendium.CompendiumList import CompendiumList
from zzz_automaton.ui_navigation.keyhints.KeyCaps import KeyCaps


# Previous/Next step through the compendium's Primer / Errands / Training / Combat / Tactics tabs, or the four
# wider ones of an account without Primer. The compendium is its red close button plus one yellow (open) tab.
# Up/Down walk the left column on every tab but Errands, which has none.
class CompendiumScreen:

    PRIMER = PixelDef("", Position.C, AspectRatio.U, "CompendiumScreen.PRIMER", {
        Resolution.FHD: [1117, 181, Offset.NONE],
        Resolution.QHD: [1502, 241, Offset.NONE],
    })
    ERRANDS = PixelDef("", Position.C, AspectRatio.U, "CompendiumScreen.ERRANDS", {
        Resolution.FHD: [1303, 181, Offset.NONE],
        Resolution.QHD: [1751, 241, Offset.NONE],
    })
    TRAINING = PixelDef("", Position.C, AspectRatio.U, "CompendiumScreen.TRAINING", {
        Resolution.FHD: [1493, 181, Offset.NONE],
        Resolution.QHD: [2004, 241, Offset.NONE],
    })
    COMBAT = PixelDef("", Position.C, AspectRatio.U, "CompendiumScreen.COMBAT", {
        Resolution.FHD: [1680, 181, Offset.NONE],
        Resolution.QHD: [2253, 241, Offset.NONE],
    })
    TACTICS = PixelDef("", Position.C, AspectRatio.U, "CompendiumScreen.TACTICS", {
        Resolution.FHD: [1868, 181, Offset.NONE],
        Resolution.QHD: [2504, 241, Offset.NONE],
    })

    PRIMER_OPEN = PixelDef("0xD2AC09", Position.C, AspectRatio.U, "CompendiumScreen.PRIMER_OPEN", {
        Resolution.FHD: [1045, 204, Offset.NONE],
        Resolution.QHD: [1407, 272, Offset.NONE],
    })
    ERRANDS_OPEN = PixelDef("0xD2AC09", Position.C, AspectRatio.U, "CompendiumScreen.ERRANDS_OPEN", {
        Resolution.FHD: [1232, 204, Offset.NONE],
        Resolution.QHD: [1656, 272, Offset.NONE],
    })
    TRAINING_OPEN = PixelDef("0xD2AC09", Position.C, AspectRatio.U, "CompendiumScreen.TRAINING_OPEN", {
        Resolution.FHD: [1422, 204, Offset.NONE],
        Resolution.QHD: [1909, 272, Offset.NONE],
    })
    COMBAT_OPEN = PixelDef("0xD2AC09", Position.C, AspectRatio.U, "CompendiumScreen.COMBAT_OPEN", {
        Resolution.FHD: [1609, 204, Offset.NONE],
        Resolution.QHD: [2159, 272, Offset.NONE],
    })
    TACTICS_OPEN = PixelDef("0xD2AC09", Position.C, AspectRatio.U, "CompendiumScreen.TACTICS_OPEN", {
        Resolution.FHD: [1798, 204, Offset.NONE],
        Resolution.QHD: [2410, 272, Offset.NONE],
    })

    # Accounts without the Primer tab: four wider tabs
    FOUR_ERRANDS = PixelDef("", Position.C, AspectRatio.U, "CompendiumScreen.FOUR_ERRANDS", {
        Resolution.FHD: [1140, 181, Offset.NONE],
        Resolution.QHD: [1533, 241, Offset.NONE],
    })
    FOUR_TRAINING = PixelDef("", Position.C, AspectRatio.U, "CompendiumScreen.FOUR_TRAINING", {
        Resolution.FHD: [1375, 181, Offset.NONE],
        Resolution.QHD: [1846, 241, Offset.NONE],
    })
    FOUR_COMBAT = PixelDef("", Position.C, AspectRatio.U, "CompendiumScreen.FOUR_COMBAT", {
        Resolution.FHD: [1609, 181, Offset.NONE],
        Resolution.QHD: [2159, 241, Offset.NONE],
    })
    FOUR_TACTICS = PixelDef("", Position.C, AspectRatio.U, "CompendiumScreen.FOUR_TACTICS", {
        Resolution.FHD: [1844, 181, Offset.NONE],
        Resolution.QHD: [2471, 241, Offset.NONE],
    })

    FOUR_ERRANDS_OPEN = PixelDef("0xD2AC09", Position.C, AspectRatio.U, "CompendiumScreen.FOUR_ERRANDS_OPEN", {
        Resolution.FHD: [1040, 204, Offset.NONE],
        Resolution.QHD: [1400, 272, Offset.NONE],
    })
    FOUR_TRAINING_OPEN = PixelDef("0xD2AC09", Position.C, AspectRatio.U, "CompendiumScreen.FOUR_TRAINING_OPEN", {
        Resolution.FHD: [1275, 204, Offset.NONE],
        Resolution.QHD: [1713, 272, Offset.NONE],
    })
    FOUR_COMBAT_OPEN = PixelDef("0xD2AC09", Position.C, AspectRatio.U, "CompendiumScreen.FOUR_COMBAT_OPEN", {
        Resolution.FHD: [1509, 204, Offset.NONE],
        Resolution.QHD: [2026, 272, Offset.NONE],
    })
    FOUR_TACTICS_OPEN = PixelDef("0xD2AC09", Position.C, AspectRatio.U, "CompendiumScreen.FOUR_TACTICS_OPEN", {
        Resolution.FHD: [1744, 204, Offset.NONE],
        Resolution.QHD: [2338, 272, Offset.NONE],
    })

    CLOSE_BUTTON = PixelDef("0x931600", Position.C, AspectRatio.U, "CompendiumScreen.CLOSE_BUTTON", {
        Resolution.FHD: [2058, 258, Offset.NONE],
        Resolution.QHD: [2757, 344, Offset.NONE],
    })

    PREVIOUS_HINT = PixelDef("", Position.C, AspectRatio.U, "CompendiumScreen.PREVIOUS_HINT", {
        Resolution.FHD: [997, 181, Offset.NONE],
        Resolution.QHD: [1342, 241, Offset.NONE],
    })
    NEXT_HINT = PixelDef("", Position.C, AspectRatio.U, "CompendiumScreen.NEXT_HINT", {
        Resolution.FHD: [1990, 181, Offset.NONE],
        Resolution.QHD: [2666, 241, Offset.NONE],
    })

    VARIATION = 30

    # Built after each settings save: the keys are QoL keys.
    # The two layouts' open pixels overlap each other's tabs, so each set also needs its layout's gap.
    @classmethod
    def All(cls) -> list:
        fiveTabs = [(cls.PRIMER_OPEN, cls.PRIMER), (cls.ERRANDS_OPEN, cls.ERRANDS), (cls.TRAINING_OPEN, cls.TRAINING),
                    (cls.COMBAT_OPEN, cls.COMBAT), (cls.TACTICS_OPEN, cls.TACTICS)]
        fourTabs = [(cls.FOUR_ERRANDS_OPEN, cls.FOUR_ERRANDS), (cls.FOUR_TRAINING_OPEN, cls.FOUR_TRAINING),
                    (cls.FOUR_COMBAT_OPEN, cls.FOUR_COMBAT), (cls.FOUR_TACTICS_OPEN, cls.FOUR_TACTICS)]
        fiveMarker = PixelMarker([cls.CLOSE_BUTTON, Compendium.FIVE_TABS_GAP,
                                  AnyOf(*[openPixel for openPixel, _ in fiveTabs])], cls.VARIATION)
        fourMarker = PixelMarker([cls.CLOSE_BUTTON, Compendium.FOUR_TABS_GAP,
                                  AnyOf(*[openPixel for openPixel, _ in fourTabs])], cls.VARIATION)
        listMarker = PixelMarker([cls.CLOSE_BUTTON, AnyOf(
            AllOf(Compendium.FIVE_TABS_GAP, AnyOf(cls.PRIMER_OPEN, cls.TRAINING_OPEN, cls.COMBAT_OPEN, cls.TACTICS_OPEN)),
            AllOf(Compendium.FOUR_TABS_GAP, AnyOf(cls.FOUR_TRAINING_OPEN, cls.FOUR_COMBAT_OPEN, cls.FOUR_TACTICS_OPEN)),
        )], cls.VARIATION)
        hints = {QoLKey.Previous: cls.PREVIOUS_HINT, QoLKey.Next: cls.NEXT_HINT}
        return [TabKeys("Compendium tabs", fiveMarker, fiveTabs, QoLKey.Previous, QoLKey.Next, hints, KeyCaps.STYLE,
                        cls.VARIATION),
                TabKeys("Compendium tabs", fourMarker, fourTabs, QoLKey.Previous, QoLKey.Next, hints, KeyCaps.STYLE,
                        cls.VARIATION),
                CompendiumList("Compendium list", listMarker, QoLKey.Up, QoLKey.Down, KeyCaps.STYLE)]
