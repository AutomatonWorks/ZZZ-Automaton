from automaton_gui import Game as game_conf
from automaton_gui.Inischema import (
    FindSchema,
    IniData,
    LoadSchema,
    Render,
)
from zzz_automaton.gui import GameConf as zzz_game_conf


def test_GameSchemaLoadsAndFeedsGameConf():
    files = LoadSchema(FindSchema(zzz_game_conf.__file__)).FILES
    assert files["conf"] is not None and "accounts" in files
    assert game_conf.CONF.Checksum() == files["conf"].Checksum()
    for name, schema in files.items():
        assert Render(schema, IniData(), "App").endswith("\r\n"), name
