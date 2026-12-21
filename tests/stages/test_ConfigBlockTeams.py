import json
import os
import subprocess
import sys

import pytest

if sys.platform != "win32":
    pytest.skip("the app shell is Windows-only", allow_module_level=True)

# A fresh interpreter: AssignHosts sets the commons' @host globals for good, and the data folder is
# resolved when FileHelper is imported, so neither can leak into the other tests.
BUILD_CONFIG_BLOCK = """
import json
from automaton_commons.utils.launch import LaunchFlow
from automaton_commons.utils.storage.FileHelper import FileHelper
from zzz_automaton import Main

Main.AssignHosts()
FileHelper.GenerateFolderStructure()
block = LaunchFlow.configBlock()
print(json.dumps({"data_dir": FileHelper.dataDir, "stage_teams": block["stage_teams"]}))
"""


def test_ConfigBlockBuildsTheStageTeams(tmp_path):
    env = {**os.environ, "AUTOMATON_DATA_DIR": str(tmp_path), "QT_QPA_PLATFORM": "offscreen"}
    result = subprocess.run([sys.executable, "-c", BUILD_CONFIG_BLOCK], env=env, capture_output=True,
                            text=True, timeout=120, check=False)
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout.strip().splitlines()[-1])
    assert payload["data_dir"] == str(tmp_path)
    teams = payload["stage_teams"]["teams"]
    assert [team["id"] for team in teams] == [1, 2, 3, 4, 98]
    assert [team["dev_only"] for team in teams] == [False, False, False, False, True]
    assert teams[4]["label"] == "Corin, Nekomata and Piper"
    assert teams[0]["label"] == "Yuzuha, Astra and Miyabi"
    assert teams[3]["label"] == "Remielle, Phoenix and Velina"
    for team in teams:
        assert len(team["agents"]) == 3
        assert len(team["by_mindscape"]) == 7
    ysg2 = teams[2]["by_mindscape"]
    assert ysg2[0]["label"] == "Sunna, Zhao and Ye Shunguang"
    assert ysg2[1]["label"] == "Ye Shunguang, Zhao and Sunna"
    assert ysg2[6]["label"] == ysg2[1]["label"]
    assert [agent["name"] for agent in ysg2[0]["agents"]] == ["Sunna", "Zhao", "Ye Shunguang"]
