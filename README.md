# Fishing Tales

Cozy 2D pixel-art fishing game made with Python + Pygame (1280x720, 60 FPS).

## Play from source
    pip install -r requirements.txt
    python main.py

## Build the Windows EXE (run on Windows 10/11)
Double-click `build.bat` (or run `pyinstaller --noconfirm FishingTales.spec`).
Result: `dist\FishingTales.exe` - standalone, bundles all assets, no Python needed.
Saves go to `%APPDATA%\FishingTales\save.json` (with automatic backup + corruption recovery).

## Build Setup EXE installer (Windows 10/11)
Like QUADREST, this project includes an NSIS installer script.

1. Install Python 3.10+ and [NSIS 3](https://nsis.sourceforge.io/).
2. Run `build_installer.bat` (it builds the game EXE, then creates the Setup EXE).
3. Output: `dist\FishingTales-Setup-1.0.0.exe`

Manual NSIS command (after `dist\FishingTales.exe` exists):
```bat
makensis /DVERSION=1.0.0 /DEXE=dist\FishingTales.exe /DOUTFILE=dist\FishingTales-Setup-1.0.0.exe installer\fishingtales.nsi
```

The installer creates Start Menu/Desktop shortcuts and an uninstaller. Saves in `%APPDATA%\FishingTales` are kept unless you choose to remove them during uninstall.

## Controls
SPACE cast / hook the fish / hold to reel | A aquarium | K bait workshop | T tournament | F12 photo | I inventory | S shop | C fish collection | M map | B change bait | P progress | Q quests | H/F1 how to play | ESC pause | F11 fullscreen

## How to play
1. Press SPACE to cast your line.
2. Wait for the `!` bite marker, then press SPACE quickly to hook the fish.
3. Hold SPACE to move the green reel zone onto the fish icon until the reel bar fills. If it empties, the fish escapes.
4. Sell fish in the Inventory, then buy better rods, bait, gear, a boat and bigger storage in the Shop.
5. Level up to unlock Forest River, Mountain Lake, Moonlight Lake and Deep Ocean (Ocean needs a boat).

Tip: You can also open the in-game guide from the main menu or Pause menu (`How to Play`).

## Project layout
`game/` logic (fishing, fish, economy, saves, weather, audio) | `ui/` screens | `assets/` sprites sliced from the supplied sheet by `tools/extract_assets.py` | `tools/` tests (`smoke_test.py`, `logic_test.py`).
Music and sound effects are synthesised in code, so no audio files are required.

## Extra features
- Quest board (Q): 3 rotating quests paid in coins.
- Catch streaks give bonus XP; random treasure chests (coins, bait, jackpots) appear after catches.
- Tournament (T): 3-minute contest vs 3 rivals, entry fee, coin prizes.
- Aquarium (A): keep fish in a tank that earns passive coins; upgradeable.
- Bait Workshop (K): craft bait from spare fish.
- Pets (Shop > Pets, equip in Inventory > Pets): Cat (faster bites), Duck (+10% sell price), Frog (wider reel zone).
- Photo mode (F12 or Pause > Photo): saves a clean screenshot (no HUD) to `%APPDATA%\FishingTales\screenshots`.
