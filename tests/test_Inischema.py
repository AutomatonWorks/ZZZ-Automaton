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
    assert {"conf", "accounts"} <= set(files)
    assert game_conf.CONF.Checksum() == files["conf"].Checksum()
    for name, schema in files.items():
        text = Render(schema, IniData(), "App")
        assert text.endswith(f"[Meta]\r\nversion={schema.version}\r\nschema={schema.Checksum()}\r\n"), name
        assert "\n" not in text.replace("\r\n", ""), name
        for section in schema.sections:
            if (not section.repeated) and (not section.free):
                assert f"[{section.name}]\r\n" in text, (name, section.name)
