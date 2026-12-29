<p align="center">
  <img src=".github/icon.png" alt="" width="128">
</p>

<h1 align="center">ZZZ-Automaton</h1>

<p align="center">
  <a href="https://github.com/AutomatonWorks/ZZZ-Automaton/releases/latest">
    <img alt="Latest release" src="https://img.shields.io/github/v/release/AutomatonWorks/ZZZ-Automaton?label=%F0%9F%9A%80%20Release">
  </a>
  <a href="https://github.com/AutomatonWorks/ZZZ-Automaton/actions/workflows/release.yml">
    <img alt="Release build" src="https://github.com/AutomatonWorks/ZZZ-Automaton/actions/workflows/release.yml/badge.svg">
  </a>
</p>

- [What it does](#what-it-does)
- [Before you start](#before-you-start)
- [Install](#install)
- [First setup](#first-setup)
- [Updates](#updates)
- [How to use it](#how-to-use-it)
- [Macro explanations](docs/Features.md)
- [Default key reference](docs/Keys.md)
- [Frequently Asked Questions](docs/FAQ.md)
- [For developers](docs/Developers.md)

A helper for Zenless Zone Zero. It opens the game, logs in and does the boring daily stuff for you: errands, mail, Battle Pass, spending your battery, Hollow Zero to farm Z-Merits, Outpost commissions, cleaning the inventory and more.

## What it does

- Opens the game and logs in, on any of your accounts.
- Does the daily errands and claims mail, Battle Pass, Ridu weekly and Notorious Hunt rewards.
- Spends your battery on the stage you pick: Area Patrol, Combat Simulation, Expert Challenge or Notorious Hunt.
- Runs Hollow Zero (Withered Domain) until the weekly cap.
- Does Outpost commissions until the weekly cap.
- Manages the Suibian Temple
- Recycles away junk W-Engines and Drive Discs.
- Shows a small status bar over the game, a report when it finishes, and reminders for double drop events.
- Can be started from your phone or another PC with the Automaton Manager.

## Before you start

**Language:** the game must be in English or German. The automaton reads text on screen, so set **Language** in the settings to the language of your game; other languages break it. Future languages might be added based on popular demand (and if you help translate 😉)

**Resolution supported:**

| Resolution | Shape |
|------------|-------|
| 1920x1080 | 16:9 |
| 2560x1080 | 21:9 |
| 2560x1440 | 16:9 |
| 3440x1440 | 21:9 |
| 1920x1200 | 16:10 |

We developed this using a 3440x1440 screen so there might be problems for other screens. If you find issues or want support for other resolutions, [open an issue](https://github.com/AutomatonWorks/ZZZ-Automaton/issues/new) and we'll help you to the best of our ability!

**Teams:** fights use one of these teams. Save each team you have in the game's Preset Config screen and write its slot number in **Team settings**.

| Team | Characters |
|------|------------|
| Miyabi | Yuzuha, Astra Yao, Miyabi |
| Ye Shunguang | Lucia, Zhao, Ye Shunguang |
| Ye Shunguang 2 | Sunna, Zhao, Ye Shunguang (order changes with Ye Shunguang's mindscape) |
| Remielle | Remielle, Phoenix, Velina |

You don't need all of them, one is enough. The best one and what we use is `Ye Shunguang 2`. `Miyabi` also works pretty good. `Remielle` needs more love.

**You need:** Windows 10 or 11, and run this with administrator rights so the keys get sent to the game.

## Install

1. Go to the [Releases page](https://github.com/AutomatonWorks/ZZZ-Automaton/releases) and download the latest release.
2. I recommend making a new folder and put the exe inside since config files are created.
3. Run and follow the setup wizard.

## First setup

The setup wizard walks you through the following:

1. **Welcome.** If you have a backup from before, you can load it here.
2. **Game.** Click **Browse...** and pick `ZenlessZoneZero.exe`. If you use XXMI for mods, pick the XXMI Launcher too.
3. **Keybinds.** Your in-game keys. If you never changed them in the game, the defaults should be fine.
4. **Accounts.** Add your account: a name, mail, password and server. You can add up to 10.
    - Email and password are entirely optional and only used for the automatic login feature.
    - Nothing is sent outside your network and these credentials are saved encrypted.
    - Server is used just to calculate time.
5. **Teams.** Tick the teams you have and write their Preset Config slot and Minscape level.
6. **Summary.** Click **Finish**. The app restarts and you're ready.

If you close the setup window before finishing, it'll ask again next time.

You can change all of this later from the **Configuration** menu: General settings, Account settings, Team settings and Hotkey settings.

## Updates

When there's a new version, you get a tray notification, and in the launch and macro menus.
Clicking **Update** will download the new version and restart by itself.

## How to use it

### Launch menu

If the game is closed when you open the automaton, the launch menu shows up. Click what you want and it does the rest. You can also pick the account and the team here.

| Button | What happens |
|--------|--------------|
| Open the game | Opens the game and stops at the login screen. |
| Log in | Opens the game, logs in and leaves you in-game. |
| Do dailies | Logs in, does errands, claims mail, Battle Pass and finished Outpost commissions. |
| Do dailies and battery | Logs in, does dailies, then spends all your battery on your saved stage. |
| Do outpost | Logs in and does Outpost commissions. |
| Do HZ Withered Domain | Logs in and does Hollow Zero until the week is done. |
| Do everything | Dailies, battery, Hollow Zero and Outposts, one after the other. |

If the game is already open it goes straight to idling and ready for normal in-game operation.

### Macro menu

Press `Home` in the game (or double click the tray icon next to the clock) to open the macro menu. Every macro is a button there, so you don't need to remember any keys. **HELP** explains each part.

**Individual macros**

| Button | What it does |
|--------|--------------|
| Do Errands | The daily errands and their rewards. |
| Claim Mail | Claims all mail. |
| Claim BP | Claims Battle Pass rewards. |
| Do Temple | Manages the Suibian Temple (only if your errand area is Waifei). |
| Farm Mats | Lets you pick a stage and spends your battery on it. |
| Recycle W-Engines | Recycles junk W-Engines. |
| Dismantle Discs | Dismantles junk Drive Discs. |
| Do Hollow Zero | Does Hollow Zero. |
| Do Outposts | Does Outpost commissions. |
| Enter VR Training | Opens VR Training with your default team ready. |

**Combination macros**

| Button | What it does |
|--------|--------------|
| Do dailies | Errands, mail, Battle Pass and the rewards of finished Outpost commissions. |
| Do dailies and battery | Errands, mail, spending battery on the stage you pick, Ridu weekly, Battle Pass and the rewards of finished Outpost commissions. |
| Do everything | The one above, then Hollow Zero and Outposts. |
| Clean Inventory | Recycles W-Engines and dismantles Discs. |

**Combat team.** These simply activates that team combat loop. In my experience, these are rarely used.

At the top you can see your saved stage and the default team it uses. If **Skip stage picker** is on for the account, the combination macros use the saved stage and don't ask.

### Key hints / Quality of Life improvements

Many menus of the game only really have mouse controls and it gets tiresome fast. The automaton shows keyboard hints on the buttons and lets you press them instead: the Bag (W-Engines, Drive Discs, Materials, Key Items), the Compendium, the agent list and the agent screens, including Drive Disc slots. It's really comfy when building characters.

| Action | Default |
|--------|---------|
| Move through grids and lists | `W` `A` `S` `D` |
| Previous / next (agent, tab) | `Q` / `E` |
| Decrease / increase amounts | `1` / `3` |
| Main, second and third button | `F`, `R`, `T` |

Change them in Hotkey settings, QoL buttons.

### Keys

The main keys are `Tab` + a number for single macros, `F5` for tp Farm Materials, `F7` and `F8` for the dailies, and the numpad to switch accounts. I recommend you rebind them to others you like more and to use the numpad if you have one. The complete key reference is [heres](docs/Keys.md).

Keys only work while the game is active, of course, and closing the game closes the automaton automatically.

More details: [Macro explanations](docs/Features.md) and [keys reference](docs/Keys.md).
