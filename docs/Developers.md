# For developers

[Back to the main page](../README.md)

## Prerequisites

- [Python 3.14](https://www.python.org/downloads/) or newer. Tick **Add python.exe to PATH** in the installer.
- [Visual Studio Code](https://code.visualstudio.com/)
- [Git](https://git-scm.com/downloads)

## Setup

We have a script ([Setup-AutomatonWorks.ps1](https://github.com/AutomatonWorks/AutomatonTools/blob/main/Setup-AutomatonWorks.ps1)) that creates a new VSCode workspace, installs the AutomatonTools plugin, clones the repos, sets Python up and leaves everything in a ready state.

Download it, open PowerShell in the folder where you saved it and run:

```
powershell -ExecutionPolicy Bypass -File Setup-AutomatonWorks.ps1
```

It asks where to put everything, then opens VS Code when it's done.

## AutomatonTools commands

Open the Command Palette (`Ctrl` + `Shift` + `P`) and type `Automaton:`. Most actions come in three versions:

- **(current file's game)**: uses the game of the file you have open.
- **...**: asks which game.
- **ZZZ, GI, HSR...**: one command per game, for example `Run ZZZ`.

| Command | What it does |
|---------|--------------|
| Run | Starts the automaton from the code and running it again restarts it. |
| Compile | Builds the exe into the `.compiled` folder. If the automaton is running, it closes it first. |
| Compile All | Builds every game at once. Pick which ones with **Choose projects for All**. |
| Fetch and Pull All | Updates every repo that has new commits. Pick which ones with **Choose repos for Fetch and Pull**. |
| Settings | Opens the extension's settings. |

There are also Run and Compile buttons at the top right of any game file, and a Compile button in the bottom bar.

The extension checks for new commits in the background and tells you when a repo has some. It also asks to update itself.

More details in the [AutomatonTools page](https://github.com/AutomatonWorks/AutomatonTools).

## Without the extension

From the game's folder: `python run.py` starts it, `python -m pytest` runs the tests and `python build.py` makes the exe.
