# Hero in Dark

Hero in Dark is a dungeon adventure game made with Python and Pygame. You explore dark levels, collect coins, find keys, avoid traps and fight monsters. The torch is your light, but its energy runs out while you play.

## How to Play

- Collect coins to increase your score.
- Find the key to unlock the exit.
- Avoid traps and monsters.
- Reach the exit to move to the next level.
- In the final level, fight the Dark Lord and reach the treasure chest.

## Controls

- **W** – Move up
- **A** – Move left
- **S** – Move down
- **D** – Move right
- **SPACE** or **J** – Attack
- **ESC** – Pause

## Install and Run

You need **Python 3.10 or newer** and **Pygame 2**.

1. Download or clone this repository.
2. Open the project folder in a terminal.
3. Install Pygame:

```bash
pip install pygame
```

4. Run the game:

```bash
python hero_in_dark.py
```

Run the command from the project folder so the game can find the `assets` folder.

## Levels

| Level | Name | Map size (tiles) |
| --- | --- | --- |
| 1 | Andheri Kothri | 28 x 20 |
| 2 | Toota Hua Raasta | 32 x 22 |
| 3 | Chamakdar Gufa | 36 x 26 |
| 4 | Zehreeli Surang | 40 x 28 |
| 5 | Bhootiya Galiyara | 44 x 30 |
| 6 | Raja Ka Kaidkhana | 48 x 34 |
| 7 | Dark Lord Ka Darbar | 52 x 36 |

The maps are generated randomly, so rooms and item positions can change between runs. The game checks that the important areas, key and exit (or final boss room) can be reached before using a generated map.

## Project Files

```text
hero_in_dark.py   Starts the game and handles the main menu and other screens
menu_ui.py        Menu buttons and menu interactions
dungeon.py        Dungeon levels, map generation and normal gameplay
boss.py           Dark Lord boss fight and loot chest
assets/           Images and other game assets
```

## Art Assets

The game loads artwork from the `assets` folder. Some image files are optional; where an image is missing, the game can use simple drawn shapes instead.

- `assets/menu/main_menu_clean.png` – Main menu background
- `assets/player/` – Player animation frames
- `assets/torch/` – Torch pickup frames
- `assets/boss/` – Boss walking and attack frames
- `assets/monster/` – Optional monster frames
- `assets/tiles/` – Optional wall and floor images
- `assets/items/` – Optional coin, key, orb, heart and chest images
- `assets/door/` – Optional exit door images
- `assets/sounds/` – Optional sound effects

**AI-made artwork:** The main menu background image (`assets/menu/main_menu_clean.png`) was generated with AI. The menu buttons are drawn by the game code.

## Build a Windows EXE

Install PyInstaller and run this command from the project folder:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name HeroInDark --add-data "assets;assets" hero_in_dark.py
```

The EXE will be created in the `dist` folder.

## Development, My Contribution and AI Use

I spent nearly **20 hours** working on Hero in Dark. The game idea, its dark-dungeon theme, gameplay direction, features, controls and level progression came from me. I planned how I wanted the torch, coins, keys, traps, monsters, the Dark Lord fight and the chest ending to work, then worked through the development and testing to bring those ideas into the game.

My contribution included planning the features and level structure, choosing and organizing the game assets, integrating the different parts of the project, testing the gameplay, finding issues and working through fixes, and preparing the Windows build. I also checked that the final boss fight and treasure-chest ending worked in the game.

I used **Claude AI** as a coding assistant. The core implementations in `dungeon.py`, `menu_ui.py` and `boss.py` were AI-written from my design and instructions. I am not claiming that those initial implementations were written by me from scratch. I am now going through these files, learning how their systems work and rebuilding the parts so I can understand and maintain the code myself.

The main menu background image (`assets/menu/main_menu_clean.png`) was generated with AI. The menu buttons are drawn by the game code.

## Current Limitations

- The Shop is still a placeholder.
- Progress and best score are not saved after closing the game.
- Some environment and item artwork may use simple drawn shapes when optional image files are not present.

## Credits

Made by Abdulla using Python and Pygame. AI assistance: Claude.
