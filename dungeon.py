# ==================================================================
#   dungeon.py  -  HERO IN DARK ka asli game (gameplay wala hissa)
# ==================================================================
#
#   Is file mein hai:
#     - 7 levels, har level ka map random banta hai aur alag size ka hota hai
#     - coins (chhote/bade), chaabi, traps, torch orbs, hearts, exit door
#     - patrol karne wale monsters
#     - hero ka attack (SPACE), health hearts, torch ki roshni
#     - level 7 mein Dark Lord boss (boss.py se) aur loot chest
#     - pause, game over, level complete aur win screen
#
#   Menu (menu_ui.py) ko chhedna nahi hai. Menu mein "Start" dabane par
#   bas ye line chalani hai:
#
#       from dungeon import run_game
#       result = run_game(screen, clock)
#
#   result ek dictionary hai, jaise:
#       {"result": "won", "level": 7, "coins": 85, "kills": 12, "deaths": 1}
#   result["result"] ki value: "won", "dead", "menu" ya "quit"
#
#   Bina menu ke seedha test karna ho to:   python dungeon.py
# ==================================================================

import math
import os
import random
from collections import deque

import pygame

from boss import Boss, LootChest


# ==================================================================
#   GAME KI SETTINGS (yahan se game easy/hard kar sakte ho)
# ==================================================================
SCREEN_W = 900
SCREEN_H = 600
TILE = 48                 # ek dibba (tile) kitne pixel ka
FPS = 60
TOTAL_LEVELS = 7
BOSS_LEVEL = 7

# ---- torch (mashaal) ki settings ----
TORCH_DRAIN = 1.8 / FPS     # har second itni energy ghategi (poori 100 = lagbhag 55 second)
ORB_REFILL = 50             # torch pickup se itni energy wapas aati hai
SOUND_ON = True             # settings ka Sound toggle isi ko badalta hai

DIRECTIONS = ["down", "up", "left", "right"]
FACING_VECTORS = {"down": (0, 1), "up": (0, -1), "left": (-1, 0), "right": (1, 0)}

# har level ka map size (columns, rows) - level ke saath bada hota jata hai
LEVEL_SIZES = {
    1: (28, 20),
    2: (32, 22),
    3: (36, 26),
    4: (40, 28),
    5: (44, 30),
    6: (48, 34),
    7: (52, 36),
}

# har level mein kitne rooms aur unka size (chhote maps mein chhote rooms)
ROOM_COUNT = {1: 5, 2: 5, 3: 6, 4: 7, 5: 8, 6: 9, 7: 10}
ROOM_SIZE = {   # (min width, max width, min height, max height)
    1: (5, 8, 5, 6),
    2: (5, 8, 5, 6),
    3: (6, 9, 5, 7),
    4: (6, 10, 5, 7),
    5: (6, 11, 5, 8),
    6: (6, 11, 5, 8),
    7: (6, 11, 5, 8),
}

LEVEL_NAMES = {
    1: "Andheri Kothri",
    2: "Toota Hua Raasta",
    3: "Chamakdar Gufa",
    4: "Zehreeli Surang",
    5: "Bhootiya Galiyara",
    6: "Raja Ka Kaidkhana",
    7: "Dark Lord Ka Darbar",
}

LEVEL_TIPS = {
    1: "Chalna: Arrow keys ya WASD   |   Attack: SPACE   |   Pause: ESC",
    2: "Chaabi dhundo, tabhi exit darwaza khulega!",
    3: "Traps ke kaante thodi der baad upar aate hain, dhyan se!",
    4: "Torch ke orb uthao, warna roshni kam ho jayegi.",
    5: "Monsters ko do baar maaro, phir wo gir jayenge.",
    6: "Bas ek level aur... aage Dark Lord intezaar kar raha hai.",
    7: "Dark Lord ko haraao aur khazane ka chest kholo!",
}

# (floor ka rang, deewar ka rang) - har level ka alag mood
THEMES = {
    1: ((70, 66, 60), (98, 92, 84)),
    2: ((68, 64, 62), (96, 88, 80)),
    3: ((52, 60, 74), (74, 84, 104)),
    4: ((50, 70, 62), (70, 98, 86)),
    5: ((78, 52, 52), (112, 74, 70)),
    6: ((70, 46, 60), (104, 66, 88)),
    7: ((52, 40, 76), (80, 60, 118)),
}


# ==================================================================
#   CHHOTE-CHHOTE HELPER FUNCTIONS
# ==================================================================
def shade(color, amount):
    """Rang ko halka (+) ya gehra (-) karta hai."""
    return tuple(max(0, min(255, c + amount)) for c in color)


def tile_center(tx, ty):
    """Tile number se uska beech ka pixel nikalta hai."""
    return tx * TILE + TILE // 2, ty * TILE + TILE // 2


def load_image(path, size=None):
    """Image load karo. File na mile to None lautao (game phir bhi chalega)."""
    if not os.path.exists(path):
        return None
    try:
        img = pygame.image.load(path).convert_alpha()
    except pygame.error:
        return None
    if size is not None:
        img = pygame.transform.smoothscale(img, size)
    return img


_font_cache = {}


def get_font(size, bold=False):
    key = (size, bold)
    if key not in _font_cache:
        _font_cache[key] = pygame.font.SysFont("arial", size, bold=bold)
    return _font_cache[key]


def draw_text(surface, text, size, color, x, y, center=False, bold=False):
    """Text likhta hai, peeche halka saaya bhi (taaki saaf padhe)."""
    font = get_font(size, bold)
    shadow = font.render(text, True, (0, 0, 0))
    img = font.render(text, True, color)
    if center:
        x = x - img.get_width() // 2
    surface.blit(shadow, (x + 2, y + 2))
    surface.blit(img, (x, y))


def draw_heart(surface, cx, cy, r, filled):
    """Ek dil (heart) banata hai - health dikhane ke liye."""
    color = (225, 40, 60) if filled else (70, 30, 40)
    pygame.draw.circle(surface, color, (int(cx - r * 0.5), int(cy - r * 0.3)), int(r * 0.58))
    pygame.draw.circle(surface, color, (int(cx + r * 0.5), int(cy - r * 0.3)), int(r * 0.58))
    pygame.draw.polygon(surface, color, [
        (cx - r * 1.04, cy - r * 0.05),
        (cx + r * 1.04, cy - r * 0.05),
        (cx, cy + r * 1.05),
    ])
    if filled:
        pygame.draw.circle(surface, (255, 150, 160), (int(cx - r * 0.6), int(cy - r * 0.45)), max(1, int(r * 0.18)))


# ---------- awaaz (sound) ----------
# assets/sounds/ mein coin.wav, hurt.wav, attack.wav ... daloge to bajengi.
# Nahi daale to game chup-chaap chalta rahega.
_sounds = {}


def play_sound(name):
    if not SOUND_ON:
        return
    if name not in _sounds:
        _sounds[name] = None
        for ext in (".wav", ".ogg", ".mp3"):
            path = os.path.join("assets", "sounds", name + ext)
            if os.path.exists(path):
                try:
                    _sounds[name] = pygame.mixer.Sound(path)
                except pygame.error:
                    _sounds[name] = None
                break
    if _sounds[name] is not None:
        _sounds[name].play()


