import sys

import pytest

from automaton_commons.tools.RemoteSettingsAudit import CheckGame


@pytest.mark.skipif(sys.platform != "win32", reason="The app shell requires Windows")
def test_ManagerCoversTheAccountForm(tmp_path):
    CheckGame("zzz_automaton", tmp_path)
