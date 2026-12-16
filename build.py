"""Builds the game into one Windows exe: python build.py [--console] [--no-admin] (the VS Code extension's Compile).

Any Python can start it: it syncs the project's .venv with uv.lock and re-runs itself inside it, where
automaton_commons.tools.Compiler and PyInstaller live. The exe lands in .compiled/.
"""

import os
import subprocess
import sys
from pathlib import Path

# Read by the VS Code extension; the same name as Constants.App.name
APP_NAME = "ZZZ-Automaton"
ROOT = Path(__file__).resolve().parent
VENV_PYTHON = ROOT / ".venv" / "Scripts" / "python.exe"

if __name__ == "__main__":
    if Path(sys.executable).resolve() != VENV_PYTHON.resolve():
        # every build syncs the .venv with uv.lock first, so a dependency added upstream is in the exe; --inexact: the
        # shared ZZZ venv also carries the other repos installed editable
        synced = subprocess.run([sys.executable, "-m", "uv", "sync", "--inexact"], check=False, cwd=ROOT)
        if synced.returncode != 0:
            raise SystemExit(synced.returncode)
        raise SystemExit(subprocess.run([str(VENV_PYTHON), str(Path(__file__).resolve()), *sys.argv[1:]],
                                        check=False, cwd=ROOT).returncode)
    from automaton_commons.tools.Compiler import Main

    # the compiler builds the game in the current folder
    os.chdir(ROOT)
    raise SystemExit(Main())
