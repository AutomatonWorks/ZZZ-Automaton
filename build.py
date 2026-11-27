"""Builds the game into one Windows exe: python build.py [--console] [--no-admin] (the VS Code extension's Compile).

Any Python can start it: it re-runs itself inside the project's .venv, where automaton_commons.tools.Compiler and
PyInstaller live. The exe lands in .compiled/.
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
        if not VENV_PYTHON.is_file():
            raise SystemExit(f"{VENV_PYTHON} not found: create the .venv first (python -m uv sync)")
        raise SystemExit(subprocess.run([str(VENV_PYTHON), str(Path(__file__).resolve()), *sys.argv[1:]],
                                        check=False, cwd=ROOT).returncode)
    from automaton_commons.tools.Compiler import Main

    # the compiler builds the game in the current folder
    os.chdir(ROOT)
    raise SystemExit(Main())
