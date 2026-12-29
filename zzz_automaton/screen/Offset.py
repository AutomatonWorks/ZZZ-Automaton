from automaton_commons.screen.capture.LibScreen import IsUltrawide, Resolution
from automaton_commons.screen.resolution.OffsetDef import OffsetDef


class _StaticGetter:
    # AHK static `get` property: evaluated on every access, so IsUltrawide() is read live
    def __init__(self, getter):
        self._getter = getter

    def __get__(self, instance, owner):
        return self._getter()


class Offset:
    NONE = 0

    # --- SelectPromoter screen spacing -----------------------------------------------
    PROMOTER_COLUMN = OffsetDef({
        Resolution.FHD: 210,
        Resolution.QHD: 282
    })
    PROMOTER_ROW = OffsetDef({
        Resolution.FHD: 280,
        Resolution.QHD: 373
    })
    PROMOTER_X_START_POSITION = _StaticGetter(lambda: OffsetDef({Resolution.FHD: 700 if IsUltrawide() else 522, Resolution.QHD: 949 if IsUltrawide() else 696}))
    PROMOTER_Y_START_POSITION = OffsetDef({
        Resolution.FHD: 142,
        Resolution.QHD: 190
    })
    # --- Compendium ------------------------------------------------------------------
    # Spacing between Options within a Compendium Tab
    COMP_OPTION_Y = OffsetDef({
        Resolution.FHD: 109,
        Resolution.QHD: 146
    })
    # Distance between GO buttons (CombatSimulation, AreaPatrol, NotoriousHunt)
    COMP_BTN_Y = OffsetDef({
        Resolution.FHD: 205,
        Resolution.QHD: 273  # multiplied
    })
    # Extra Y when a double-boost event shifts the GO button
    DOUBLE_BOOST = OffsetDef({
        Resolution.FHD: 66,
        Resolution.QHD: 88
    })
    TRAINING_TARGET_X = OffsetDef({
        Resolution.FHD: 138,
        Resolution.QHD: 245
    })
    TRAINING_TARGET_Y = OffsetDef({
        Resolution.FHD: 239,
        Resolution.QHD: 318
    })
    # --- HIA CombatSim ---------------------------------------------------------------
    CARDS = OffsetDef({
        Resolution.FHD: 339,
        Resolution.QHD: 450
    })
    # Only added when a 21:9 entry is translated to 16:9 or 16:10
    CARD_SCREEN_RATIO = OffsetDef({
        Resolution.FHD: 65,
        Resolution.QHD: 97
    })

    # --- SelectTeam name offsets -----------------------------------------------------
    TEAM_CARD_OFFSET = OffsetDef({
        Resolution.FHD: 474,
        Resolution.QHD: 631
    })
    TEAM_CARD_W = OffsetDef({
        Resolution.FHD: 210,
        Resolution.QHD: 260
    })
    # Top starts a few px below the "Attribute Flux" tooltip that can hang over the first card's name
    TEAM_CARD_H = OffsetDef({
        Resolution.FHD: 48,
        Resolution.QHD: 58
    })
    # --- SelectTeamPreset screen spacing ---------------------------------------------
    PRESET_COLUMN = OffsetDef({
        Resolution.FHD: 816,
        Resolution.QHD: 1088
    })
    PRESET_ROW = OffsetDef({
        Resolution.FHD: 280,
        Resolution.QHD: 373
    })
    PRESET_X_START_POSITION = _StaticGetter(lambda: OffsetDef({
                Resolution.FHD: 500 if IsUltrawide() else 600,
                Resolution.QHD: 700 if IsUltrawide() else 800
            }))
    PRESET_Y_START_POSITION = OffsetDef({
        Resolution.FHD: 150,
        Resolution.QHD: 200
    })
    # --- Outposts --------------------------------------------------------------------
    # Filter list spacing
    FILTER_COLUMN = OffsetDef({
        Resolution.FHD: 280,
        Resolution.QHD: 373
    })
    FILTER_ROW = OffsetDef({
        Resolution.FHD: 57,
        Resolution.QHD: 77
    })
    # Y nudge for objective/outpost pixel anchor
    OBJECTIVE_OUTPOST_OFFSET = OffsetDef({
        Resolution.FHD: 164,
        Resolution.QHD: 218  # multiplied
    })
    # Y nudge when no commissions are available
    NO_COMMISSIONS_OFFSET = OffsetDef({
        Resolution.FHD: 305,
        Resolution.QHD: 406  # multiplied
    })
    # From the red mark of a Manage Commission row to the row itself
    CLAIM_ROW_X = OffsetDef({
        Resolution.FHD: 150,
        Resolution.QHD: 200
    })
    CLAIM_ROW_Y = OffsetDef({
        Resolution.FHD: 45,
        Resolution.QHD: 60
    })
    # --- Login events ----------------------------------------------------------------
    CHECK_IN_CARD_WIDTH = OffsetDef({
        Resolution.FHD: 212,
        Resolution.QHD: 283
    })
    # Residual screen-width correction (pre-new-system legacy - to be removed)
    SCREEN_RATIO = OffsetDef({
        Resolution.FHD: 65,
        Resolution.WUXGA: 89,
        Resolution.QHD: 97
    })
    # --- 16:9 layout of the bag and equip screens ------------------------------------
    # The bag category row sits this far left of where a right-anchored element would land
    BAG_CATEGORY_ROW = OffsetDef({
        Resolution.FHD: 66,
        Resolution.QHD: 88
    })
    # The bag grid stays centred and drops two columns on each side
    BAG_GRID_TWO_COLUMNS = OffsetDef({
        Resolution.FHD: 270,
        Resolution.QHD: 360
    })
    # The equip grid keeps its left edge and drops its last column
    EQUIP_GRID_COLUMN = OffsetDef({
        Resolution.FHD: 130,
        Resolution.QHD: 173
    })
    # --- BattleTrial dialog position -------------------------------------------------
    BATTLE_TRIAL_DLG_X = OffsetDef({
        Resolution.FHD: 1200,
        Resolution.QHD: 1200
    })
    BATTLE_TRIAL_DLG_Y = OffsetDef({
        Resolution.FHD: 400,
        Resolution.QHD: 400
    })
    # --- Battle ----------------------------------------------------------------------
    BUFF_INCREMENT = OffsetDef({
        Resolution.FHD: 41,
        Resolution.QHD: 55
    })
    BUFF_X_MIN = OffsetDef({
        Resolution.FHD: 375,
        Resolution.QHD: 503
    })
    BUFF_X_MAX = OffsetDef({
        Resolution.FHD: 395,
        Resolution.QHD: 522
    })
    BUFF_Y_MIN = OffsetDef({
        Resolution.FHD: 95,
        Resolution.QHD: 127
    })
    BUFF_Y_MAX = OffsetDef({
        Resolution.FHD: 97,
        Resolution.QHD: 130
    })
    # --- Battle - Settings -----------------------------------------------------------

    SETTINGS_OPTION = OffsetDef({
        Resolution.FHD: 61,
        Resolution.QHD: 81
    })
    # --- Navigation / MoreFeaturesMenu grid ------------------------------------------
    MORE_FEATURES_X0 = OffsetDef({
        Resolution.FHD: 933,
        Resolution.QHD: 1244
    })
    MORE_FEATURES_Y0 = OffsetDef({
        Resolution.FHD: 400,
        Resolution.QHD: 533
    })
    MORE_FEATURES_DX = OffsetDef({
        Resolution.FHD: 173,
        Resolution.QHD: 231
    })
    MORE_FEATURES_DY = OffsetDef({
        Resolution.FHD: 182,
        Resolution.QHD: 243
    })
    # --- Hollow Zero - combat, steering dead zone and distance label to dot offset ----
    COMBAT_DEADZONE = OffsetDef({
        Resolution.FHD: 112,
        Resolution.QHD: 150
    })
    COMBAT_DOT_OFFSET = OffsetDef({
        Resolution.FHD: 63,
        Resolution.QHD: 84
    })
    COMBAT_PIN_MARGIN = OffsetDef({
        Resolution.FHD: 82,
        Resolution.QHD: 110
    })
    # Rect read for the distance label around the dot icon: half width, above and below the icon center.
    # The label sits beside the icon or, with the camera tilted down, about 65 px (QHD) under it.
    COMBAT_LABEL_REACH = OffsetDef({
        Resolution.FHD: 195,
        Resolution.QHD: 260
    })
    COMBAT_LABEL_RISE = OffsetDef({
        Resolution.FHD: 34,
        Resolution.QHD: 45
    })
    COMBAT_LABEL_DROP = OffsetDef({
        Resolution.FHD: 75,
        Resolution.QHD: 100
    })
    # Window around the last dot icon searched first, before the whole box
    COMBAT_TRACK_REACH = OffsetDef({
        Resolution.FHD: 225,
        Resolution.QHD: 300
    })
