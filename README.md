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

### AI Usage & Development Transparency

I would like to be transparent about the development process of Hero in Dark.

Approximately **70% of the game was developed by me independently**, including the core gameplay, game mechanics, design decisions, asset integration, testing, debugging and many improvements.

I used AI assistance for approximately **30% of the development**, mainly for some complex programming tasks, problem-solving and technical guidance. I also used AI assistance in `boss.py` and limited parts of `dungeon.py` and `menu_ui.py`.

AI was used as a supporting tool during development, while I remained actively involved in building, modifying, testing and improving the project.

I have invested a significant amount of time and effort into Hero in Dark. This project represents my dedication, creativity and commitment to improving my game development skills.

**A Note to the Review Team**

I sincerely request the review team to consider the overall development effort and the work that went into this project. I respect the review guidelines and am always willing to make improvements based on constructive feedback.

Thank you for your time, understanding and continued support.

# How My Game Works – Code Explanation

Maine Hero in Dark ko alag-alag parts mein divide kiya hai, taaki game ka code manage karna aur samajhna easy rahe. Neeche maine explain kiya hai ki game ke different parts kaise kaam karte hain aur maine unhe kis tarah use kiya hai.😵‍💫

## 1. Settings (Starting Constants)

Code ke starting mein kuch values rakhi hain jo poore game mein use hoti hain.

- `TILE = 48`: Iska matlab map ka har ek block 48 pixels ka hai. Maine poora map isi size ke blocks se banaya hai.
- `TORCH_DRAIN = 1.8 / FPS`: Torch ki energy dheere-dheere kam hoti rehti hai. Agar game 60 FPS par chal raha hai, to ek second mein lagbhag 1.8 energy kam hoti hai. Is hisaab se 100 energy around 55 seconds chal sakti hai.
- `LEVEL_SIZES`: Ismein alag-alag levels ke map ka size rakha hai.
- `ROOM_COUNT`: Ismein bataya gaya hai ki kis level mein kitne rooms hone chahiye.
- `THEMES`: Ismein har level ke colours aur theme ki settings rakhi hain................

In sab values ko alag rakhne ka fayda ye hai ki mujhe baar-baar poore code mein changes nahi karne padte. Ek jagah value change karne se uska effect game mein aa jata hai........

## 2. Helper Functions

Maine kuch chhote functions banaye hain jo game ke different parts mein baar-baar kaam aate hain.

- `shade()`: Iska use kisi colour ko halka ya dark karne ke liye hota hai. Isse game ke visuals mein thoda difference la sakte hain.
- `load_image()`: Ye image ko load karta hai.&#x20;
- Agar image file nahi milti, to `None` return karta hai, jisse missing image ki wajah se game crash nahi hota.
-
- `get_font()`: Font ko baar-baar load karne ke bajaye ek baar banakar cache mein rakhta hai. Isse performance better rehti hai.
-
- `draw_text()`: Ye text ko screen par draw karta hai. Pehle text ke peeche thoda black shadow banata hai aur phir original text draw karta hai. Isse text background se clearly alag dikhta hai.
- `play_sound()`: Game ki sound files ko load karta hai aur unhe dictionary mein save rakhta hai. Agar wahi sound dobara chahiye, to use baar-baar load nahi karna padta.

Maine in functions ko alag isliye rakha hai taaki ek hi kaam ke liye har jagah same code likhne ki zaroorat na pade.

## 3. Assets and SpriteSet

Is part mein game ki images aur sprites ko manage kiya gaya hai.

Game mein player, monsters, boss, coins, keys aur doosri cheezon ki images use hoti hain. In images ko load karne ka kaam yahan hota hai.

Agar koi image available nahi hai, to uski jagah `None` milta hai. Uske baad game mein `pygame.draw` ki help se simple shapes banayi ja sakti hain.



Iska fayda ye hai ki agar koi image missing bhi ho, tab bhi game ke baaki parts chal sakte hain.

## 4. Map Generation (Map Banana)

Ye game ke important parts mein se ek hai. Har level ka dungeon map randomly generate hota hai.

Map ek grid ki tarah kaam karta hai:



- `1` ka matlab wall yani deewar.
- `0` ka matlab floor yani chalne wali jagah.

Map generate karne ke liye kuch functions use kiye gaye hain.

**1. `place_room()`**

Ye map mein random position par rooms banane ke liye jagah select karta hai.

