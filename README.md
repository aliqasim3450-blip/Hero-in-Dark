# Hero in Dark

Hero in Dark is a small dungeon adventure game I made using Python and Pygame.

In this game, you control a hero and explore dark dungeons. You need to collect coins, find keys, avoid traps and reach the exit. Be careful because you have limited lives and energy!

## The idea

The dungeon is dark. You can only see a circle of light around you, and that light is your torch. The torch burns down over time, so you cannot wander forever. Every level you must find a key hidden somewhere in the maze, then reach the exit door. The deeper you go, the bigger the maps and the more monsters and traps you meet. At the bottom waits the Dark Lord, and the treasure he guards.

## How to Play

- Collect coins to increase your score.
- Find the key to unlock the exit.
- Avoid traps.
- Reach the exit to complete the level.
- Try to survive with your remaining lives.

## Controls

- **W** – Move Up
- **A** – Move Left
- **S** – Move Down
- **D** – Move Right
- **SPACE** or **J** – Attack monsters
- **ESC** – Pause

## Install and Run

You need **Python 3.10 or newer** and **Pygame 2**.

1. Clone or download this repository.
2. Open the project folder in a terminal.
3. Install Pygame:

```bash
pip install pygame
```

4. Start the game:

```bash
python hero_in_dark.py
```

Run the command from the project folder because the game loads images from the `assets` folder.

Have fun playing!

## The levels

| Level | Name | Map size (tiles) |
| --- | --- | --- |
| 1 | Andheri Kothri | 28 x 20 |
| 2 | Toota Hua Raasta | 32 x 22 |
| 3 | Chamakdar Gufa | 36 x 26 |
| 4 | Zehreeli Surang | 40 x 28 |
| 5 | Bhootiya Galiyara | 44 x 30 |
| 6 | Raja Ka Kaidkhana | 48 x 34 |
| 7 | Dark Lord Ka Darbar | 52 x 36 |

Each level also has more rooms, coins and traps than the last one. Level 1 has about 5 rooms, 13 coins and 5 traps. Level 6 has about 9 rooms, 35 coins and 15 traps (the exact numbers change a little with every random map).

## How the random maps work (and why every level can be finished)

Each map is generated like this:

1. Start with a grid full of walls.
2. Place rooms at random spots (without overlapping). In level 7 the big boss room is placed first.
3. Connect every new room to its nearest earlier room with a corridor that is **2 tiles wide**, plus two extra loops so you can go around.
4. Pick the start room and put the exit in the room that is **farthest** from it. Hide the key in a different room.
5. Scatter coins, torches, hearts, traps and monsters over the rooms, away from the start.

Every corridor joins two rooms, so the whole map is one connected piece. Spike traps are timed (they are not walls) and only sit inside rooms, so they can never block the way. Monsters only patrol inside their room.

The generator checks this by itself. After it builds a map, it walks from the start tile to every room, the key and the exit (or the boss room in level 7). If anything cannot be reached, the map is thrown away and a new one is built (up to 80 tries). So no level can be a dead end.

To test the gameplay without the menu, run `python dungeon.py` from the project folder.

### Make a Windows .exe

```
pip install pyinstaller
pyinstaller --onefile --windowed --name HeroInDark --add-data "assets;assets" hero_in_dark.py
```

The exe appears in the `dist` folder. The `--add-data` part packs the artwork inside it.

## Project structure

```
hero_in_dark.py   main file: loading screen, menu, settings, shop, stats
menu_ui.py        the main menu (wooden buttons, torch glow, embers)
dungeon.py        the real game: map generator, hero, monsters, traps, torch, HUD
boss.py           the Dark Lord boss and the loot chest
assets/
  menu/           main_menu_clean.png
  player/         frame_01.png ... frame_16.png
  torch/          torch_frame_01.png ... torch_frame_04.png
  boss/           boss walking and attack images
  (optional)      tiles, items, door, monster, sounds
```

## Art and sound files

The game uses these files if they exist and falls back to simple drawn shapes if they do not.

