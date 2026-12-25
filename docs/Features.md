# Macro explanations

[Back to the main page](../README.md)

| Type | Macros |
|------|--------|
| Dailies | [Daily errands](#daily-errands) - [Battle Pass and mail](#battle-pass-and-mail) - [Temple](#temple) |
| Combat | [Spending battery (Farm Mats)](#spending-battery-farm-mats) - [Hollow Zero](#hollow-zero) - [Outposts](#outposts) - [VR Training](#vr-training) |
| Inventory and accounts | [Inventory](#inventory) - [Accounts](#accounts) - [Daily and weekly limits](#daily-and-weekly-limits) |
| While playing | [Status bar and helper keys](#status-bar-and-helper-keys) - [Event reminders](#event-reminders) - [End report](#end-report) |
| Setup and extras | [Game start options and mods](#game-start-options-and-mods) - [Backups](#backups) - [Automaton Manager](#automaton-manager) |

## Daily errands

**Do Errands** (Default `Tab` + `1`). Errands are configured in the **Dailies area** in Account settings and can be set per account:

| Area | Errands |
|------|---------|
| 6th Street | Coffee, Howl check-in, video store |
| Waifei Peninsula | Coffee, A-Shuo divination, video store, plus a Temple crafting order when **Auto Temple administration** is on |
| Roscaelifer | Coffee, Mr Roar scratch card, video store |

- **Coffee:** Espresso (60 battery) or Special (80), set per account.
- **Video store:** the promoter is picked by grid position (column and row in Account settings) so you can chose what chips you want. 16:9 screens show columns 1 to 6, ultrawide 1 to 8 and there are always 3 rows.

    Remember than S-rank promoters pay out more chips than A-rank.
- **Rewards:** once the errands are done it collects the daily activity reward, the Ridu weekly and, if there are any: the weekly endgame rewards and the Notorious Hunt rewards.

## Battle Pass and mail

- **Claim BP** (Default `Tab` + `2`) collects every finished Battle Pass mission and the level rewards they unlock.
- **Claim Mail** (Default `Tab` + `3`) collects every attachment in the mailbox.

Both are part of **Do dailies** (Default `F7`).

## Spending battery (Farm Materials)

**Farm Mats** (Default `F5`) reads your current battery, opens the stage picker and runs the fights back to back until the battery is spent.

| Stage | Cost and notes |
|-------|----------------|
| Area Patrol | 60 battery per run and always uses the Special coffee. |
| Combat Simulation | Basic Material, Agent Promotion, W-Engine Modification and Agent Skill. 20 per card, 1 to 5 cards per run. |
| Expert Challenge | 40 battery per run. Burnout stages are listed first. |
| Notorious Hunt | Choose between 1 to 9 runs. It'll use battery and do Pursuit of the Depths if the free attempts were used!|

In the picker:

- **Optimize runs** splits your battery into the combination of runs and cards that takes the least time.
- **Coffee** Let's you pick which coffee you want to use.
- **Double drop events** Advanced Bounty is flagged on the stages it boost and the badge disappears once you've used the bonus that day.
- **Battery refill** plans the usage of Backup Battery Charges and Ether Batteries before you use a big amount of battery that would require refills.

    It only triggers after inputing a number bigger than 240. Relax! Even if you wanted to, polychromes are never spent.
- **Team** can be set per stage, so each stage can use the team that clears it best.
- **Training target:** if one is set, it is cleared before the fights so the stage list keeps its normal order, and set again afterwards.

There's a mechanism that retries / rewinds battles several times until it gives up after failing 3 times. In those cases either something broke with the macro or your team is weak.

## Hollow Zero

**Do Hollow Zero** (No default key) farms the Withered Domain for Z-Merits: it enters Zone 1 on 2500 points, solves the TV maze until it claims Z-merits two times (30 + 120), then leaves and starts again until the weekly reward cap is reached. Reaching the cap locks this macro so it cannot run until the weekly reset, since there's no point running this after said cap is reached...

- Zone 1 on 2500 must be cleared by you once, otherwise the stage can't be selected.
- Select only one agent in the Withered Domain squad, in the Leader slot, one that is enabled in Account settings -> Hollow Zero and Outposts -> Hollow Zero agents. With more than one, with an agent that isn't enabled, or with it in another slot, the macro tells you and waits up to 5 minutes for you to change it; go back to the city to skip Hollow Zero. The ones known to do it alone are enabled by default.
- The **Playback speed** key in Game keys must match the game's, because the bot turns accelerated playback off to read the maze reliably.
- A failed run stops the macro and the report says which run it was. You might want to open an issue with logs attached if that happens.

## Outposts

**Do Outposts** (Default `Tab` + `7`) filters the Intel Board to Notorious Hunt and Expert Challenge commissions and completes battles until the cap is reached. It stops when the board is empty, a limit is hit, or the team dies four times on the same commission.

Rewards of finished commissions still waiting in the Intel Board's **Manage** screen are collected before the first battle, after each one and before leaving. **Do dailies** collects them too.

Options in Account settings -> Hollow Zero and Outposts:

| Option | What it does |
|--------|--------------|
| Lock Outposts at weekly cap | Stops at 1000 weekly points and locks Outposts until the weekly reset. While it's on, the two options below are ignored. |
| Outposts per run | Maximum commissions per run, 50 by default. `0` means no limit. Use this if you want to help people clear their commissions. :) |
| After Outposts | `Nothing`, `Sleep the PC`, `Shut down the PC`, `Minimize the game` or `Close the game`. |

## Temple

**Do Temple** (No default key) collects the Suibian Temple revenue and starts the next management cycle. It ONLY works once automatic temple administration has been unlocked AND your character progression is still in the Waifei Peninsula... a rare situation after 3.0 released. In other words this is basically a dead macro.

It locks itself for 20 hours after each run so it isn't repeated before the cycle is worth collecting.

## VR Training

**Enter VR Training** (No default key) opens Free Training from the Compendium, deploys your preset team and sets up the training options.

While inside, the contextual key (Default side mouse button 1) resets your team's resources so you can keep practicing rotations.

## Inventory

- **Recycle W-Engines** and **Dismantle Discs** (No default keys) use the Bag's Quick Select to scrap B-rank W-Engines and A-rank or lower Drive Discs. Locked items are never touched.
- **Clean Inventory** (Default `Tab` + `4`) runs both. The key is contextual: with the Bag open it cleans the tab you're looking at.

## Accounts

- You can set up to 10 accounts, each with its own server, dailies area, coffee, promoter, teams, Outpost options and locks.
- **Switch account:** **Exit game** (Default `Tab` + `5`) logs out to the login screen and once the email + password prompt is visible, Use the key bound to the account (Default `numpad+0~9` with NumLock off) to log into that account. TODO: Do a proper GUI menu, probably?
- **Relog** (Default `Tab` + `6`) logs the current account out and back in. Useful to refresh your profile if using a disc optimizer.
- **Puzzle, EULA and terms:** when one of these appear the overlay asks you to resolve them. The login waits up to 30 minutes and, if you resolve the captha and EULA prompts in time, it continues by itself.
- Mail and password are stored encrypted on your PC and only used to log in.
- The server sets the account's reset time, which is what the daily and weekly locks follow.

## Event reminders

Double drop events (Advanced Bounty, Data Bounty) and upcoming patches come from a calendar we publish from the official announcements.

That calendar is downloaded when the automaton starts. The reminder shows before the stage picker and when a saved-stage launch starts. Turn it off in General settings -> Automaton tab.

## Daily and weekly limits

Progress is tracked per account, so nothing is done twice. Resets follow the account's defined server.

| Lock | Resets |
|------|--------|
| Dailies | Daily |
| Ridu weekly | Daily |
| Suibian Temple | 20 hours after the last run |
| Hollow Zero | Weekly |
| Outposts | Weekly |

The **Locks** menu shows every lock with its state, why it was set and when it releases. From there you can lock or release one, mark it as ignored (never blocks), see its history, or release everything for the active account.

## Status bar and helper keys

- **Status bar** over the top of the game: current macro, step and timer, account and server, resolution, XXMI mods state, mute state and the main control keys. Folding it (Default `End`) leaves a small pill, hiding it (Default `Shift` + `F10`) removes it.
- **Darken screen** (Default `Shift` + `F11`): blacks out the game's monitor except for the mouse and the status overlay. Perfec for overnight runs and OLED users!
- **Mute game** (Default `Alt` + `M`): toggles the the game's audio on or off in the Windows volume mixer.
- **Boss key** (No default key): minimizes the game and closes the automaton.
- **Hold click** (Default side mouse button 2): spams left click while held, for dialogue and auto attacking in combat.
- **Back** (Default right click): goes back one screen outside of combat. Toggled with its own key (Default `Alt` + `Up`), and the status bar shows whether it's on. I picked the memory muscle from playing Endfield and I ported that to my Autos.
- **Contextual key** (Default side mouse button 1): in combat it starts combat with your default team, in VR Training it resets resources, **anywhere else it skips the current dialogue line**.
- **Pause** (Default `Pause`) freezes the running macro and the hotkeys.
- **Reset** (Default `Insert`) stops every macro at once without closing the automaton.
- **Kill** (Default `Delete`) closes it.

If the game switches to an unsupported resolution mid-run, the automaton pauses and shows it on the status bar until you switch back.

## Game start options and mods

In General settings, Game & launch:

- **Launch resolution, display and borderless window:** the game is started with these, so it always opens the way the automaton expects.
- **DirectX 12** launch flag.
- **XXMI:** with the XXMI Launcher set and **Launch with mods** ticked, the game starts through XXMI. Mods are turned off while a macro runs (they can change what the automaton reads on screen) and back on afterwards, unless they were already off. The toggle key is in Game keys and must be one the game doesn't use. XXMI uses `F6` by default.

## End report

When a macro finishes, a report lists every step with its result: done, locked (already done), skipped (nothing to do) or failed, plus any errors. Turn it off with **Show report after macros** in General settings, Automaton tab.

## Backups

Settings, accounts and progress are backed up automatically every day, keeping the last 7. The **Data** menu makes a backup on demand or restores one; the first-run setup can also import a backup.

## Automaton Manager

The [Automaton Manager](https://github.com/AutomatonWorks/Manager) runs the automaton from your phone or another PC: start any launch option or macro even with the game closed, queue runs across games and accounts, pick the stage for battery runs, and see each run's result when it ends. It reads the locks, so it warns you before starting something already done (and lets you run it anyway). Nothing to set up on this side; it uses the same settings, accounts and locks as a run you start yourself.
