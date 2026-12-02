# Hero in Dark

A 2D dungeon-adventure game made with **Python and Pygame**. You are a lone hero in a pitch-black dungeon with only a torch for company. Find the key, dodge the spike traps, fight the monsters, keep your torch alive, and survive seven levels to face the **Dark Lord** and win his treasure chest.

## The idea

The dungeon is dark. You can only see a circle of light around you, and that light is your torch. The torch burns down over time, so you cannot wander forever. Every level you must find a key hidden somewhere in the maze, then reach the exit door. The deeper you go, the bigger the maps and the more monsters and traps you meet. At the bottom waits the Dark Lord, and the treasure he guards.

## Features

- **7 levels**, each with its own name and colour theme (stone, blue cave, green tunnel, red halls, purple throne room).
- **Random maps every time you play.** Maps get bigger as you go, from 28x20 tiles in level 1 to 52x36 tiles in level 7. The camera follows the hero.
- **Torch darkness.** You only see near you. The light shrinks as the torch burns out and grows back when you pick up a torch.
- **Patrolling monsters** with walking animation. They walk back and forth inside their room.
- **Sword attack** with a short cooldown. Monsters fall after two hits.
- **Timed spike traps** that show a red warning before the spikes pop up.
- **Health hearts, torch bar, score, key indicator and a minimap** on the screen.
- **Boss fight** in level 7: the Dark Lord patrols, chases you, attacks, and has his own health bar.
- **Loot chest** drops when the boss dies. Touch it to win.
- **Main menu** with loading screen, Settings (sound on/off), Shop (coming soon) and Stats (your last game and your best score).
- **Pause menu**, game-over screen with instant retry, level-complete and win screens.
- Works with or without art files. If an image is missing, the game draws a simple shape instead, so it never crashes because of a missing picture.

## How to play

| Key | What it does |
| --- | --- |
| `W` `A` `S` `D` or arrow keys | Move |
| `SPACE` (or `J`, `Z`) | Sword attack |
| `ESC` or `P` | Pause (then `ESC`/`ENTER` to continue, `M` for the main menu) |
| Mouse, or `W`/`S` + `ENTER` | Choose buttons in the menu |

### Goal of each level

1. Explore the dungeon and **find the key** (the HUD shows `Key: NO` until you pick it up).
2. Walk to the **exit door**. It stays locked until you have the key.
3. Stay alive. Finishing a level gives you **one extra heart** (up to the maximum of 5).

### Level 7: the Dark Lord

Level 7 has no key and no exit. A big throne room holds the Dark Lord. Beat him and a **loot chest** appears where he fell. Touch the chest to win the game.

- The boss has 150 health and your sword does 12 damage per hit, so you need about 13 hits.
- He walks a patrol route. When you come within about 350 pixels he starts chasing you. When you get close he plays an attack animation and the hit lands in the middle of it.
- You are faster than him. Hit, step back, and hit again.
- The level has extra hearts and torches. Use them.

## Game rules

**Health.** You start with 5 hearts. After you get hurt you are protected for about 1.5 seconds and the hero blinks. At 0 hearts the game is over, and you can press `R` to retry the same level.

**What hurts you**

- Touching a patrolling monster: 1 heart.
- Standing on spikes while they are up: 1 heart. Spikes cycle about every 2 seconds, show red warning spikes first, and then pop up.
- The Dark Lord's attack: 1 heart.
- Your torch running out of energy: 1 heart, then the torch is refilled.

**The torch.** The torch bar goes down by about 1.8 per second (a full bar lasts about 55 seconds). Each torch pickup gives 50 energy back. The lower the torch, the smaller your circle of light. Torches and the key glow a little, so you can spot them from far away.

**Pickups**

| Item | Effect | Score |
| --- | --- | --- |
| Small coin | Coin counter +1 | 10 |
| Medium coin | Coin counter +2 | 20 |
| Large gold coin | Coin counter +5 | 50 |
| Key | Opens the exit door | 25 |
| Torch | Refills 50 torch energy | 15 |
| Heart | +1 heart (only if you are hurt) | - |
| Monster defeated | Sometimes drops a coin | 20 |
| Level completed | +1 heart | 50 |
| Dark Lord defeated | Chest appears | 300 |
| Win the game | Bonus for hearts left | 50 per heart |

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

You can check this yourself.  generates 200 random maps for every level and verifies that the key, the exit (or the boss room in level 7) and every room can be reached from the start:

```

```

## Install and run

You need **Python 3.10 or newer** and **Pygame 2**.

```
pip install pygame
python hero_in_dark.py
```

Run the game from the project folder, because it loads images from the `assets` folder next to it.

To test the gameplay without the menu you can also run `python dungeon.py`.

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
test_levels.py    checks that every generated level can be finished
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

## Things you can tweak

Near the top of `dungeon.py` you can change the map sizes, the number of rooms per level, the torch drain speed and how much a torch refills. In `boss.py` you can change the boss speed, health, damage and how far he sees you. `run_game()` also takes `max_health`, `attack_damage` and `torch_bonus`, which is how the shop upgrades will plug in.

## Known limits and ideas for later

- The Shop is still a placeholder. The plan is to spend coins on more hearts, a stronger sword and a brighter torch.
- Progress and best score are only kept while the game is open. A save file would fix that.
- Monsters only patrol. Chasing monsters, ranged enemies and more boss moves would make later levels harder.
- Tiles, coins and monsters use drawn shapes until proper artwork is added.

## Credits

Made by Abdulla with Python and Pygame.