**2. `rooms_overlap()`**

Ye check karta hai ki naya room pehle se bane hue kisi room ke upar to nahi aa raha. Isse rooms ek doosre ke andar nahi bante.

**3. `carve_rect()`**

Jahan room banana hota hai, wahan ke wall tiles ko floor mein change kar deta hai. Is tarah room ke andar chalne ki jagah ban jati hai.

**4. `carve_corridor()`**

Jab rooms ban jate hain, tab unhe corridors yani raaston se connect kiya jata hai. Har naya room kisi paas wale purane room se connect hota hai.

Maine raaste ko 2 tiles chauda rakha hai, taaki hero aasani se move kar sake.

**5. Extra corridors**

Main rooms ke beech kuch extra raaste bhi banata hoon. Isse map mein loops bante hain aur player ko sirf ek hi fixed route follow nahi karna padta.

**6. `bfs()`**

Ye check karta hai ki starting position se map ke doosre tiles tak pahunchna possible hai ya nahi.

Agar koi room reachable nahi hota, to function `None` return karta hai aur map dobara generate karne ki koshish hoti hai. `generate_level()` maximum 80 attempts karta hai.

Level 4 mein jo pehle no-path problem aayi thi, uska connection bhi isi map generation aur path checking se hai.

**7. Exit and Key**

Exit ko starting point se sabse door wale room mein rakha jata hai. Key ko kisi doosre room mein place kiya jata hai, taaki player ko use collect karna pade.

**8. Used Set**

Maine `used` naam ka set use kiya hai. Iska kaam ye check karna hai ki kisi tile par pehle se koi item ya object to nahi rakha gaya.

Coins, traps, orbs, hearts aur monsters ko place karte waqt iska use hota hai, taaki ek hi jagah par unnecessary objects na aa jayein.

## 5. Map Surface (Map Ki Drawing)

`build_map_surface()` poore map ki drawing ek bade Pygame Surface par banata hai.

Agar har frame mein poora map dobara draw kiya jaye, to game par extra load aa sakta hai. Isliye map ko pehle hi ek Surface par draw kar diya jata hai.

Game chalte waqt camera ke according sirf screen par dikhne wala part display hota hai.

Jo walls floor se connect nahi hoti aur kabhi screen par dikhai nahi deti, unhe draw karne ki zaroorat nahi hoti.

Is technique se unnecessary drawing kam hoti hai aur game smoothly chalne mein help milti hai.

## 6. Items, Traps and Monsters

Is section mein game ke collectable items, traps aur enemies ka code hai.

**Items**

Coins, keys, orbs aur hearts ko ek hi `Item` class se manage kiya gaya hai.

Har item ka type alag ho sakta hai, lekin unhe handle karne ka basic system same rehta hai.

Items ko thoda upar-neeche move karne ke liye `math.sin()` use kiya gaya hai. Isse coins aur doosri cheezein static nahi lagti hain.

**Traps**

Traps mein ek timer use hota hai jo 0 se 129 tak chalta hai aur phir dobara start ho jata hai.

- 0–64: Trap ke spikes neeche rehte hain.
- 65–84: Warning milti hai aur spikes chhote aur red dikhte hain.
- 85 ke baad: Spikes upar aa jate hain aur player ko damage pahunch sakta hai.

Isse player ko trap cross karne se pehle uska timing dekhna padta hai.

**Monsters**

Monsters apne diye gaye points ke beech move karte hain.

Jab monster ek point par pahunch jata hai, to wo apna next target select karta hai.

`dx` aur `dy` ki help se monster ko pata chalta hai ki player ya target kis direction mein hai. Isi ke according uski direction change hoti hai.

`hit()` function monster ko damage deta hai. Agar monster ki health khatam ho jati hai, to ye `True` return karta hai.

## 7. Hero (Player System)

Ye section main character ko control karta hai.

- `rect`: Hero ka collision box hai, jiska size 26x26 hai. Character ki actual image isse badi ho sakti hai. Collision check isi box se hota hai.
- `hurt_timer = 90`: Jab hero ko damage lagta hai, to 90 frames tak use dobara damage se protection milti hai. 60 FPS par ye lagbhag 1.5 seconds hota hai.
- `attack_timer`: Ye batata hai ki hero ka attack animation ya attack action kitni der tak active rahega.
- `attack_cooldown`: Ek attack ke baad doosra attack karne se pehle kitna wait karna hai.
- `attack_rect()`: Ye hero ke saamne ek attack area banata hai. Hero jis direction mein face kar raha hota hai, attack bhi usi taraf hota hai.
- `hit_list`: Iska use isliye kiya gaya hai taaki ek hi attack swing mein same monster ko baar-baar damage na lage.