# ==================================================================
#   IMAGES LOAD KARNE WALA HISSA
# ==================================================================
class SpriteSet:
    """Hero ya monster ki walking/attack images ka set.
    Naam aise hone chahiye: walk_down_1.png, attack_left_2.png ... (boss jaise)"""

    def __init__(self, folder, walk_count, attack_count, height):
        self.walk = {}
        self.attack = {}
        for d in DIRECTIONS:
            self.walk[d] = self.load_list(folder, "walk", d, walk_count, height)
            self.attack[d] = self.load_list(folder, "attack", d, attack_count, height)
        self.has_walk = all(len(self.walk[d]) > 0 for d in DIRECTIONS)
        self.has_attack = attack_count > 0 and all(len(self.attack[d]) > 0 for d in DIRECTIONS)

    def load_list(self, folder, kind, direction, count, height):
        images = []
        for i in range(1, count + 1):
            img = load_image(os.path.join(folder, f"{kind}_{direction}_{i}.png"))
            if img is None:
                return []          # ek bhi frame kam hai to poora set chhod do
            ratio = height / img.get_height()
            img = pygame.transform.smoothscale(img, (int(img.get_width() * ratio), height))
            images.append(img)
        return images


def first_existing_folder(*names):
    """Folder ka naam chhote/bade akshar dono try karta hai (Player ya player)."""
    for name in names:
        if os.path.isdir(name):
            return name
    return names[0]


def load_player_frames():
    """Tumhare player ke 16 frames: assets/player/frame_01.png ... frame_16.png
    4 direction x 4 frame (0 = neeche, 1 = upar, 2 = left, 3 = right) - purane game jaisa hi."""
    folder = first_existing_folder("assets/player", "assets/Player")
    frames = []
    for i in range(1, 17):
        img = load_image(os.path.join(folder, f"frame_{i:02d}.png"), (72, 48))
        if img is None:
            return None            # ek bhi frame kam hai to apna banaya hua hero dikhega
        frames.append(img)
    return [frames[d * 4:(d + 1) * 4] for d in range(4)]


def load_torch_frames():
    """Tumhare torch ke 4 frames: assets/torch/torch_frame_01.png ... 04.png"""
    folder = first_existing_folder("assets/torch", "assets/Torch")
    frames = []
    for i in range(1, 5):
        img = load_image(os.path.join(folder, f"torch_frame_{i:02d}.png"), (34, 34))
        if img is None:
            return []
        frames.append(img)
    return frames


class Assets:
    """Saari images ek jagah. Jo image nahi milti wo None rehti hai
    aur game uski jagah khud se kuch bana kar dikha deta hai."""

    def __init__(self):
        self.wall = load_image("assets/tiles/wall.png", (TILE, TILE))
        self.floor = load_image("assets/tiles/floor.png", (TILE, TILE))

        coin_frames = []
        for i in range(1, 5):
            img = load_image(f"assets/items/coin_{i}.png", (28, 28))
            if img is None:
                coin_frames = []
                break
            coin_frames.append(img)
        self.coin_frames = coin_frames

        self.key = load_image("assets/items/key.png", (36, 36))
        self.orb = load_image("assets/items/orb.png", (32, 32))
        self.heart = load_image("assets/items/heart.png", (32, 32))
        self.exit_closed = load_image("assets/door/exit_closed.png", (TILE, TILE + 16))
        self.exit_open = load_image("assets/door/exit_open.png", (TILE, TILE + 16))

        self.player_frames = load_player_frames()      # tumhara player
        self.torch_frames = load_torch_frames()        # tumhari torch (energy orb)
        self.monster = SpriteSet("assets/monster", 4, 0, 52)


# ==================================================================
#   MAP BANANE WALA HISSA (random dungeon)
#   grid mein 1 = deewar, 0 = zameen
# ==================================================================
def carve_rect(grid, x, y, w, h):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            grid[yy][xx] = 0


def room_center(room):
    x, y, w, h = room
    return x + w // 2, y + h // 2


def rooms_overlap(a, b, margin=2):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return not (ax + aw + margin <= bx or bx + bw + margin <= ax or
                ay + ah + margin <= by or by + bh + margin <= ay)


def place_room(rooms, w, h, cols, rows):
    """Random jagah par room rakhne ki koshish. Overlap ho to None."""
    x = random.randint(2, cols - w - 3)
    y = random.randint(2, rows - h - 3)
    room = (x, y, w, h)
    for other in rooms:
        if rooms_overlap(room, other):
            return None
    return room


def carve_corridor(grid, a, b):
    """Do points ke beech 2 tile chauda raasta (pehle left-right, phir upar-neeche)."""
    rows, cols = len(grid), len(grid[0])
    x1, y1 = a
    x2, y2 = b
    step = 1 if x2 >= x1 else -1
    for x in range(x1, x2 + step, step):
        for off in (0, 1):
            yy = min(y1 + off, rows - 2)
            grid[yy][x] = 0
    step = 1 if y2 >= y1 else -1
    for y in range(y1, y2 + step, step):
        for off in (0, 1):
            xx = min(x2 + off, cols - 2)
            grid[y][xx] = 0


def bfs(grid, start):
    """start se har zameen wale tile tak ki doori nikalta hai."""
    rows, cols = len(grid), len(grid[0])
    dist = {start: 0}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < cols and 0 <= ny < rows and grid[ny][nx] == 0 and (nx, ny) not in dist:
                dist[(nx, ny)] = dist[(x, y)] + 1
                queue.append((nx, ny))
    return dist


def random_cell_in_room(room, used):
    """Room ke andar ek khaali tile chunta hai (jo pehle use na hua ho)."""
    x, y, w, h = room
    for _ in range(40):
        cell = (random.randint(x + 1, x + w - 2), random.randint(y + 1, y + h - 2))
        if cell not in used:
            used.add(cell)
            return cell
    return None


def make_patrol(room):
    """Monster ke liye do points jinke beech wo aata-jata rahega."""
    x, y, w, h = room
    cx = random.randint(x + 1, x + w - 2)
    cy = random.randint(y + 1, y + h - 2)
    if random.random() < 0.5:
        left = max(x, cx - 3)
        right = min(x + w - 1, cx + 3)
        return tile_center(left, cy), tile_center(right, cy)
    top = max(y, cy - 3)
    bottom = min(y + h - 1, cy + 3)
    return tile_center(cx, top), tile_center(cx, bottom)


class LevelData:
    """Ek level ka saara bana-banaya data (abhi sirf numbers, drawing nahi)."""
    pass


