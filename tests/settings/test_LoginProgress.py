from unittest.mock import Mock

import pytest

from zzz_automaton.login import LoginManager as login


@pytest.mark.parametrize("screen", ["puzzle", "agreement", "form", "reconnect", "download", "title"])
def test_begin_login_only_clicks_unobstructed_title(monkeypatch, screen):
    game = login.LoginManager
    click = Mock()
    monkeypatch.setattr(login, "Click", click)
    for name, pixel in (("puzzle", game.PUZZLE_POPUP), ("agreement", game.EULA.POPUP),
                        ("form", game.LOGIN_FORM), ("reconnect", game.RECONNECT_PROMPT),
                        ("download", game.DOWNLOAD_PROMPT), ("title", game.COGWHEEL)):
        monkeypatch.setattr(pixel, "Wait", Mock(return_value=(screen == name)))

    assert game.BeginLogin()
    if screen == "title":
        click.assert_called_once_with(game.VCR)
    else:
        click.assert_not_called()