| Folder | File names |
| --- | --- |
| `assets/player/` | `frame_01.png` to `frame_16.png`. Four directions with four frames each: down, up, left, right (in that order). Drawn at 72x48. |
| `assets/torch/` | `torch_frame_01.png` to `torch_frame_04.png`. Drawn at 34x34. These are the torch pickups. |
| `assets/boss/` | `walk_down_1.png` to `walk_down_4.png`, and the same for `up`, `left`, `right`. Attack: `attack_down_1.png` to `attack_down_3.png`, and the same for `up`, `left`, `right`. |
| `assets/monster/` | Optional. Same names as the boss walking images: `walk_down_1.png` and so on. |
| `assets/tiles/` | Optional: `wall.png`, `floor.png` (48x48). |
| `assets/items/` | Optional: `coin_1.png` to `coin_4.png`, `key.png`, `orb.png`, `heart.png`, `chest.png`. |
| `assets/door/` | Optional: `exit_closed.png`, `exit_open.png`. |
| `assets/sounds/` | Optional: `coin`, `hurt`, `attack`, `key`, `orb`, `heart`, `win` as `.wav`, `.ogg` or `.mp3`. |

**About the art:** the main menu artwork (`assets/menu/main_menu_clean.png`) is AI generated. The buttons on top of it are drawn by code in `menu_ui.py`.

## Things you can tweak

Near the top of `dungeon.py`, the `LEVELS` table holds the name, map size, room count, room size, colours and tip of every level. `TORCH_DRAIN` and `ORB_REFILL` set how fast the torch burns and how much a torch pickup refills. In `boss.py` you can change the boss speed, health, damage and how far he sees you. `run_game()` also takes `max_health`, `attack_damage` and `torch_bonus`, which is how the shop upgrades will plug in.

## Known limits and ideas for later

- The Shop is still a placeholder. The plan is to spend coins on more hearts, a stronger sword and a brighter torch.
- Progress and best score are only kept while the game is open. A save file would fix that.
- Monsters only patrol. Chasing monsters, ranged enemies and more boss moves would make later levels harder.
- Tiles, coins and monsters use drawn shapes until proper artwork is added.

### AI Usage & Development Transparency

Hero in Dark was built with the help of AI (Claude), and I want to be open about it.

**What I did**
- I came up with the game and designed it: a dark dungeon, a torch that burns down, 7 levels that get bigger, patrolling monsters, the Dark Lord boss fight and the loot chest ending.
- I decided how the game should behave (health hearts, attack, boss health bar, random maps with different sizes) and kept changing it until it played the way I wanted.
- I made and collected the art (player, torch, boss) and put the assets together.
- I tested the game, found problems (like the level with no path) and had them fixed.
- I built the Windows exe with PyInstaller.

**Where AI was used**
- `dungeon.py`, `menu_ui.py` and `boss.py` were written with AI (Claude), from my design and requirements.
- The main menu artwork (`assets/menu/main_menu_clean.png`) is AI generated.

# How the Code Works

The game is split into a few files so each one has a single job. This is a short tour of `dungeon.py`, then `boss.py`, `menu_ui.py` and `hero_in_dark.py`.

## dungeon.py

### 1. Settings and the LEVELS table

- `TILE = 48`: every block of the map is 48 pixels.
- `TORCH_DRAIN = 1.8 / FPS`: the torch loses 1.8 energy per second, so a full 100 lasts about 55 seconds.
- `LEVELS`: one table with everything about a level: name, map size, number of rooms, room size, floor and wall colours and the tip shown on the intro card. Changing a value here changes the game, no other code needs to change.

### 2. Helper functions

- `shade()` makes a colour lighter or darker.
- `tile_center()` turns a tile number into the pixel at the middle of that tile.
- `load_image()` loads a picture and returns `None` if the file is missing, so a missing image never crashes the game.
- `font_for()` keeps fonts in a cache, and `write()` draws text with a small black shadow so it is easy to read.
- `SoundBank` loads a sound from `assets/sounds/` the first time it is played and remembers it. If there is no file, nothing plays.

### 3. Assets

The `Assets` class loads every image once when the game starts: tiles, coins, key, hearts, door, the 16 player frames, the torch frames and the monster frames. A missing image stays empty (`None` or `[]`), and the drawing code then draws a simple shape instead.