def try_generate(level_no, cols, rows):
    grid = [[1] * cols for _ in range(rows)]
    rooms = []
    boss_room = None

    # --- level 7 mein sabse pehle bada darbaar (boss ka room) ---
    if level_no == BOSS_LEVEL:
        for _ in range(100):
            boss_room = place_room(rooms, 12, 9, cols, rows)
            if boss_room:
                break
        if boss_room is None:
            return None
        rooms.append(boss_room)

    # --- baaki rooms random jagah ---
    wanted_rooms = ROOM_COUNT[level_no]
    min_w, max_w, min_h, max_h = ROOM_SIZE[level_no]
    tries = 0
    while len(rooms) < wanted_rooms and tries < 400:
        tries += 1
        room = place_room(rooms, random.randint(min_w, max_w), random.randint(min_h, max_h), cols, rows)
        if room:
            rooms.append(room)
    if len(rooms) < 4:
        return None

    for room in rooms:
        carve_rect(grid, *room)

    # --- rooms ko raaston se jodna: har naya room sabse paas wale purane se ---
    for i in range(1, len(rooms)):
        cx, cy = room_center(rooms[i])
        best = 0
        best_dist = 10 ** 9
        for j in range(i):
            ox, oy = room_center(rooms[j])
            d = abs(cx - ox) + abs(cy - oy)
            if d < best_dist:
                best_dist = d
                best = j
        carve_corridor(grid, room_center(rooms[i]), room_center(rooms[best]))

    # --- thode extra raaste taaki ghoom ke wapas aa sako ---
    for _ in range(2):
        a, b = random.sample(range(len(rooms)), 2)
        carve_corridor(grid, room_center(rooms[a]), room_center(rooms[b]))

    # --- start, exit, chaabi kahan hogi ---
    data = LevelData()
    data.grid = grid
    data.cols = cols
    data.rows = rows
    data.rooms = rooms
    data.boss_room = boss_room

    if level_no == BOSS_LEVEL:
        dist_from_boss = bfs(grid, room_center(boss_room))
        others = [r for r in rooms if r != boss_room]
        for r in others:
            if room_center(r) not in dist_from_boss:
                return None
        start_room = max(others, key=lambda r: dist_from_boss[room_center(r)])
        exit_room = None
        key_room = None
    else:
        start_room = rooms[0]
        dist_from_start = bfs(grid, room_center(start_room))
        for r in rooms:
            if room_center(r) not in dist_from_start:
                return None
        exit_room = max(rooms, key=lambda r: dist_from_start[room_center(r)])
        choices = [r for r in rooms if r != start_room and r != exit_room]
        key_room = random.choice(choices)

    data.start_room = start_room
    data.start_tile = room_center(start_room)
    data.exit_tile = room_center(exit_room) if exit_room else None

    used = set()
    sx, sy = data.start_tile
    for dx in range(-2, 3):          # start ke aaspaas kuch nahi rakhna
        for dy in range(-2, 3):
            used.add((sx + dx, sy + dy))
    if data.exit_tile:
        used.add(data.exit_tile)

    data.key_tile = random_cell_in_room(key_room, used) if key_room else None

    other_rooms = [r for r in rooms if r != start_room]          # start room ke bahar ke rooms
    free_rooms = [r for r in other_rooms if r != boss_room]       # boss room ke bina

    # --- coins (1 = chhota, 2 = beech wala, 5 = bada sone ka) ---
    data.coins = []
    for _ in range(12 + level_no * 4):
        room = random.choice(rooms)
        cell = random_cell_in_room(room, used)
        if cell:
            value = random.choices([1, 2, 5], [70, 22, 8])[0]
            data.coins.append((cell[0], cell[1], value))

    # --- traps ---
    data.traps = []
    for _ in range(3 + level_no * 2):
        cell = random_cell_in_room(random.choice(free_rooms), used)
        if cell:
            data.traps.append(cell)

    # --- torch ke orbs aur hearts ---
    data.orbs = []
    for _ in range(2 + level_no // 2):
        cell = random_cell_in_room(random.choice(other_rooms), used)
        if cell:
            data.orbs.append(cell)

    data.hearts = []
    heart_count = 3 if level_no == BOSS_LEVEL else (1 if level_no < 4 else 2)
    for _ in range(heart_count):
        cell = random_cell_in_room(random.choice(other_rooms), used)
        if cell:
            data.hearts.append(cell)

    # --- monsters (har room mein patrol karte hain) ---
    data.monsters = []
    for room in free_rooms:
        how_many = random.randint(1, min(2, 1 + level_no // 3))     # ek room mein zyada se zyada 2
        for _ in range(how_many):
            data.monsters.append(make_patrol(room))

    return data


def generate_level(level_no):
    cols, rows = LEVEL_SIZES[level_no]
    for _ in range(80):
        data = try_generate(level_no, cols, rows)
        if data is not None:
            return data
    raise RuntimeError("Level nahi ban paya, dobara try karo")


# ==================================================================
#   MAP KI TASVEER (poora map ek baar banate hain, phir bas dikhate hain)
# ==================================================================
def touches_floor(grid, x, y):
    rows, cols = len(grid), len(grid[0])
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            nx, ny = x + dx, y + dy
            if 0 <= nx < cols and 0 <= ny < rows and grid[ny][nx] == 0:
                return True
    return False


def is_floor(grid, x, y):
    rows, cols = len(grid), len(grid[0])
    return 0 <= x < cols and 0 <= y < rows and grid[y][x] == 0


def draw_wall_tile(surf, px, py, base, below_is_floor, above_is_floor, assets):
    if assets.wall:
        surf.blit(assets.wall, (px, py))
        return
    color = shade(base, random.randint(-8, 8))
    pygame.draw.rect(surf, color, (px, py, TILE, TILE))
    line = shade(base, -32)
    # eent ki lines
    for row in range(3):
        ly = py + row * 16
        pygame.draw.line(surf, line, (px, ly), (px + TILE - 1, ly))
        offsets = (16, 40) if row % 2 == 0 else (4, 28)
        for off in offsets:
            pygame.draw.line(surf, line, (px + off, ly), (px + off, ly + 15))
    if above_is_floor:
        pygame.draw.rect(surf, shade(base, 25), (px, py, TILE, 4))
    if below_is_floor:
        pygame.draw.rect(surf, shade(base, 14), (px, py + TILE - 12, TILE, 12))
        pygame.draw.line(surf, shade(base, -50), (px, py + TILE - 1), (px + TILE, py + TILE - 1), 2)


def draw_floor_tile(surf, px, py, base, assets):
    if assets.floor:
        surf.blit(assets.floor, (px, py))
        return
    color = shade(base, random.randint(-6, 6))
    pygame.draw.rect(surf, color, (px, py, TILE, TILE))
    pygame.draw.rect(surf, shade(color, -14), (px, py, TILE, TILE), 1)
    if random.random() < 0.18:     # kabhi-kabhi daraar
        x = px + random.randint(8, 30)
        y = py + random.randint(8, 30)
        pygame.draw.line(surf, shade(color, -28), (x, y), (x + random.randint(-8, 8), y + random.randint(4, 12)), 1)
    if random.random() < 0.10:     # chhote patthar
        pygame.draw.circle(surf, shade(color, 12), (px + random.randint(8, 40), py + random.randint(8, 40)), 2)


def build_map_surface(grid, level_no, assets):
    rows, cols = len(grid), len(grid[0])
    floor_base, wall_base = THEMES[level_no]
    surf = pygame.Surface((cols * TILE, rows * TILE))
    surf.fill((8, 8, 12))
    for y in range(rows):
        for x in range(cols):
            px, py = x * TILE, y * TILE
            if grid[y][x] == 1:
                if not touches_floor(grid, x, y):
                    continue          # gehri deewar jo kabhi dikhti nahi, chhod do
                draw_wall_tile(surf, px, py, wall_base,
                               is_floor(grid, x, y + 1), is_floor(grid, x, y - 1), assets)
            else:
                draw_floor_tile(surf, px, py, floor_base, assets)
    return surf


# ==================================================================
#   CHHOTI CHHOTI CHEEZEIN: ITEMS, TRAPS, MONSTERS
# ==================================================================
class Item:
    """coin / key / orb / heart - jo uthaye ja sakte hain."""

    def __init__(self, kind, x, y, value=0):
        self.kind = kind
        self.value = value
        self.rect = pygame.Rect(0, 0, 30, 30)
        self.rect.center = (x, y)
        self.phase = random.random() * 6.28

    def draw(self, screen, cam_x, cam_y, t, assets):
        bob = math.sin(t * 0.08 + self.phase) * 3        # halka upar-neeche hilna
        cx = self.rect.centerx - cam_x
        cy = int(self.rect.centery - cam_y + bob)

        if self.kind == "coin":
            radius = {1: 8, 2: 10, 5: 13}.get(self.value, 8)
            color = {1: (205, 127, 50), 2: (200, 200, 215), 5: (255, 215, 0)}.get(self.value, (205, 127, 50))
            if assets.coin_frames:
                img = assets.coin_frames[int(t / 8 + self.phase) % len(assets.coin_frames)]
                scale = radius / 10.0
                if scale != 1:
                    img = pygame.transform.smoothscale(img, (int(img.get_width() * scale), int(img.get_height() * scale)))
                screen.blit(img, (cx - img.get_width() // 2, cy - img.get_height() // 2))
            else:
                squeeze = abs(math.cos(t * 0.07 + self.phase))      # coin ghoomta hua lage
                w = max(3, int(radius * 2 * squeeze))
                pygame.draw.ellipse(screen, color, (cx - w // 2, cy - radius, w, radius * 2))
                pygame.draw.ellipse(screen, shade(color, -70), (cx - w // 2, cy - radius, w, radius * 2), 2)

        elif self.kind == "key":
            pygame.draw.circle(screen, (255, 230, 120), (cx, cy), 22, 1)         # chamak
            if assets.key:
                screen.blit(assets.key, (cx - assets.key.get_width() // 2, cy - assets.key.get_height() // 2))
            else:
                gold = (255, 215, 0)
                pygame.draw.circle(screen, gold, (cx - 8, cy), 8)
                pygame.draw.circle(screen, (40, 30, 10), (cx - 8, cy), 3)
                pygame.draw.rect(screen, gold, (cx - 2, cy - 2, 18, 4))
                pygame.draw.rect(screen, gold, (cx + 9, cy + 2, 3, 7))
                pygame.draw.rect(screen, gold, (cx + 14, cy + 2, 3, 5))

        elif self.kind == "orb":
            if assets.torch_frames:
                img = assets.torch_frames[(t // 5) % len(assets.torch_frames)]
                screen.blit(img, (cx - img.get_width() // 2, cy - img.get_height() // 2))
            elif assets.orb:
                screen.blit(assets.orb, (cx - assets.orb.get_width() // 2, cy - assets.orb.get_height() // 2))
            else:
                pulse = 9 + int(math.sin(t * 0.12 + self.phase) * 2)
                pygame.draw.circle(screen, (255, 140, 30), (cx, cy), pulse + 4, 2)
                pygame.draw.circle(screen, (255, 175, 50), (cx, cy), pulse)
                pygame.draw.circle(screen, (255, 245, 170), (cx, cy), pulse // 2)

        elif self.kind == "heart":
            if assets.heart:
                screen.blit(assets.heart, (cx - assets.heart.get_width() // 2, cy - assets.heart.get_height() // 2))
            else:
                draw_heart(screen, cx, cy, 11, True)


class Trap:
    """Kaante: thodi der neeche, phir chetavni, phir upar (tab chot lagti hai)."""

    CYCLE = 130

    def __init__(self, tx, ty):
        self.rect = pygame.Rect(tx * TILE + 4, ty * TILE + 4, TILE - 8, TILE - 8)
        self.timer = random.randint(0, self.CYCLE - 1)

    def update(self):
        self.timer = (self.timer + 1) % self.CYCLE

    def is_up(self):
        return self.timer >= 85

    def is_warning(self):
        return 65 <= self.timer < 85

    def draw(self, screen, cam_x, cam_y):
        x = self.rect.x - cam_x
        y = self.rect.y - cam_y
        pygame.draw.rect(screen, (40, 36, 38), (x, y, self.rect.w, self.rect.h))
        pygame.draw.rect(screen, (90, 82, 84), (x, y, self.rect.w, self.rect.h), 2)
        if self.is_up():
            spike_h, color = 18, (215, 215, 225)
        elif self.is_warning():
            spike_h, color = 6, (200, 80, 70)
        else:
            spike_h, color = 0, (70, 66, 68)
        for sx, sy in ((x + 11, y + 12), (x + 31, y + 12), (x + 11, y + 32), (x + 31, y + 32)):
            if spike_h == 0:
                pygame.draw.circle(screen, color, (sx, sy), 3)
            else:
                pygame.draw.polygon(screen, color, [(sx - 5, sy + 6), (sx + 5, sy + 6), (sx, sy + 6 - spike_h)])


class Monster:
    """Patrol karne wala monster: do points ke beech aata-jata hai."""

    def __init__(self, point_a, point_b, level_no, health):
        self.a = point_a
        self.b = point_b
        self.target = point_b
        self.pos = [float(point_a[0]), float(point_a[1])]
        self.rect = pygame.Rect(0, 0, 30, 30)
        self.rect.center = point_a
        self.speed = 0.9 + level_no * 0.12
        self.health = health
        self.hurt_timer = 0
        self.direction = "down"
        self.frame = 0.0
        self.alive = True
        self.level_no = level_no

    def update(self):
        dx = self.target[0] - self.pos[0]
        dy = self.target[1] - self.pos[1]
        dist = math.hypot(dx, dy)
        if dist <= self.speed:
            # point par pahunch gaye, ab wapas muro
            self.target = self.a if self.target == self.b else self.b
        else:
            self.pos[0] += dx / dist * self.speed
            self.pos[1] += dy / dist * self.speed
            if abs(dx) > abs(dy):
                self.direction = "right" if dx > 0 else "left"
            else:
                self.direction = "down" if dy > 0 else "up"
        self.rect.center = (int(self.pos[0]), int(self.pos[1]))
        self.frame += 0.15
        if self.frame >= 4:
            self.frame = 0.0
        if self.hurt_timer > 0:
            self.hurt_timer -= 1

    def hit(self, damage):
        """Chot lagi. True lautata hai agar monster mar gaya."""
        self.health -= damage
        self.hurt_timer = 10
        if self.health <= 0:
            self.alive = False
        return not self.alive

    def draw(self, screen, cam_x, cam_y, t, assets):
        x = self.rect.centerx - cam_x
        y = self.rect.centery - cam_y
        if assets.monster.has_walk:
            frames = assets.monster.walk[self.direction]
            img = frames[int(self.frame) % len(frames)]
            if self.hurt_timer > 0:
                img = img.copy()
                img.fill((120, 120, 120), special_flags=pygame.BLEND_RGB_ADD)
            screen.blit(img, (x - img.get_width() // 2, y - img.get_height() + 18))
            return

        # --- image nahi mili: khud ka slime-monster ---
        level_mix = (self.level_no - 1) / 6.0
        color = (int(80 + 130 * level_mix), int(200 - 140 * level_mix), 90)
        if self.hurt_timer > 0:
            color = (255, 255, 255)
        bob = int(math.sin(t * 0.2 + self.rect.x) * 3)
        pygame.draw.ellipse(screen, (0, 0, 0), (x - 15, y + 8, 30, 10))        # saaya
        pygame.draw.ellipse(screen, color, (x - 16, y - 13 + bob, 32, 27))
        pygame.draw.ellipse(screen, shade(color, -50), (x - 16, y - 13 + bob, 32, 27), 2)
        pygame.draw.polygon(screen, shade(color, -40), [(x - 10, y - 11 + bob), (x - 6, y - 21 + bob), (x - 2, y - 12 + bob)])
        pygame.draw.polygon(screen, shade(color, -40), [(x + 2, y - 12 + bob), (x + 6, y - 21 + bob), (x + 10, y - 11 + bob)])
        vx, vy = FACING_VECTORS[self.direction]
        for ex in (-6, 6):
            pygame.draw.circle(screen, (255, 255, 255), (x + ex, y - 3 + bob), 5)
            pygame.draw.circle(screen, (20, 0, 0), (x + ex + vx * 2, y - 3 + bob + vy * 2), 2)


class Hero:
    def __init__(self, x, y, max_health, attack_damage):
        self.rect = pygame.Rect(0, 0, 26, 26)
        self.rect.center = (x, y)
        self.max_health = max_health
        self.health = max_health
        self.attack_damage = attack_damage
        self.facing = "down"
        self.moving = False
        self.frame = 0.0
        self.hurt_timer = 0          # chot ke baad kuch der bachav
        self.attack_timer = 0        # attack kitni der chalega
        self.attack_cooldown = 0     # agla attack kab
        self.hit_list = []           # ek swing mein ek cheez ko ek hi baar chot

    def hurt(self, amount):
        if self.hurt_timer > 0 or self.health <= 0:
            return False
        self.health -= amount
        self.hurt_timer = 90
        return True

    def start_attack(self):
        if self.attack_cooldown > 0 or self.attack_timer > 0:
            return False
        self.attack_timer = 12
        self.attack_cooldown = 28
        self.hit_list = []
        return True

    def attack_rect(self):
        """Attack ka lagne wala hissa (talwar ki pahunch). Attack na ho to None."""
        if self.attack_timer <= 0:
            return None
        r = self.rect
        if self.facing == "right":
            return pygame.Rect(r.right, r.centery - 26, 46, 52)
        if self.facing == "left":
            return pygame.Rect(r.left - 46, r.centery - 26, 46, 52)
        if self.facing == "up":
            return pygame.Rect(r.centerx - 26, r.top - 46, 52, 46)
        return pygame.Rect(r.centerx - 26, r.bottom, 52, 46)

    def draw(self, screen, cam_x, cam_y, assets):
        if self.hurt_timer > 0 and (self.hurt_timer // 5) % 2 == 0:
            return          # chot ke baad jhilmilata hai
        x = self.rect.centerx - cam_x
        y = self.rect.centery - cam_y

        if assets.player_frames:
            direction_index = DIRECTIONS.index(self.facing)
            img = assets.player_frames[direction_index][int(self.frame) % 4]
            screen.blit(img, img.get_rect(center=(x, y)))
            self.draw_slash(screen, x, y)
            return

        # --- image nahi mili: khud ka chhota knight ---
        leg = 4 if (int(self.frame) % 2 == 0 and self.moving) else -4 if self.moving else 0
        pygame.draw.ellipse(screen, (0, 0, 0), (x - 12, y + 9, 24, 8))             # saaya
        pygame.draw.rect(screen, (50, 50, 70), (x - 8, y + 6, 6, 9 + leg // 2))     # pair
        pygame.draw.rect(screen, (50, 50, 70), (x + 2, y + 6, 6, 9 - leg // 2))
        pygame.draw.rect(screen, (60, 100, 205), (x - 10, y - 8, 20, 18))           # kurta
        pygame.draw.rect(screen, (230, 190, 60), (x - 10, y + 3, 20, 3))            # belt
        pygame.draw.circle(screen, (240, 200, 160), (x, y - 14), 8)                 # sar
        pygame.draw.rect(screen, (150, 150, 165), (x - 8, y - 23, 16, 7))           # helmet
        if self.facing == "down":
            pygame.draw.circle(screen, (20, 20, 20), (x - 3, y - 13), 1)
            pygame.draw.circle(screen, (20, 20, 20), (x + 3, y - 13), 1)
        elif self.facing == "left":
            pygame.draw.circle(screen, (20, 20, 20), (x - 4, y - 13), 1)
        elif self.facing == "right":
            pygame.draw.circle(screen, (20, 20, 20), (x + 4, y - 13), 1)
        # talwar
        vx, vy = FACING_VECTORS[self.facing]
        if self.attack_timer > 0:
            pygame.draw.line(screen, (230, 230, 240), (x + vx * 8, y + vy * 8), (x + vx * 36, y + vy * 36), 4)
        else:
            pygame.draw.line(screen, (200, 200, 215), (x + 13, y - 2), (x + 13, y + 12), 3)

        self.draw_slash(screen, x, y)

    def draw_slash(self, screen, x, y):
        """Attack ke waqt talwar ka chamakta hua arc."""
        if self.attack_timer > 0:
            angles = {"right": 0.0, "up": math.pi / 2, "left": math.pi, "down": -math.pi / 2}
            a = angles[self.facing]
            pygame.draw.arc(screen, (255, 255, 255), pygame.Rect(x - 42, y - 42, 84, 84), a - 0.9, a + 0.9, 4)


# ==================================================================
#   EK LEVEL KHELNE WALA HISSA
# ==================================================================
class LevelPlay:
    def __init__(self, level_no, health, max_health, attack_damage, torch_bonus, assets, stats):
        self.level_no = level_no
        self.assets = assets
        self.stats = stats                      # coins/kills yahin judte jayenge
        self.torch_bonus = torch_bonus
        self.attack_damage = attack_damage

        self.data = generate_level(level_no)
        self.grid = self.data.grid
        self.map_w = self.data.cols * TILE
        self.map_h = self.data.rows * TILE
        self.map_surface = build_map_surface(self.grid, level_no, assets)

        # --- hero ---
        sx, sy = tile_center(*self.data.start_tile)
        self.hero = Hero(sx, sy, max_health, attack_damage)
        self.hero.health = health

        # --- cheezein ---
        self.coins = [Item("coin", *tile_center(tx, ty), value=v) for tx, ty, v in self.data.coins]
        self.orbs = [Item("orb", *tile_center(tx, ty)) for tx, ty in self.data.orbs]
        self.hearts = [Item("heart", *tile_center(tx, ty)) for tx, ty in self.data.hearts]
        self.key_item = None
        if self.data.key_tile:
            self.key_item = Item("key", *tile_center(*self.data.key_tile))
        self.has_key = False
        self.traps = [Trap(tx, ty) for tx, ty in self.data.traps]

        self.exit_rect = None
        if self.data.exit_tile:
            ex, ey = self.data.exit_tile
            self.exit_rect = pygame.Rect(ex * TILE, ey * TILE, TILE, TILE)

        # --- monsters ---
        monster_health = 24
        self.monsters = [Monster(a, b, level_no, monster_health) for a, b in self.data.monsters]

        # --- boss (sirf aakhri level mein) ---
        self.boss = None
        self.chest = None
        if level_no == BOSS_LEVEL:
            bx, by = tile_center(*room_center(self.data.boss_room))
            patrol = [(bx - 150, by), (bx, by - 100), (bx + 150, by), (bx, by + 100)]
            self.boss = Boss(bx, by, patrol, height=130, max_health=150)
            self.boss.attack_damage = 1

        # --- roshni (darkness) ---
        self.torch = 100.0
        self.dark = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        self.light_cache = {}

        # --- minimap ---
        self.explored = set()
        self.minimap = pygame.Surface((self.data.cols * 3, self.data.rows * 3), pygame.SRCALPHA)
        self.minimap.fill((0, 0, 0, 120))
        self.last_hero_tile = None

        # --- baaki ---
        self.time = 0
        self.message = ""
        self.message_timer = 0
        self.shake = 0
        self.flash = 0
        self.exit_hint_timer = 0
        self.low_torch_warned = False

        self.say("Level " + str(level_no) + ": " + LEVEL_NAMES[level_no], 150)

    # ---------- chhote helper ----------
    def say(self, text, frames=150):
        self.message = text
        self.message_timer = frames

    def hits_wall(self, rect):
        """Kya ye rect kisi deewar wale tile se takra raha hai?"""
        x0 = rect.left // TILE
        x1 = (rect.right - 1) // TILE
        y0 = rect.top // TILE
        y1 = (rect.bottom - 1) // TILE
        for ty in range(y0, y1 + 1):
            for tx in range(x0, x1 + 1):
                if tx < 0 or ty < 0 or tx >= self.data.cols or ty >= self.data.rows:
                    return True
                if self.grid[ty][tx] == 1:
                    return True
        return False

    def walls_near(self, rect, pad=3):
        """Boss ke aaspaas ki deewaron ki list (boss.py ko chahiye)."""
        walls = []
        x0 = rect.left // TILE - pad
        x1 = rect.right // TILE + pad
        y0 = rect.top // TILE - pad
        y1 = rect.bottom // TILE + pad
        for ty in range(y0, y1 + 1):
            for tx in range(x0, x1 + 1):
                outside = tx < 0 or ty < 0 or tx >= self.data.cols or ty >= self.data.rows
                if outside or self.grid[ty][tx] == 1:
                    walls.append(pygame.Rect(tx * TILE, ty * TILE, TILE, TILE))
        return walls

    def move_hero(self, dx, dy):
        """Ek-ek pixel chalte hain taaki deewar se chipak ke ruke, atke nahi."""
        hero = self.hero
        step = 1 if dx > 0 else -1
        for _ in range(abs(dx)):
            hero.rect.x += step
            if self.hits_wall(hero.rect):
                hero.rect.x -= step
                break
        step = 1 if dy > 0 else -1
        for _ in range(abs(dy)):
            hero.rect.y += step
            if self.hits_wall(hero.rect):
                hero.rect.y -= step
                break

    def hurt_hero(self, amount):
        if self.hero.hurt(amount):
            self.shake = 10
            self.flash = 18
            play_sound("hurt")

    def explore(self):
        """Hero ke aaspaas ka map minimap par khulta jata hai."""
        tx = self.hero.rect.centerx // TILE
        ty = self.hero.rect.centery // TILE
        if (tx, ty) == self.last_hero_tile:
            return
        self.last_hero_tile = (tx, ty)
        for yy in range(ty - 4, ty + 5):
            for xx in range(tx - 4, tx + 5):
                if 0 <= xx < self.data.cols and 0 <= yy < self.data.rows and (xx, yy) not in self.explored:
                    self.explored.add((xx, yy))
                    color = (150, 150, 165, 255) if self.grid[yy][xx] == 0 else (45, 45, 60, 255)
                    pygame.draw.rect(self.minimap, color, (xx * 3, yy * 3, 3, 3))

    # ==============================================================
    #   HAR FRAME KA UPDATE
    # ==============================================================
    def update(self, keys):
        self.time += 1
        hero = self.hero

        # ---- hero chalna ----
        dx = 0
        dy = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += 1
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += 1
        hero.moving = (dx != 0 or dy != 0)
        if hero.moving:
            if dx != 0:
                hero.facing = "right" if dx > 0 else "left"
            else:
                hero.facing = "down" if dy > 0 else "up"
            speed = 3 if (dx == 0 or dy == 0) else 2
            self.move_hero(dx * speed, dy * speed)
            hero.frame += 1 / 8          # tumhari ANIMATION_SPEED = 8 jaisi
            if hero.frame >= 4:
                hero.frame = 0.0
        else:
            hero.frame = 0.0

        # ---- timers ----
        if hero.hurt_timer > 0:
            hero.hurt_timer -= 1
        if hero.attack_timer > 0:
            hero.attack_timer -= 1
        if hero.attack_cooldown > 0:
            hero.attack_cooldown -= 1
        if self.shake > 0:
            self.shake -= 1
        if self.flash > 0:
            self.flash -= 1
        if self.message_timer > 0:
            self.message_timer -= 1
        if self.exit_hint_timer > 0:
            self.exit_hint_timer -= 1

        self.explore()
        attack_rect = hero.attack_rect()

        # ---- traps ----
        for trap in self.traps:
            trap.update()
            if trap.is_up() and hero.rect.colliderect(trap.rect):
                self.hurt_hero(1)

        # ---- monsters ----
        for m in self.monsters:
            m.update()
            if m.rect.colliderect(hero.rect):
                self.hurt_hero(1)
            if attack_rect and m not in hero.hit_list and attack_rect.colliderect(m.rect):
                hero.hit_list.append(m)
                play_sound("attack")
                if m.hit(hero.attack_damage):
                    self.stats["kills"] += 1
                    self.stats["score"] += 20
                    if random.random() < 0.4:                 # kabhi-kabhi coin gira dete hain
                        self.coins.append(Item("coin", m.rect.centerx, m.rect.centery, value=1))
        self.monsters = [m for m in self.monsters if m.alive]

        # ---- boss ----
        if self.boss is not None and not self.boss.dead:
            damage = self.boss.update(hero.rect, self.walls_near(self.boss.rect))
            if damage:
                self.hurt_hero(damage)
            if attack_rect and "boss" not in hero.hit_list and attack_rect.colliderect(self.boss.rect):
                hero.hit_list.append("boss")
                self.boss.take_damage(hero.attack_damage)
                play_sound("attack")
                if self.boss.dead:
                    self.chest = LootChest(self.boss.rect.centerx, self.boss.rect.centery)
                    self.stats["score"] += 300
                    self.say("Dark Lord haar gaya! Ab khazane ka chest kholo!", 300)
                    play_sound("win")
        if self.chest is not None and self.chest.touched(hero.rect):
            return "won"

        # ---- cheezein uthana ----
        for coin in self.coins[:]:
            if hero.rect.colliderect(coin.rect):
                self.coins.remove(coin)
                self.stats["coins"] += coin.value
                self.stats["score"] += coin.value * 10
                play_sound("coin")
        for orb in self.orbs[:]:
            if hero.rect.colliderect(orb.rect):
                self.orbs.remove(orb)
                self.torch = min(100.0, self.torch + ORB_REFILL)
                self.low_torch_warned = False
                self.stats["score"] += 15
                self.say("Torch Energy Refilled!", 90)
                play_sound("orb")
        for heart in self.hearts[:]:
            if hero.rect.colliderect(heart.rect):
                if hero.health < hero.max_health:
                    self.hearts.remove(heart)
                    hero.health += 1
                    self.say("Ek life wapas mili!", 90)
                    play_sound("heart")
        if self.key_item and hero.rect.colliderect(self.key_item.rect):
            self.key_item = None
            self.has_key = True
            self.stats["score"] += 25
            self.say("Chaabi mil gayi! Ab exit darwaze par jao.", 180)
            play_sound("key")

        # ---- mashaal dheere-dheere kam hoti hai ----
        self.torch = max(0.0, self.torch - TORCH_DRAIN)
        if self.torch < 20 and not self.low_torch_warned:
            self.low_torch_warned = True
            self.say("Torch bujhne wali hai! Energy orb dhundo.", 150)
        if self.torch <= 0 and hero.hurt_timer == 0:
            # tumhara rule: energy khatam to ek life jati hai, torch phir bhar jati hai
            self.hurt_hero(1)
            self.torch = 100.0
            self.low_torch_warned = False
            self.say("Energy khatam! Life lost!", 150)

        # ---- exit darwaza ----
        if self.exit_rect and hero.rect.colliderect(self.exit_rect):
            if self.has_key:
                return "complete"
            if self.exit_hint_timer == 0:
                self.say("Darwaza band hai! Pehle chaabi dhundo.", 150)
                self.exit_hint_timer = 150

        # ---- haar gaye? ----
        if hero.health <= 0:
            return "dead"
        return None

    # ==============================================================
    #   ROSHNI (DARKNESS)
    # ==============================================================
    def get_light_mask(self, radius):
        radius = int(radius // 8 * 8)
        if radius not in self.light_cache:
            size = radius * 2
            mask = pygame.Surface((size, size), pygame.SRCALPHA)
            steps = 24
            ring = max(1, radius // steps)
            for i in range(steps):
                r = radius - i * ring
                alpha = int(225 * ((i + 1) / steps) ** 0.9)
                pygame.draw.circle(mask, (0, 0, 0, alpha), (radius, radius), r)
            self.light_cache[radius] = mask
        return self.light_cache[radius]

    def draw_darkness(self, screen, cam_x, cam_y):
        radius = 90 + 170 * (self.torch / 100.0) + self.torch_bonus
        if self.level_no == BOSS_LEVEL:
            radius += 30
        radius += math.sin(self.time * 0.15) * 4              # mashaal thodi jhilmilati hai
        self.dark.fill((0, 0, 0, 225))
        mask = self.get_light_mask(radius)
        hx = self.hero.rect.centerx - cam_x
        hy = self.hero.rect.centery - cam_y
        self.dark.blit(mask, (hx - mask.get_width() // 2, hy - mask.get_height() // 2),
                       special_flags=pygame.BLEND_RGBA_SUB)

        # chaabi aur orbs apni halki roshni dete hain (door se dikh jayein)
        small = self.get_light_mask(56)
        glowing = list(self.orbs)
        if self.key_item:
            glowing.append(self.key_item)
        for item in glowing:
            gx = item.rect.centerx - cam_x
            gy = item.rect.centery - cam_y
            if -60 < gx < SCREEN_W + 60 and -60 < gy < SCREEN_H + 60:
                self.dark.blit(small, (gx - small.get_width() // 2, gy - small.get_height() // 2),
                               special_flags=pygame.BLEND_RGBA_SUB)
        screen.blit(self.dark, (0, 0))

    # ==============================================================
    #   SCREEN PAR BANANA
    # ==============================================================
    def draw_exit(self, screen, cam_x, cam_y):
        if not self.exit_rect:
            return
        x = self.exit_rect.x - cam_x
        y = self.exit_rect.y - cam_y
        img = self.assets.exit_open if self.has_key else self.assets.exit_closed
        if img:
            screen.blit(img, (x, y - 16))
            return
        pygame.draw.rect(screen, (70, 52, 40), (x + 2, y - 10, TILE - 4, TILE + 10),
                         border_top_left_radius=22, border_top_right_radius=22)
        inner = (255, 225, 130) if self.has_key else (95, 62, 40)
        pygame.draw.rect(screen, inner, (x + 8, y - 2, TILE - 16, TILE - 4),
                         border_top_left_radius=16, border_top_right_radius=16)
        if not self.has_key:
            pygame.draw.rect(screen, (255, 215, 0), (x + TILE // 2 - 5, y + 18, 10, 9))
            pygame.draw.circle(screen, (255, 215, 0), (x + TILE // 2, y + 17), 4, 2)

    def draw_hud(self, screen):
        hero = self.hero
        # --- hearts (health) ---
        for i in range(hero.max_health):
            draw_heart(screen, 28 + i * 34, 28, 13, i < hero.health)

        # --- mashaal ki bar ---
        draw_text(screen, "Mashaal", 14, (255, 200, 120), 16, 50)
        pygame.draw.rect(screen, (40, 25, 10), (16, 70, 140, 10))
        pygame.draw.rect(screen, (255, 160, 40), (16, 70, int(140 * self.torch / 100.0), 10))
        pygame.draw.rect(screen, (200, 150, 90), (16, 70, 140, 10), 1)

        # --- coins aur chaabi ---
        pygame.draw.circle(screen, (255, 215, 0), (26, 100), 9)
        pygame.draw.circle(screen, (180, 140, 0), (26, 100), 9, 2)
        draw_text(screen, "x " + str(self.stats["coins"]), 20, (255, 235, 150), 42, 89, bold=True)
        draw_text(screen, "Score: " + str(self.stats["score"]), 18, (255, 255, 255), 100, 91)
        if self.has_key:
            pygame.draw.circle(screen, (255, 215, 0), (26, 126), 7)
            pygame.draw.rect(screen, (255, 215, 0), (30, 124, 16, 4))
            pygame.draw.rect(screen, (255, 215, 0), (40, 127, 3, 6))
            draw_text(screen, "Key: YES", 16, (255, 170, 60), 56, 118)
        elif self.data.key_tile:
            draw_text(screen, "Key: NO", 16, (170, 170, 180), 16, 118)

        # --- level ka naam ---
        draw_text(screen, "Level " + str(self.level_no) + "/" + str(TOTAL_LEVELS) + " - " + LEVEL_NAMES[self.level_no],
                  14, (200, 200, 215), 16, 144)

        # --- minimap (upar daayein kone mein) ---
        mw, mh = self.minimap.get_size()
        mx = SCREEN_W - mw - 12
        my = 12
        screen.blit(self.minimap, (mx, my))
        pygame.draw.rect(screen, (200, 200, 215), (mx - 1, my - 1, mw + 2, mh + 2), 1)
        hx = mx + self.hero.rect.centerx * 3 // TILE
        hy = my + self.hero.rect.centery * 3 // TILE
        pygame.draw.circle(screen, (255, 230, 60), (hx, hy), 3)
        if self.exit_rect and (self.data.exit_tile in self.explored):
            ex = mx + self.exit_rect.centerx * 3 // TILE
            ey = my + self.exit_rect.centery * 3 // TILE
            pygame.draw.circle(screen, (80, 255, 120), (ex, ey), 3)

        # --- boss ki health bar (jab paas ho) ---
        if self.boss and not self.boss.dead:
            bx = self.boss.rect.centerx - self.hero.rect.centerx
            by = self.boss.rect.centery - self.hero.rect.centery
            if math.hypot(bx, by) < 650 or self.boss.state != "patrol":
                self.boss.draw_health_bar(screen)

        # --- neeche message ---
        if self.message_timer > 0:
            draw_text(screen, self.message, 22, (255, 255, 255), SCREEN_W // 2, SCREEN_H - 60, center=True, bold=True)

    def draw(self, screen):
        hero = self.hero

        # ---- camera: hero ko beech mein rakho, map ke bahar na jao ----
        cam_x = hero.rect.centerx - SCREEN_W // 2
        cam_y = hero.rect.centery - SCREEN_H // 2
        if self.shake > 0:
            cam_x += random.randint(-4, 4)
            cam_y += random.randint(-4, 4)
        cam_x = max(0, min(cam_x, self.map_w - SCREEN_W))
        cam_y = max(0, min(cam_y, self.map_h - SCREEN_H))
        view = pygame.Rect(cam_x - 60, cam_y - 60, SCREEN_W + 120, SCREEN_H + 120)

        # ---- map ----
        screen.blit(self.map_surface, (0, 0), pygame.Rect(cam_x, cam_y, SCREEN_W, SCREEN_H))

        # ---- cheezein (sirf jo screen par hain) ----
        for trap in self.traps:
            if view.colliderect(trap.rect):
                trap.draw(screen, cam_x, cam_y)
        if self.exit_rect and view.colliderect(self.exit_rect):
            self.draw_exit(screen, cam_x, cam_y)
        for item in self.coins + self.orbs + self.hearts + ([self.key_item] if self.key_item else []):
            if view.colliderect(item.rect):
                item.draw(screen, cam_x, cam_y, self.time, self.assets)
        if self.chest:
            self.chest.draw(screen, cam_x, cam_y)
        for m in self.monsters:
            if view.colliderect(m.rect):
                m.draw(screen, cam_x, cam_y, self.time, self.assets)
        if self.boss:
            self.boss.draw(screen, cam_x, cam_y)
        hero.draw(screen, cam_x, cam_y, self.assets)

        # ---- andhera, phir HUD ----
        self.draw_darkness(screen, cam_x, cam_y)

        if self.flash > 0:
            red = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
            red.fill((200, 0, 0, self.flash * 5))
            screen.blit(red, (0, 0))

        self.draw_hud(screen)

    # ==============================================================
    #   LEVEL KA LOOP
    # ==============================================================
    def run(self, screen, clock):
        """Level khelta hai. Lautata hai: complete / dead / won / menu / quit"""
        while True:
            clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_SPACE, pygame.K_j, pygame.K_z):
                        if self.hero.start_attack():
                            play_sound("attack")
                    if event.key in (pygame.K_ESCAPE, pygame.K_p):
                        choice = pause_screen(screen, clock)
                        if choice != "resume":
                            return choice

            result = self.update(pygame.key.get_pressed())
            self.draw(screen)
            pygame.display.flip()
            if result:
                return result


# ==================================================================
#   PAUSE, GAME OVER AUR BAAKI SCREENS
# ==================================================================
def pause_screen(screen, clock):
    snapshot = screen.copy()
    overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_p, pygame.K_RETURN):
                    return "resume"
                if event.key == pygame.K_m:
                    return "menu"
        screen.blit(snapshot, (0, 0))
        screen.blit(overlay, (0, 0))
        draw_text(screen, "PAUSE", 56, (255, 255, 255), SCREEN_W // 2, 190, center=True, bold=True)
        draw_text(screen, "ESC ya ENTER: wapas khelo", 22, (220, 220, 230), SCREEN_W // 2, 280, center=True)
        draw_text(screen, "M: main menu par jao", 22, (220, 220, 230), SCREEN_W // 2, 315, center=True)
        pygame.display.flip()


def show_card(screen, clock, title, lines, title_color=(255, 255, 255), seconds=None, wait_for=None):
    """Ek card dikhata hai (level shuru, game over, jeet...).
    seconds de do to apne aap aage badhega. wait_for mein keys do to bas wahi keys chalengi.
    Lautata hai: 'quit', 'timeout' ya dabayi gayi key."""
    start = pygame.time.get_ticks()
    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                if wait_for is None or event.key in wait_for:
                    return event.key
        if seconds is not None and pygame.time.get_ticks() - start >= seconds * 1000:
            return "timeout"

        screen.fill((10, 8, 16))
        draw_text(screen, title, 64, title_color, SCREEN_W // 2, 170, center=True, bold=True)
        y = 275
        for line in lines:
            draw_text(screen, line, 24, (215, 215, 230), SCREEN_W // 2, y, center=True)
            y += 38
        pygame.display.flip()


# ==================================================================
#   POORA GAME (menu isi ko call karega)
# ==================================================================
def run_game(screen, clock, start_level=1, max_health=5, attack_damage=12, torch_bonus=0, sound_on=True):
    """Poora game khelta hai.
    max_health, attack_damage, torch_bonus ko shop se badha sakte ho.
    sound_on: settings wale Sound toggle ki value."""
    global SOUND_ON
    SOUND_ON = sound_on
    assets = Assets()
    stats = {"result": "menu", "level": start_level, "coins": 0, "kills": 0, "deaths": 0, "score": 0}
    health = max_health
    level_no = start_level

    while True:
        stats["level"] = level_no

        # ---- level ka intro card ----
        intro = show_card(screen, clock, "LEVEL " + str(level_no),
                          [LEVEL_NAMES[level_no], "", LEVEL_TIPS[level_no]],
                          title_color=(255, 215, 120), seconds=3.0)
        if intro == "quit":
            stats["result"] = "quit"
            return stats

        # ---- level khelo ----
        play = LevelPlay(level_no, health, max_health, attack_damage, torch_bonus, assets, stats)
        outcome = play.run(screen, clock)

        if outcome == "quit":
            stats["result"] = "quit"
            return stats

        if outcome == "menu":
            stats["result"] = "menu"
            return stats

        if outcome == "dead":
            stats["deaths"] += 1
            key = show_card(screen, clock, "GAME OVER",
                            ["Hero andhere mein kho gaya...", "",
                             "Final Score: " + str(stats["score"]), "",
                             "R dabao: yehi level dobara", "ESC dabao: main menu"],
                            title_color=(220, 60, 60), wait_for=[pygame.K_r, pygame.K_ESCAPE])
            if key == "quit":
                stats["result"] = "quit"
                return stats
            if key == pygame.K_r:
                health = max_health           # level dobara, poori life ke saath
                continue
            stats["result"] = "dead"
            return stats

        if outcome == "complete":
            health = min(max_health, play.hero.health + 1)       # level jeetne par ek life bonus
            stats["score"] += 50
            key = show_card(screen, clock, "LEVEL PAAR!",
                            ["Score: " + str(stats["score"]),
                             "Coins abhi tak: " + str(stats["coins"]),
                             "Monsters maare: " + str(stats["kills"]), "",
                             "Koi bhi key dabao"],
                            title_color=(120, 255, 150))
            if key == "quit":
                stats["result"] = "quit"
                return stats
            level_no += 1
            continue

        if outcome == "won":
            stats["score"] += play.hero.health * 50              # bachi hui life ka bonus
            show_card(screen, clock, "TUM JEET GAYE!",
                      ["Tumne Dark Lord ko haraa diya aur khazana jeet liya!", "",
                       "Final Score: " + str(stats["score"]), "",
                       "Coins: " + str(stats["coins"]) + "    Monsters: " + str(stats["kills"]) +
                       "    Haar: " + str(stats["deaths"]), "",
                       "Koi bhi key dabao"],
                      title_color=(255, 215, 0))
            stats["result"] = "won"
            return stats


# ==================================================================
#   SEEDHA CHALANE PAR (bina menu ke test karne ke liye)
# ==================================================================
if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))     # assets folder sahi mile
    pygame.init()
    pygame.display.set_caption("Hero in Dark")
    window = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    game_clock = pygame.time.Clock()
    final = run_game(window, game_clock)
    print("Game khatam:", final)
    pygame.quit()
