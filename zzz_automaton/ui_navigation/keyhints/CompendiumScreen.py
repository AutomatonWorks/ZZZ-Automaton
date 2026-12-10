from automaton_commons.screen.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.PixelMarker import PixelMarker
from automaton_commons.screen.TabKeys import TabKeys
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.types.PixelGroup import AnyOf
from automaton_commons.utils.QoLKey import QoLKey
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.keyhints.CompendiumList import CompendiumList
from zzz_automaton.ui_navigation.keyhints.KeyCaps import KeyCaps


# Previous/Next step through the compendium's Primer / Errands / Training / Combat / Tactics tabs.
# The compendium is its red close button plus one yellow (open) tab.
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
    @classmethod
    def All(cls) -> list:
        tabs = [(cls.PRIMER_OPEN, cls.PRIMER), (cls.ERRANDS_OPEN, cls.ERRANDS), (cls.TRAINING_OPEN, cls.TRAINING),
                (cls.COMBAT_OPEN, cls.COMBAT), (cls.TACTICS_OPEN, cls.TACTICS)]
        marker = PixelMarker([cls.CLOSE_BUTTON, AnyOf(*[openPixel for openPixel, _ in tabs])], cls.VARIATION)
        listMarker = PixelMarker([cls.CLOSE_BUTTON, AnyOf(cls.PRIMER_OPEN, cls.TRAINING_OPEN, cls.COMBAT_OPEN,
                                                           cls.TACTICS_OPEN)], cls.VARIATION)
        return [TabKeys("Compendium tabs", marker, tabs, QoLKey.Previous, QoLKey.Next,
                        {QoLKey.Previous: cls.PREVIOUS_HINT, QoLKey.Next: cls.NEXT_HINT}, KeyCaps.STYLE, cls.VARIATION),
                CompendiumList("Compendium list", listMarker, QoLKey.Up, QoLKey.Down, KeyCaps.STYLE)]
