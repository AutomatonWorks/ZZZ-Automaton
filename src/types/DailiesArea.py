from automaton_commons.i18n.Locale import Locale


# ==============================================
# DailiesArea: the daily locales plus their display names.
#
# Which area's dailies to run. Stored as the integer id in the conf. AREAS is
# the single source (id -> locale key for the name); choices() and max() derive
# from it, mirroring LaunchOption.BUTTONS.
# ==============================================

class DailiesArea:
    SIXTH_STREET = 1
    WAIFEI = 2
    ROSCAELIFER = 3

    # id -> locale key for the area name. Order here is the dropdown order.
    AREAS = {
        SIXTH_STREET: "area.sixthstreet",
        WAIFEI: "area.waifei",
        ROSCAELIFER: "area.roscaelifer",
    }

    @staticmethod
    def Max():
        highest = 0
        for areaID in DailiesArea.AREAS:
            if areaID > highest:
                highest = areaID
        return highest

    @staticmethod
    def Choices():
        out = []
        for areaID, localeKey in DailiesArea.AREAS.items():
            out.append([areaID, Locale.Get(localeKey)])
        return out
