import re

import pytest

from automaton_commons.gui.ConfigPayloadCore import _ConfigLanguagesJson
from automaton_commons.i18n.LangCommons_de import LangCommons_de
from automaton_commons.i18n.LangCommons_en import LangCommons_en
from automaton_commons.i18n.Locale import Locale
from zzz_automaton.i18n.Lang_de import Lang_de
from zzz_automaton.i18n.Lang_en import Lang_en
from zzz_automaton.types.LaunchOption import LaunchOption
from zzz_automaton.utils.reporting.Report import Report

PAIRS = [(LangCommons_en, LangCommons_de), (Lang_en, Lang_de)]


def _Placeholders(text):
    return sorted(re.findall(r"\{\w+\}", text))


@pytest.fixture
def german(monkeypatch):
    monkeypatch.setattr(Locale, "Lang", classmethod(lambda cls: "de"))


def test_GermanHasEveryCommonText():
    assert set(LangCommons_de.STRINGS) == set(LangCommons_en.STRINGS)


def test_GermanHasEveryGameText():
    assert set(Lang_de.STRINGS) == set(Lang_en.STRINGS)


@pytest.mark.parametrize("english, german", PAIRS)
def test_GermanKeepsThePlaceholders(english, german):
    different = [id_ for id_, text in german.STRINGS.items() if _Placeholders(text) != _Placeholders(english.STRINGS[id_])]
    assert different == []


def test_DropdownOffersGerman():
    assert _ConfigLanguagesJson() == [["en", "English"], ["de", "Deutsch"]]


def test_TheInterfaceTurnsGerman(german):
    assert Locale.Get("gui.common.save") == "Speichern"
    assert Locale.GuiStrings()["common.save"] == "Speichern"
    assert Report.MAIL_NOT_OPENED == "der Bildschirm der Nachrichten hat sich nicht geöffnet"
    assert LaunchOption.Label(LaunchOption.DAILIES) == "Tägliches erledigen"


def test_WhatIsReadOnScreenFollowsTheSameLanguage(german):
    assert Locale.GameText("ocr.confirm") == Lang_de.STRINGS["ocr.confirm"]
    assert Locale.OcrLanguage() == "de-DE"


def test_AMissingTextShowsInEnglish(german, monkeypatch):
    monkeypatch.delitem(Lang_de.STRINGS, "gui.common.save")
    monkeypatch.delitem(LangCommons_de.STRINGS, "gui.common.save", raising=False)
    assert Locale.Get("gui.common.save") == "Save"