In sab cheezon se player ka movement, health aur attack system manage hota hai.

## 8. LevelPlay (Level Ka Main System)

`LevelPlay` class ek level ke andar hone wali activities ko manage karti hai.

Jab naya level start hota hai, iska `__init__()` function level ka data leta hai aur uske according objects create karta hai.

Kuch important functions:

**`hits_wall(rect)`**

Ye check karta hai ki player ka collision box kisi wall se takra raha hai ya nahi.

**`move_hero()`**

Hero ko ek-ek pixel move karta hai. Agar aage wall aa jati hai, to movement rok diya jata hai.

Movement ko chhote steps mein handle karne se hero wall ke andar jaane ke bajaye uske paas ruk sakta hai. Isse wall ke saath movement aur collision handle karna easy hota hai.

**`update()`**

Ye function level ki current situation update karta hai.

Ismein activities ka order kuch is tarah hai:

1. Hero ka movement.
2. Timers update karna.
3. Traps check karna.
4. Monsters update karna.
5. Boss update karna.
6. Items collect karna.
7. Torch energy kam karna.
8. Exit check karna.
9. Player ki health check karna.

Situation ke according ye `"complete"`, `"dead"`, `"won"` ya `None` return karta hai.

Isse main game ko pata chalta hai ki level continue karna hai, complete ho gaya hai ya player haar gaya hai.

## 9. Darkness and Torch System

Hero in Dark mein darkness aur torch game ka important feature hai.

Iske liye ek black Surface banaya gaya hai jisme alpha value 225 rakhi gayi hai. Ye Surface poori screen par darkness create karta hai.

Hero ke around ek circular light mask banaya jata hai. `BLEND_RGBA_SUB` ki help se us circle ke andar ka darkness effect kam ho jata hai.

Isse hero ko sirf torch ke aas-paas ka area clearly dikhai deta hai aur baaki map dark rehta hai.

Torch ki energy ke according light ka radius change hota hai. Energy kam hone par light ka area bhi chhota ho jata hai.

`light_cache` ka use light mask ko baar-baar create karne ki zaroorat kam karne ke liye kiya gaya hai.

## 10. Camera and Drawing System

Game mein camera hero ki position ke according move karta hai.

Hero ko screen ke beech mein rakhne ki koshish hoti hai. Lekin jab camera map ke edge par pahunchta hai, to wo map ke bahar nahi jata. Iske liye `min()` aur `max()` use kiye gaye hain.

Drawing ka order bhi important hai. Game mein objects ko is order mein draw kiya jata hai:

1. Map
2. Traps
3. Exit
4. Items
5. Monsters
6. Boss
7. Hero
8. Darkness
9. HUD

Darkness ko objects ke baad draw kiya jata hai, taaki torch ka effect poore game world par lage.

HUD ko sabse last mein draw kiya jata hai, taaki health, energy aur doosri information darkness ke upar clearly dikh sake.

## 11. Game Loops and Level Progress

Game ko chalane ke liye alag-alag loops use kiye gaye hain.

**`LevelPlay.run()`**

Ye level ka main loop hai. Ismein player ke keyboard events handle hote hain, game update hota hai aur screen draw hoti hai.

- `SPACE`: Hero attack karta hai.
- `ESC`: Pause menu open hota hai.

**`pause_screen()`**

Jab player game pause karta hai, to ye function pause screen show karta hai.

**`show_card()`**

Ye screen par chhote information cards ya messages show karne ke liye use hota hai.

**`run_game()`**

Ye main game progression handle karta hai. Ismein level 1 se level 7 tak ka system hai.

Agar player ki health khatam ho jati hai aur game `"dead"` return karta hai, to `R` press karke same level ko dobara try kiya ja sakta hai.

Level complete hone par game ka next progression handle hota hai.

Overall, maine game ko alag-alag classes aur functions mein divide kiya hai, taaki movement, map, enemies, lighting aur level progression ko independently manage aur improve kiya ja sake.


## Credits

Made by Abdulla with Python and Pygame.
