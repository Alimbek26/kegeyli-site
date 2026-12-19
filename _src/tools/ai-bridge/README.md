# AI check bridge (qb_bridge.py)

Lets a school computer with [Ollama](https://ollama.com) solve question-bank questions for the AI check
(portal → Question bank → "JI tekseriwi"). The answer keys never reach the computer; the database compares.
Everything after the setup is controlled from the portal: pause, number of questions at once, working hours,
install or remove a model, restart. No questions, keys or passwords are in this folder.

## Setting up a computer (once, about 10 minutes)
1. Install **Ollama** (ollama.com) and **Python 3** (python.org; on Windows tick "Add python.exe to PATH").
2. Install a model, e.g. in a terminal: `ollama pull qwen3.5:9b` (or later from the portal).
3. Download this folder (`qb_bridge.py` and the installer for your system) into a folder of its own.
4. Portal → Question bank → AI check → **Add a computer** → give it a short name (e.g. `school-pc`) → you get a code.
5. In that folder: `python3 qb_bridge.py --setup CODE` (Windows: `python qb_bridge.py --setup CODE`). The code works once, for 30 minutes.
6. Start by itself at every login: Mac `sh install-mac.sh`, Windows `install-windows.bat`. Then quit and reopen Ollama once.
7. The computer shows as "working" in the portal within a minute.

## Updating
- From version 2.4: portal → AI check → the computer's card shows "New bridge … available" → Update. The computer checks the
  file's fingerprint before installing it, keeps the old file as `qb_bridge.py.bak` and restarts by itself.
- Older versions: download the new `qb_bridge.py` into the folder once (or on a Mac run `sh install-mac.sh` again after downloading).

## Working at night
- Set working hours in the portal (e.g. `18-07`); outside them it takes no new work.
- Windows: Settings → System → Power: sleep "Never" when plugged in. Most PCs can also switch themselves on at a set
  time: BIOS/UEFI → "Power On by RTC" / "Resume by alarm" (the name depends on the maker). Mac:
  `sudo pmset repeat wakeorpoweron MTWRFSU 18:00:00`.

## Files
- `bridge_config.json`: this computer's password. Keep it private; if it is lost or copied, switch the computer off in
  the portal and add it again.
- `bridge.log`: what it did. `inbox/`, `outbox/`: jobs waiting while there is no internet.
- `test_bridge.py`: test with a pretend portal and Ollama (`python3 _src/tools/ai-bridge/test_bridge.py`).
