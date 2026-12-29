from automaton_commons.i18n.Locale import Locale


def GameLabel(english, german):
    """The pixel of a button's label, which sits elsewhere in German."""
    return german if (Locale.GameLang() == "de") else english