### 4. Making a level

Each level is a grid: `1` is a wall and `0` is floor. `build_layout()` makes one like this:

1. Start with a grid full of walls. In level 7 the big boss room is placed first.
2. `try_room()` drops rooms at random places, and `too_close()` rejects a room that would touch another one.
3. `carve_room()` turns the room area into floor.
4. `carve_path()` joins each new room to the nearest earlier room with a corridor 2 tiles wide. Two extra corridors make loops.
5. `distances_from()` walks the map from the start tile. If any room cannot be reached, the map is thrown away.
6. The exit goes in the room farthest from the start and the key goes in some other room. In level 7 the start room is the one farthest from the boss, and there is no exit, only the boss and the chest.
7. A set called `used` remembers which tiles already have something on them (and the area around the start), so coins, traps, orbs, hearts and monsters never share a tile.

`make_layout()` tries up to 80 times. Because every map is checked this way, a level with no path (like the old level 4) cannot happen.

### 5. The map picture

`paint_map()` draws the whole level once onto one big surface. While playing, only the part around the camera is copied to the screen. Walls that are deep inside solid rock and never visible are skipped.

### 6. Game objects

- `Pickup`: coin, key, torch orb or heart. They bob up and down using `math.sin()`.
- `Spikes`: a timer runs from 0 to 129 and starts again. Below 65 the spikes are down, from 65 to 84 they are small and red (warning), from 85 they are up and hurt.
- `Monster`: walks back and forth between two points inside its room. `hit()` returns `True` when its health reaches zero.
- `Hero`: a 26x26 collision box (the picture is bigger). `hurt_timer = 90` gives about 1.5 seconds of safety after a hit. `attack_area()` gives the rectangle in front of the hero where the sword hits, and `already_hit` makes sure one swing hits each enemy only once.

### 7. LevelRun (playing one level)

- `blocked()` checks if a box touches a wall tile, and `move_hero()` moves one pixel at a time so the hero stops right next to a wall.
- `update()` runs these steps every frame: read keys and move, count down timers, update the minimap, spikes, monsters, boss, pick up items, burn the torch, check the exit, check if the hero is dead. It returns `"complete"`, `"won"`, `"dead"` or `None`.
- When the torch reaches zero the hero loses one life and the torch refills.

### 8. Darkness and torch

A black surface with alpha 225 covers the screen. A soft round mask is subtracted from it around the hero (`BLEND_RGBA_SUB`), which makes the light. The radius follows the torch energy, so the light shrinks as the torch burns. Masks are cached in `light_masks`, and the key and orbs punch small holes of their own so they can be seen from far away.

### 9. Camera and drawing order

The camera follows the hero but never goes outside the map (`min()` and `max()`). Drawing order: map, spikes, exit, pickups, chest, monsters, boss, hero, darkness, red hit flash, HUD. The darkness comes before the HUD so the hearts and bars always stay clear.

### 10. Loops and screens

- `LevelRun.play()` is the loop of one level (SPACE/J/Z attack, ESC pause).
- `pause_screen()` and `show_card()` are the pause screen and the title cards.
- `run_game()` goes from level 1 to 7, handles game over (R retries the level), and returns a dictionary with the result, level, coins, kills, deaths and score.

## boss.py

`Boss` is a small state machine: `patrol` (walk between points), `chase` (hero is within 350 pixels) and `attack` (hero is within 90 pixels). The sword hit lands once, when the attack animation reaches its second frame, then there is a cooldown. Movement is done on the x axis and then the y axis so the boss slides along walls. `LootChest` appears where the boss falls, and touching it wins the game.

## menu_ui.py and hero_in_dark.py

`menu_ui.py` draws the wooden buttons by code on top of the menu picture. A button's `glow` and `push` values move smoothly toward their target every frame, which gives the hover and press animation. `MainMenu.handle_event()` returns the name of the button that was clicked (or chosen with W/S and ENTER). `hero_in_dark.py` is the main loop: loading screen, menu, settings, shop and stats pages, and it calls `run_game()` when Start is pressed.

## Credits

Made by Abdulla with Python and Pygame. Most of the code was written with AI (Claude), see the AI Usage section above.
