# =====================================================================
#  dungeon.py  -  Hero in Dark ka asli game
#
#  Is file mein:
#    1. settings aur LEVELS ki table
#    2. chhote helper (rang, text, awaaz, images)
#    3. random dungeon banane ka code (rooms + raaste + cheezein)
#    4. game ki cheezein: Pickup, Spikes, Monster, Hero
#    5. LevelRun  = ek level khelna (update, andhera, drawing, loop)
#    6. pause / card screens aur run_game()
#
#  Menu se game aise chalta hai:
#       from dungeon import run_game
#       result = run_game(screen, clock, sound_on=True)
#  result ek dictionary hai:
#       {"result": "won" / "dead" / "menu" / "quit",
#        "level": 7, "coins": 85, "kills": 12, "deaths": 1, "score": 900}
#
#  Bina menu ke test karna ho to:   python dungeon.py
# =====================================================================
import math
import os
import random
from collections import deque
from dataclasses import dataclass, field

import pygame

from boss import Boss, LootChest


# =====================================================================
#  1. SETTINGS
# =====================================================================
SCREEN_W = 900
SCREEN_H = 600
TILE = 48                  # map ka ek dibba kitne pixel ka hai
FPS = 60
TOTAL_LEVELS = 7
BOSS_LEVEL = 7

TORCH_DRAIN = 1.8 / FPS    # har frame itni torch energy kam hoti hai (100 = lagbhag 55 second)
ORB_REFILL = 50            # torch pickup se itni energy wapas aati hai

FACES = ("down", "up", "left", "right")
FACE_VECTOR = {"down": (0, 1), "up": (0, -1), "left": (-1, 0), "right": (1, 0)}

# Har level ki saari settings ek jagah.
#   size      = map ka size (columns, rows)
#   rooms     = kitne rooms
#   room_size = (min chaudai, max chaudai, min unchai, max unchai)
#   floor/wall = us level ke rang
LEVELS = {
    1: {"name": "Andheri Kothri", "size": (28, 20), "rooms": 5, "room_size": (5, 8, 5, 6),
        "floor": (70, 66, 60), "wall": (98, 92, 84),
        "tip": "Chalna: Arrow keys ya WASD   |   Attack: SPACE   |   Pause: ESC"},
    2: {"name": "Toota Hua Raasta", "size": (32, 22), "rooms": 5, "room_size": (5, 8, 5, 6),
        "floor": (68, 64, 62), "wall": (96, 88, 80),
        "tip": "Chaabi dhundo, tabhi exit darwaza khulega!"},
    3: {"name": "Chamakdar Gufa", "size": (36, 26), "rooms": 6, "room_size": (6, 9, 5, 7),
        "floor": (52, 60, 74), "wall": (74, 84, 104),
        "tip": "Traps ke kaante thodi der baad upar aate hain, dhyan se!"},
    4: {"name": "Zehreeli Surang", "size": (40, 28), "rooms": 7, "room_size": (6, 10, 5, 7),
        "floor": (50, 70, 62), "wall": (70, 98, 86),
        "tip": "Torch ke orb uthao, warna roshni kam ho jayegi."},
    5: {"name": "Bhootiya Galiyara", "size": (44, 30), "rooms": 8, "room_size": (6, 11, 5, 8),
        "floor": (78, 52, 52), "wall": (112, 74, 70),
        "tip": "Monsters ko do baar maaro, phir wo gir jayenge."},
    6: {"name": "Raja Ka Kaidkhana", "size": (48, 34), "rooms": 9, "room_size": (6, 11, 5, 8),
        "floor": (70, 46, 60), "wall": (104, 66, 88),
        "tip": "Bas ek level aur... aage Dark Lord intezaar kar raha hai."},
    7: {"name": "Dark Lord Ka Darbar", "size": (52, 36), "rooms": 10, "room_size": (6, 11, 5, 8),
        "floor": (52, 40, 76), "wall": (80, 60, 118),
        "tip": "Dark Lord ko haraao aur khazane ka chest kholo!"},
}


# =====================================================================
#  2. CHHOTE HELPER
# =====================================================================
def shade(color, amount):
    """Rang ko halka (amount +) ya gehra (amount -) karo."""
    return tuple(max(0, min(255, c + amount)) for c in color)


def tile_center(tx, ty):
    """Tile number se uske beech ka pixel."""
    return tx * TILE + TILE // 2, ty * TILE + TILE // 2


def load_image(path, size=None):
    """Image load karo. File na mile to None (game phir bhi chalega)."""
    if not os.path.exists(path):
        return None
    try:
        picture = pygame.image.load(path).convert_alpha()
    except pygame.error:
        return None
    if size is not None:
        picture = pygame.transform.smoothscale(picture, size)
    return picture


_fonts = {}


def font_for(size, bold=False):
    if (size, bold) not in _fonts:
        _fonts[(size, bold)] = pygame.font.SysFont("arial", size, bold=bold)
    return _fonts[(size, bold)]


def write(surface, text, size, color, x, y, center=False, bold=False):
    """Text likho. Peeche kaala saaya hota hai taaki saaf padha jaye."""
    font = font_for(size, bold)
    shadow = font.render(text, True, (0, 0, 0))
    words = font.render(text, True, color)
    if center:
        x -= words.get_width() // 2
    surface.blit(shadow, (x + 2, y + 2))
    surface.blit(words, (x, y))


def draw_heart(surface, cx, cy, r, filled):
    color = (225, 40, 60) if filled else (70, 30, 40)
    for side in (-1, 1):
        pygame.draw.circle(surface, color, (int(cx + side * r * 0.5), int(cy - r * 0.3)), int(r * 0.58))
    pygame.draw.polygon(surface, color, [(cx - r * 1.04, cy - r * 0.05),
                                         (cx + r * 1.04, cy - r * 0.05),
                                         (cx, cy + r * 1.05)])
    if filled:
        pygame.draw.circle(surface, (255, 150, 160), (int(cx - r * 0.6), int(cy - r * 0.45)), max(1, int(r * 0.18)))


class SoundBank:
    """assets/sounds/ mein coin.wav, hurt.wav, attack.wav ... rakho to bajengi.
    Na ho to game chup-chaap chalta hai."""

    def __init__(self):
        self.enabled = True
        self.cache = {}

    def load(self, name):
        for ext in (".wav", ".ogg", ".mp3"):
            path = os.path.join("assets", "sounds", name + ext)
            if os.path.exists(path):
                try:
                    return pygame.mixer.Sound(path)
                except pygame.error:
                    return None
        return None

    def play(self, name):
        if not self.enabled:
            return
        if name not in self.cache:
            self.cache[name] = self.load(name)
        if self.cache[name] is not None:
            self.cache[name].play()


sounds = SoundBank()


# ---------------------------------------------------------------------
#  Images
# ---------------------------------------------------------------------
def numbered_images(folders, pattern, count, size):
    """pattern jaise 'frame_{:02d}.png'. Ek bhi file kam ho to khaali list."""
    folder = next((f for f in folders if os.path.isdir(f)), folders[0])
    images = []
    for number in range(1, count + 1):
        picture = load_image(os.path.join(folder, pattern.format(number)), size)
        if picture is None:
            return []
        images.append(picture)
    return images


def monster_walk_frames(folder, count, height):
    """{"down": [...], "up": [...], ...} ya None agar images poori nahi hain."""
    frames = {}
    for face in FACES:
        frames[face] = []
        for number in range(1, count + 1):
            picture = load_image(os.path.join(folder, f"walk_{face}_{number}.png"))
            if picture is None:
                return None
            width = int(picture.get_width() * height / picture.get_height())
            frames[face].append(pygame.transform.smoothscale(picture, (width, height)))
    return frames


class Assets:
    """Saari images ek jagah. Jo image nahi milti wo None ya khaali rehti hai
    aur game uski jagah khud shapes bana deta hai."""

    def __init__(self):
        self.wall = load_image("assets/tiles/wall.png", (TILE, TILE))
        self.floor = load_image("assets/tiles/floor.png", (TILE, TILE))

        # coin ke 4 frames, teen size mein (chhota, beech wala, bada)
        self.coin_frames = {}
        raw = numbered_images(["assets/items"], "coin_{}.png", 4, (28, 28))
        for value, side in ((1, 22), (2, 28), (5, 36)):
            self.coin_frames[value] = [pygame.transform.smoothscale(p, (side, side)) for p in raw]

        self.key = load_image("assets/items/key.png", (36, 36))
        self.orb = load_image("assets/items/orb.png", (32, 32))
        self.heart = load_image("assets/items/heart.png", (32, 32))
        self.exit_closed = load_image("assets/door/exit_closed.png", (TILE, TILE + 16))
        self.exit_open = load_image("assets/door/exit_open.png", (TILE, TILE + 16))

        # player ke 16 frames: 4 directions x 4 frames (down, up, left, right)
        frames = numbered_images(["assets/player", "assets/Player"], "frame_{:02d}.png", 16, (72, 48))
        self.player = [frames[i * 4:(i + 1) * 4] for i in range(4)] if frames else None

        # torch pickup ke 4 frames
        self.torch = numbered_images(["assets/torch", "assets/Torch"], "torch_frame_{:02d}.png", 4, (34, 34))

        self.monster = monster_walk_frames("assets/monster", 4, 52)


# =====================================================================
#  3. RANDOM DUNGEON BANANA
#     grid mein 1 = deewar, 0 = zameen. Room = (x, y, chaudai, unchai)
# =====================================================================
@dataclass
class Layout:
    cols: int
    rows: int
    grid: list
    rooms: list
    boss_room: tuple = None
    start: tuple = (0, 0)
    exit: tuple = None
    key: tuple = None
    coins: list = field(default_factory=list)       # (tx, ty, value)
    traps: list = field(default_factory=list)       # (tx, ty)
    orbs: list = field(default_factory=list)
    hearts: list = field(default_factory=list)
    patrols: list = field(default_factory=list)     # (pixel a, pixel b)


def center_of(room):
    x, y, w, h = room
    return x + w // 2, y + h // 2


def too_close(a, b, gap=2):
    """Do rooms ek doosre ke itne paas hain ki chipak jayein?"""
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    apart_x = ax + aw + gap <= bx or bx + bw + gap <= ax
    apart_y = ay + ah + gap <= by or by + bh + gap <= ay
    return not (apart_x or apart_y)


def try_room(rooms, w, h, cols, rows):
    """Random jagah room rakhne ki ek koshish. Doosre room se takraye to None."""
    x = random.randint(2, cols - w - 3)
    y = random.randint(2, rows - h - 3)
    room = (x, y, w, h)
    if any(too_close(room, other) for other in rooms):
        return None
    return room


def carve_room(grid, room):
    x, y, w, h = room
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            grid[yy][xx] = 0


def straight(a, b):
    """a se b tak ginti (upar ya neeche dono taraf)."""
    step = 1 if b >= a else -1
    return range(a, b + step, step)


def carve_path(grid, start, end):
    """Do jagah ke beech 2 tile chauda raasta: pehle seedha, phir mud kar."""
    rows, cols = len(grid), len(grid[0])
    (x1, y1), (x2, y2) = start, end

    def dig(x, y):
        for yy in (y, y + 1):
            for xx in (x, x + 1):
                if 1 <= xx <= cols - 2 and 1 <= yy <= rows - 2:
                    grid[yy][xx] = 0

    for x in straight(x1, x2):
        dig(x, y1)
    for y in straight(y1, y2):
        dig(x2, y)


def distances_from(grid, start):
    """start se har zameen wale tile tak kitne kadam. (Raasta hai ya nahi, yahi se pata chalta hai.)"""
    rows, cols = len(grid), len(grid[0])
    steps = {start: 0}
    waiting = deque([start])
    while waiting:
        x, y = waiting.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < cols and 0 <= ny < rows and grid[ny][nx] == 0 and (nx, ny) not in steps:
                steps[(nx, ny)] = steps[(x, y)] + 1
                waiting.append((nx, ny))
    return steps


def free_tile(room, used):
    """Room ke andar ek khaali tile chuno aur use 'used' mein likh do."""
    x, y, w, h = room
    for _ in range(40):
        tile = (random.randint(x + 1, x + w - 2), random.randint(y + 1, y + h - 2))
        if tile not in used:
            used.add(tile)
            return tile
    return None


def patrol_for(room):
    """Monster ke liye do points (pixel mein), jinke beech wo aata-jata hai."""
    x, y, w, h = room
    cx = random.randint(x + 1, x + w - 2)
    cy = random.randint(y + 1, y + h - 2)
    if random.random() < 0.5:
        return tile_center(max(x, cx - 3), cy), tile_center(min(x + w - 1, cx + 3), cy)
    return tile_center(cx, max(y, cy - 3)), tile_center(cx, min(y + h - 1, cy + 3))


def place_many(count, rooms, used):
    """count cheezein random rooms mein rakho, tiles ki list lautao."""
    tiles = []
    for _ in range(count):
        tile = free_tile(random.choice(rooms), used)
        if tile:
            tiles.append(tile)
    return tiles


def build_layout(level_no):
    """Ek koshish. Kuch galat nikla to None."""
    info = LEVELS[level_no]
    cols, rows = info["size"]
    grid = [[1] * cols for _ in range(rows)]
    rooms = []
    boss_room = None

    # Level 7: sabse pehle bada darbaar (boss ka room)
    if level_no == BOSS_LEVEL:
        for _ in range(100):
            boss_room = try_room(rooms, 12, 9, cols, rows)
            if boss_room:
                break
        if not boss_room:
            return None
        rooms.append(boss_room)

    # baaki rooms
    min_w, max_w, min_h, max_h = info["room_size"]
    tries = 0
    while len(rooms) < info["rooms"] and tries < 400:
        tries += 1
        room = try_room(rooms, random.randint(min_w, max_w), random.randint(min_h, max_h), cols, rows)
        if room:
            rooms.append(room)
    if len(rooms) < 4:
        return None
    for room in rooms:
        carve_room(grid, room)

    # har naye room ko sabse paas wale purane room se jodo
    for i in range(1, len(rooms)):
        cx, cy = center_of(rooms[i])
        nearest = min(rooms[:i], key=lambda r: abs(center_of(r)[0] - cx) + abs(center_of(r)[1] - cy))
        carve_path(grid, center_of(rooms[i]), center_of(nearest))

    # do extra raaste, taaki ghoom kar wapas aa sako
    for _ in range(2):
        a, b = random.sample(rooms, 2)
        carve_path(grid, center_of(a), center_of(b))

    layout = Layout(cols, rows, grid, rooms, boss_room)

    # start, exit aur chaabi kahan hogi
    if level_no == BOSS_LEVEL:
        from_boss = distances_from(grid, center_of(boss_room))
        others = [r for r in rooms if r != boss_room]
        if any(center_of(r) not in from_boss for r in others):
            return None
        start_room = max(others, key=lambda r: from_boss[center_of(r)])
        key_room = None
    else:
        start_room = rooms[0]
        from_start = distances_from(grid, center_of(start_room))
        if any(center_of(r) not in from_start for r in rooms):
            return None                 # koi room tak raasta nahi: dobara banao
        exit_room = max(rooms, key=lambda r: from_start[center_of(r)])
        key_room = random.choice([r for r in rooms if r not in (start_room, exit_room)])
        layout.exit = center_of(exit_room)

    layout.start = center_of(start_room)

    # 'used' mein wo tiles hain jahan kuch rakha ja chuka hai (ya rakhna mana hai)
    used = set()
    sx, sy = layout.start
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            used.add((sx + dx, sy + dy))
    if layout.exit:
        used.add(layout.exit)
    if key_room:
        layout.key = free_tile(key_room, used)
        if layout.key is None:
            return None                 # chaabi nahi rakh paye: map dobara banao

    not_start = [r for r in rooms if r != start_room]
    no_boss = [r for r in not_start if r != boss_room]

    for tx, ty in place_many(12 + level_no * 4, rooms, used):
        layout.coins.append((tx, ty, random.choices([1, 2, 5], [70, 22, 8])[0]))
    layout.traps = place_many(3 + level_no * 2, no_boss, used)
    layout.orbs = place_many(2 + level_no // 2, not_start, used)
    hearts = 3 if level_no == BOSS_LEVEL else (1 if level_no < 4 else 2)
    layout.hearts = place_many(hearts, not_start, used)

    for room in no_boss:
        for _ in range(random.randint(1, min(2, 1 + level_no // 3))):
            layout.patrols.append(patrol_for(room))
    return layout


def make_layout(level_no):
    for _ in range(80):
        layout = build_layout(level_no)
        if layout is not None:
            return layout
    raise RuntimeError("Level nahi ban paya, dobara try karo")


# ---------------------------------------------------------------------
#  Map ki picture: poora map ek baar banate hain, phir bas uska hissa dikhate hain
# ---------------------------------------------------------------------
def is_floor(grid, x, y):
    return 0 <= y < len(grid) and 0 <= x < len(grid[0]) and grid[y][x] == 0


def near_floor(grid, x, y):
    return any(is_floor(grid, x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1))


def paint_wall(surf, px, py, base, floor_above, floor_below, assets):
    if assets.wall:
        surf.blit(assets.wall, (px, py))
        return
    pygame.draw.rect(surf, shade(base, random.randint(-8, 8)), (px, py, TILE, TILE))
    line = shade(base, -32)
    for row in range(3):                                 # eent ki lines
        y = py + row * 16
        pygame.draw.line(surf, line, (px, y), (px + TILE - 1, y))
        for off in ((16, 40) if row % 2 == 0 else (4, 28)):
            pygame.draw.line(surf, line, (px + off, y), (px + off, y + 15))
    if floor_above:
        pygame.draw.rect(surf, shade(base, 25), (px, py, TILE, 4))
    if floor_below:
        pygame.draw.rect(surf, shade(base, 14), (px, py + TILE - 12, TILE, 12))
        pygame.draw.line(surf, shade(base, -50), (px, py + TILE - 1), (px + TILE, py + TILE - 1), 2)


def paint_floor(surf, px, py, base, assets):
    if assets.floor:
        surf.blit(assets.floor, (px, py))
        return
    color = shade(base, random.randint(-6, 6))
    pygame.draw.rect(surf, color, (px, py, TILE, TILE))
    pygame.draw.rect(surf, shade(color, -14), (px, py, TILE, TILE), 1)
    if random.random() < 0.18:                           # kabhi kabhi daraar
        x, y = px + random.randint(8, 30), py + random.randint(8, 30)
        pygame.draw.line(surf, shade(color, -28), (x, y), (x + random.randint(-8, 8), y + random.randint(4, 12)))
    if random.random() < 0.10:                           # chhota patthar
        pygame.draw.circle(surf, shade(color, 12), (px + random.randint(8, 40), py + random.randint(8, 40)), 2)


def paint_map(grid, level_no, assets):
    floor_color, wall_color = LEVELS[level_no]["floor"], LEVELS[level_no]["wall"]
    surf = pygame.Surface((len(grid[0]) * TILE, len(grid) * TILE))
    surf.fill((8, 8, 12))
    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            if cell == 0:
                paint_floor(surf, x * TILE, y * TILE, floor_color, assets)
            elif near_floor(grid, x, y):                 # gehri deewar kabhi dikhti nahi, chhod do
                paint_wall(surf, x * TILE, y * TILE, wall_color,
                           is_floor(grid, x, y - 1), is_floor(grid, x, y + 1), assets)
    return surf


# =====================================================================
#  4. GAME KI CHEEZEIN
# =====================================================================
class Pickup:
    """coin, key, orb (torch) ya heart: jo uthaya ja sakta hai."""

    COIN_COLORS = {1: (205, 127, 50), 2: (200, 200, 215), 5: (255, 215, 0)}
    COIN_RADIUS = {1: 8, 2: 10, 5: 13}

    def __init__(self, kind, x, y, value=0):
        self.kind = kind
        self.value = value
        self.rect = pygame.Rect(0, 0, 30, 30)
        self.rect.center = (x, y)
        self.phase = random.random() * 6.28

    def draw(self, screen, cam_x, cam_y, tick, assets):
        bob = math.sin(tick * 0.08 + self.phase) * 3             # halka upar-neeche
        cx = self.rect.centerx - cam_x
        cy = int(self.rect.centery - cam_y + bob)
        if self.kind == "coin":
            self.draw_coin(screen, cx, cy, tick, assets)
        elif self.kind == "key":
            self.draw_key(screen, cx, cy, assets)
        elif self.kind == "orb":
            self.draw_orb(screen, cx, cy, tick, assets)
        else:
            self.draw_heart(screen, cx, cy, assets)

    def blit_centered(self, screen, picture, cx, cy):
        screen.blit(picture, (cx - picture.get_width() // 2, cy - picture.get_height() // 2))

    def draw_coin(self, screen, cx, cy, tick, assets):
        frames = assets.coin_frames[self.value] if self.value in assets.coin_frames else []
        if frames:
            self.blit_centered(screen, frames[int(tick / 8 + self.phase) % len(frames)], cx, cy)
            return
        radius = self.COIN_RADIUS.get(self.value, 8)
        color = self.COIN_COLORS.get(self.value, (205, 127, 50))
        width = max(3, int(radius * 2 * abs(math.cos(tick * 0.07 + self.phase))))   # ghoomta hua sa
        box = (cx - width // 2, cy - radius, width, radius * 2)
        pygame.draw.ellipse(screen, color, box)
        pygame.draw.ellipse(screen, shade(color, -70), box, 2)

    def draw_key(self, screen, cx, cy, assets):
        pygame.draw.circle(screen, (255, 230, 120), (cx, cy), 22, 1)
        if assets.key:
            self.blit_centered(screen, assets.key, cx, cy)
            return
        gold = (255, 215, 0)
        pygame.draw.circle(screen, gold, (cx - 8, cy), 8)
        pygame.draw.circle(screen, (40, 30, 10), (cx - 8, cy), 3)
        pygame.draw.rect(screen, gold, (cx - 2, cy - 2, 18, 4))
        pygame.draw.rect(screen, gold, (cx + 9, cy + 2, 3, 7))
        pygame.draw.rect(screen, gold, (cx + 14, cy + 2, 3, 5))

    def draw_orb(self, screen, cx, cy, tick, assets):
        if assets.torch:
            self.blit_centered(screen, assets.torch[(tick // 5) % len(assets.torch)], cx, cy)
        elif assets.orb:
            self.blit_centered(screen, assets.orb, cx, cy)
        else:
            pulse = 9 + int(math.sin(tick * 0.12 + self.phase) * 2)
            pygame.draw.circle(screen, (255, 140, 30), (cx, cy), pulse + 4, 2)
            pygame.draw.circle(screen, (255, 175, 50), (cx, cy), pulse)
            pygame.draw.circle(screen, (255, 245, 170), (cx, cy), pulse // 2)

    def draw_heart(self, screen, cx, cy, assets):
        if assets.heart:
            self.blit_centered(screen, assets.heart, cx, cy)
        else:
            draw_heart(screen, cx, cy, 11, True)


class Spikes:
    """Kaante: thodi der neeche, phir chetavni (laal), phir upar. Upar hon tabhi chot lagti hai."""

    CYCLE = 130
    WARN_AT = 65
    UP_AT = 85

    def __init__(self, tx, ty):
        self.rect = pygame.Rect(tx * TILE + 4, ty * TILE + 4, TILE - 8, TILE - 8)
        self.timer = random.randint(0, self.CYCLE - 1)

    def update(self):
        self.timer = (self.timer + 1) % self.CYCLE

    def is_up(self):
        return self.timer >= self.UP_AT

    def draw(self, screen, cam_x, cam_y):
        r = self.rect.move(-cam_x, -cam_y)
        pygame.draw.rect(screen, (40, 36, 38), r)
        pygame.draw.rect(screen, (90, 82, 84), r, 2)
        if self.is_up():
            height, color = 18, (215, 215, 225)
        elif self.timer >= self.WARN_AT:
            height, color = 6, (200, 80, 70)
        else:
            height, color = 0, (70, 66, 68)
        for ox, oy in ((11, 12), (31, 12), (11, 32), (31, 32)):
            x, y = r.x + ox, r.y + oy
            if height == 0:
                pygame.draw.circle(screen, color, (x, y), 3)
            else:
                pygame.draw.polygon(screen, color, [(x - 5, y + 6), (x + 5, y + 6), (x, y + 6 - height)])


class Monster:
    """Do points ke beech aata-jata (patrol karta) hai."""

    def __init__(self, a, b, level_no, health):
        self.points = [a, b]
        self.goal = 1
        self.pos = [float(a[0]), float(a[1])]
        self.rect = pygame.Rect(0, 0, 30, 30)
        self.rect.center = a
        self.speed = 0.9 + level_no * 0.12
        self.level_no = level_no
        self.health = health
        self.hurt_timer = 0
        self.face = "down"
        self.frame = 0.0

    def update(self):
        gx, gy = self.points[self.goal]
        dx, dy = gx - self.pos[0], gy - self.pos[1]
        distance = math.hypot(dx, dy)
        if distance <= self.speed:
            self.goal = 1 - self.goal                    # pahunch gaye, ab wapas
        else:
            self.pos[0] += dx / distance * self.speed
            self.pos[1] += dy / distance * self.speed
            if abs(dx) > abs(dy):
                self.face = "right" if dx > 0 else "left"
            else:
                self.face = "down" if dy > 0 else "up"
        self.rect.center = (int(self.pos[0]), int(self.pos[1]))
        self.frame = (self.frame + 0.15) % 4
        if self.hurt_timer > 0:
            self.hurt_timer -= 1

    def hit(self, damage):
        """Chot lagi. Monster mar gaya to True."""
        self.health -= damage
        self.hurt_timer = 10
        return self.health <= 0

    def draw(self, screen, cam_x, cam_y, tick, assets):
        x = self.rect.centerx - cam_x
        y = self.rect.centery - cam_y
        if assets.monster:
            frames = assets.monster[self.face]
            picture = frames[int(self.frame) % len(frames)]
            if self.hurt_timer > 0:
                picture = picture.copy()
                picture.fill((120, 120, 120), special_flags=pygame.BLEND_RGB_ADD)
            screen.blit(picture, (x - picture.get_width() // 2, y - picture.get_height() + 18))
            return

        # image nahi mili: khud ka slime. Upar ke levels mein laal hota jata hai.
        mix = (self.level_no - 1) / 6.0
        color = (int(80 + 130 * mix), int(200 - 140 * mix), 90)
        if self.hurt_timer > 0:
            color = (255, 255, 255)
        bob = int(math.sin(tick * 0.2 + self.rect.x) * 3)
        body = (x - 16, y - 13 + bob, 32, 27)
        pygame.draw.ellipse(screen, (0, 0, 0), (x - 15, y + 8, 30, 10))
        pygame.draw.ellipse(screen, color, body)
        pygame.draw.ellipse(screen, shade(color, -50), body, 2)
        for ox in (-6, 6):
            pygame.draw.circle(screen, (255, 255, 255), (x + ox, y - 3 + bob), 5)
            vx, vy = FACE_VECTOR[self.face]
            pygame.draw.circle(screen, (20, 0, 0), (x + ox + vx * 2, y - 3 + bob + vy * 2), 2)


class Hero:
    def __init__(self, x, y, max_health, health, attack_damage):
        self.rect = pygame.Rect(0, 0, 26, 26)           # takrane wala dabba (image isse badi hai)
        self.rect.center = (x, y)
        self.max_health = max_health
        self.health = health
        self.attack_damage = attack_damage
        self.face = "down"
        self.moving = False
        self.frame = 0.0
        self.hurt_timer = 0            # chot ke baad itne frame bachav (90 = 1.5 second)
        self.attack_timer = 0          # attack kitni der tak lagta hai
        self.attack_cooldown = 0       # agla attack kab
        self.already_hit = []          # ek swing mein ek cheez ko ek hi baar chot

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
        self.already_hit = []
        return True

    def attack_area(self):
        """Talwar kahan tak pahunchti hai. Attack na chal raha ho to None."""
        if self.attack_timer <= 0:
            return None
        r = self.rect
        if self.face == "right":
            return pygame.Rect(r.right, r.centery - 26, 46, 52)
        if self.face == "left":
            return pygame.Rect(r.left - 46, r.centery - 26, 46, 52)
        if self.face == "up":
            return pygame.Rect(r.centerx - 26, r.top - 46, 52, 46)
        return pygame.Rect(r.centerx - 26, r.bottom, 52, 46)

    def draw(self, screen, cam_x, cam_y, assets):
        if self.hurt_timer > 0 and (self.hurt_timer // 5) % 2 == 0:
            return                                       # chot ke baad jhilmilata hai
        x = self.rect.centerx - cam_x
        y = self.rect.centery - cam_y

        if assets.player:
            picture = assets.player[FACES.index(self.face)][int(self.frame) % 4]
            screen.blit(picture, picture.get_rect(center=(x, y)))
        else:
            self.draw_knight(screen, x, y)
        self.draw_slash(screen, x, y)

    def draw_knight(self, screen, x, y):
        """Image na mile to chhota sa knight."""
        legs = 4 if (self.moving and int(self.frame) % 2 == 0) else (-4 if self.moving else 0)
        pygame.draw.ellipse(screen, (0, 0, 0), (x - 12, y + 9, 24, 8))
        pygame.draw.rect(screen, (50, 50, 70), (x - 8, y + 6, 6, 9 + legs // 2))
        pygame.draw.rect(screen, (50, 50, 70), (x + 2, y + 6, 6, 9 - legs // 2))
        pygame.draw.rect(screen, (60, 100, 205), (x - 10, y - 8, 20, 18))
        pygame.draw.rect(screen, (230, 190, 60), (x - 10, y + 3, 20, 3))
        pygame.draw.circle(screen, (240, 200, 160), (x, y - 14), 8)
        pygame.draw.rect(screen, (150, 150, 165), (x - 8, y - 23, 16, 7))
        eyes = {"down": (-3, 3), "left": (-4,), "right": (4,), "up": ()}[self.face]
        for ex in eyes:
            pygame.draw.circle(screen, (20, 20, 20), (x + ex, y - 13), 1)
        vx, vy = FACE_VECTOR[self.face]
        if self.attack_timer > 0:
            pygame.draw.line(screen, (230, 230, 240), (x + vx * 8, y + vy * 8), (x + vx * 36, y + vy * 36), 4)
        else:
            pygame.draw.line(screen, (200, 200, 215), (x + 13, y - 2), (x + 13, y + 12), 3)

    def draw_slash(self, screen, x, y):
        if self.attack_timer > 0:
            angle = {"right": 0.0, "up": math.pi / 2, "left": math.pi, "down": -math.pi / 2}[self.face]
            pygame.draw.arc(screen, (255, 255, 255), pygame.Rect(x - 42, y - 42, 84, 84),
                            angle - 0.9, angle + 0.9, 4)


# =====================================================================
#  5. EK LEVEL KHELNA
# =====================================================================
class LevelRun:
    def __init__(self, level_no, health, max_health, attack_damage, torch_bonus, assets, stats):
        self.level_no = level_no
        self.assets = assets
        self.stats = stats               # coins, kills, score yahin judte jaate hain
        self.torch_bonus = torch_bonus

        layout = make_layout(level_no)
        self.layout = layout
        self.grid = layout.grid
        self.map_w = layout.cols * TILE
        self.map_h = layout.rows * TILE
        self.map_picture = paint_map(layout.grid, level_no, assets)

        sx, sy = tile_center(*layout.start)
        self.hero = Hero(sx, sy, max_health, health, attack_damage)

        self.coins = [Pickup("coin", *tile_center(tx, ty), value=v) for tx, ty, v in layout.coins]
        self.orbs = [Pickup("orb", *tile_center(tx, ty)) for tx, ty in layout.orbs]
        self.hearts = [Pickup("heart", *tile_center(tx, ty)) for tx, ty in layout.hearts]
        self.key = Pickup("key", *tile_center(*layout.key)) if layout.key else None
        self.has_key = False
        self.spikes = [Spikes(tx, ty) for tx, ty in layout.traps]
        self.monsters = [Monster(a, b, level_no, 24) for a, b in layout.patrols]

        self.exit_rect = None
        if layout.exit:
            self.exit_rect = pygame.Rect(layout.exit[0] * TILE, layout.exit[1] * TILE, TILE, TILE)

        # boss sirf aakhri level mein
        self.boss = None
        self.chest = None
        if level_no == BOSS_LEVEL:
            bx, by = tile_center(*center_of(layout.boss_room))
            route = [(bx - 150, by), (bx, by - 100), (bx + 150, by), (bx, by + 100)]
            self.boss = Boss(bx, by, route, height=130, max_health=150)

        # andhera aur torch
        self.torch = 100.0
        self.dark = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        self.light_masks = {}

        # minimap (3 pixel ka ek tile)
        self.seen = set()
        self.minimap = pygame.Surface((layout.cols * 3, layout.rows * 3), pygame.SRCALPHA)
        self.minimap.fill((0, 0, 0, 120))
        self.last_tile = None

        self.tick = 0
        self.message = ""
        self.message_timer = 0
        self.shake = 0
        self.flash = 0
        self.door_hint_timer = 0
        self.torch_warned = False
        self.say("Level " + str(level_no) + ": " + LEVELS[level_no]["name"])

    def say(self, text, frames=150):
        self.message = text
        self.message_timer = frames

    # ----- deewar aur chalna -----
    def blocked(self, rect):
        """Kya ye rect kisi deewar wale tile par hai (ya map ke bahar)?"""
        for ty in range(rect.top // TILE, (rect.bottom - 1) // TILE + 1):
            for tx in range(rect.left // TILE, (rect.right - 1) // TILE + 1):
                if not (0 <= tx < self.layout.cols and 0 <= ty < self.layout.rows):
                    return True
                if self.grid[ty][tx] == 1:
                    return True
        return False

    def walls_around(self, rect, pad=3):
        """Boss ke aas-paas ki deewaron ke rects (boss.py ko chahiye)."""
        walls = []
        for ty in range(rect.top // TILE - pad, rect.bottom // TILE + pad + 1):
            for tx in range(rect.left // TILE - pad, rect.right // TILE + pad + 1):
                outside = not (0 <= tx < self.layout.cols and 0 <= ty < self.layout.rows)
                if outside or self.grid[ty][tx] == 1:
                    walls.append(pygame.Rect(tx * TILE, ty * TILE, TILE, TILE))
        return walls

    def move_hero(self, dx, dy):
        """Ek ek pixel chalo, taaki deewar ke ekdam paas ruke aur atke nahi."""
        rect = self.hero.rect
        for _ in range(abs(dx)):
            rect.x += 1 if dx > 0 else -1
            if self.blocked(rect):
                rect.x -= 1 if dx > 0 else -1
                break
        for _ in range(abs(dy)):
            rect.y += 1 if dy > 0 else -1
            if self.blocked(rect):
                rect.y -= 1 if dy > 0 else -1
                break

    def hurt_hero(self, amount):
        if self.hero.hurt(amount):
            self.shake = 10
            self.flash = 18
            sounds.play("hurt")

    def reveal_minimap(self):
        tx = self.hero.rect.centerx // TILE
        ty = self.hero.rect.centery // TILE
        if (tx, ty) == self.last_tile:
            return
        self.last_tile = (tx, ty)
        for y in range(ty - 4, ty + 5):
            for x in range(tx - 4, tx + 5):
                inside = 0 <= x < self.layout.cols and 0 <= y < self.layout.rows
                if inside and (x, y) not in self.seen:
                    self.seen.add((x, y))
                    color = (150, 150, 165, 255) if self.grid[y][x] == 0 else (45, 45, 60, 255)
                    pygame.draw.rect(self.minimap, color, (x * 3, y * 3, 3, 3))

    # ----- har frame ka update -----
    def read_keys(self, keys):
        hero = self.hero
        dx = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        dy = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])
        hero.moving = dx != 0 or dy != 0
        if not hero.moving:
            hero.frame = 0.0
            return
        if dx != 0:
            hero.face = "right" if dx > 0 else "left"
        else:
            hero.face = "down" if dy > 0 else "up"
        speed = 3 if (dx == 0 or dy == 0) else 2        # tirchhe chalne par thoda dheere
        self.move_hero(dx * speed, dy * speed)
        hero.frame = (hero.frame + 1 / 8) % 4

    def count_down_timers(self):
        hero = self.hero
        hero.hurt_timer = max(0, hero.hurt_timer - 1)
        hero.attack_timer = max(0, hero.attack_timer - 1)
        hero.attack_cooldown = max(0, hero.attack_cooldown - 1)
        self.shake = max(0, self.shake - 1)
        self.flash = max(0, self.flash - 1)
        self.message_timer = max(0, self.message_timer - 1)
        self.door_hint_timer = max(0, self.door_hint_timer - 1)

    def update_monsters(self, swing):
        hero = self.hero
        for monster in self.monsters:
            monster.update()
            if monster.rect.colliderect(hero.rect):
                self.hurt_hero(1)
            if swing and monster not in hero.already_hit and swing.colliderect(monster.rect):
                hero.already_hit.append(monster)
                sounds.play("attack")
                if monster.hit(hero.attack_damage):
                    self.stats["kills"] += 1
                    self.stats["score"] += 20
                    if random.random() < 0.4:            # kabhi kabhi coin gira deta hai
                        self.coins.append(Pickup("coin", monster.rect.centerx, monster.rect.centery, 1))
        self.monsters = [m for m in self.monsters if m.health > 0]

    def update_boss(self, swing):
        """True lautata hai agar hero ne chest chhu liya (game jeet liya)."""
        hero, boss = self.hero, self.boss
        if boss is not None and not boss.dead:
            damage = boss.update(hero.rect, self.walls_around(boss.rect))
            if damage:
                self.hurt_hero(damage)
            if swing and "boss" not in hero.already_hit and swing.colliderect(boss.rect):
                hero.already_hit.append("boss")
                boss.take_damage(hero.attack_damage)
                sounds.play("attack")
                if boss.dead:
                    self.chest = LootChest(boss.rect.centerx, boss.rect.centery)
                    self.stats["score"] += 300
                    self.say("Dark Lord haar gaya! Ab khazane ka chest kholo!", 300)
                    sounds.play("win")
        return self.chest is not None and self.chest.touched(hero.rect)

    def collect_items(self):
        hero = self.hero
        for coin in [c for c in self.coins if hero.rect.colliderect(c.rect)]:
            self.coins.remove(coin)
            self.stats["coins"] += coin.value
            self.stats["score"] += coin.value * 10
            sounds.play("coin")
        for orb in [o for o in self.orbs if hero.rect.colliderect(o.rect)]:
            self.orbs.remove(orb)
            self.torch = min(100.0, self.torch + ORB_REFILL)
            self.torch_warned = False
            self.stats["score"] += 15
            self.say("Torch Energy Refilled!", 90)
            sounds.play("orb")
        for heart in [h for h in self.hearts if hero.rect.colliderect(h.rect)]:
            if hero.health < hero.max_health:                # full health par heart wahin rehta hai
                self.hearts.remove(heart)
                hero.health += 1
                self.say("Ek life wapas mili!", 90)
                sounds.play("heart")
        if self.key and hero.rect.colliderect(self.key.rect):
            self.key = None
            self.has_key = True
            self.stats["score"] += 25
            self.say("Chaabi mil gayi! Ab exit darwaze par jao.", 180)
            sounds.play("key")

    def drain_torch(self):
        self.torch = max(0.0, self.torch - TORCH_DRAIN)
        if self.torch < 20 and not self.torch_warned:
            self.torch_warned = True
            self.say("Torch bujhne wali hai! Energy orb dhundo.")
        if self.torch <= 0 and self.hero.hurt_timer == 0:
            # energy khatam: ek life jati hai aur torch wapas bhar jati hai
            self.hurt_hero(1)
            self.torch = 100.0
            self.torch_warned = False
            self.say("Energy khatam! Life lost!")

    def update(self, keys):
        """Lautata hai: "complete" (level paar), "won" (game jeet), "dead" ya None."""
        self.tick += 1
        hero = self.hero

        self.read_keys(keys)
        self.count_down_timers()
        self.reveal_minimap()
        swing = hero.attack_area()

        for spikes in self.spikes:
            spikes.update()
            if spikes.is_up() and hero.rect.colliderect(spikes.rect):
                self.hurt_hero(1)

        self.update_monsters(swing)
        if self.update_boss(swing):
            return "won"
        self.collect_items()
        self.drain_torch()

        if self.exit_rect and hero.rect.colliderect(self.exit_rect):
            if self.has_key:
                return "complete"
            if self.door_hint_timer == 0:
                self.say("Darwaza band hai! Pehle chaabi dhundo.")
                self.door_hint_timer = 150

        return "dead" if hero.health <= 0 else None

    # ----- andhera -----
    def light_mask(self, radius):
        """Gol roshni ka mask (beech mein saaf, kinare par gehra). Ek baar bana kar yaad rakhte hain."""
        radius = int(radius // 8 * 8)
        if radius not in self.light_masks:
            mask = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            steps = 24
            ring = max(1, radius // steps)
            for i in range(steps):
                alpha = int(225 * ((i + 1) / steps) ** 0.9)
                pygame.draw.circle(mask, (0, 0, 0, alpha), (radius, radius), radius - i * ring)
            self.light_masks[radius] = mask
        return self.light_masks[radius]

    def punch_light(self, mask, x, y):
        """Andhere mein (x, y) par mask jitni roshni ka gola khol do."""
        self.dark.blit(mask, (x - mask.get_width() // 2, y - mask.get_height() // 2),
                       special_flags=pygame.BLEND_RGBA_SUB)

    def draw_darkness(self, screen, cam_x, cam_y):
        radius = 90 + 170 * (self.torch / 100.0) + self.torch_bonus
        if self.level_no == BOSS_LEVEL:
            radius += 30
        radius += math.sin(self.tick * 0.15) * 4                # torch thodi jhilmilati hai

        self.dark.fill((0, 0, 0, 225))
        self.punch_light(self.light_mask(radius), self.hero.rect.centerx - cam_x, self.hero.rect.centery - cam_y)

        # chaabi aur orbs apni halki roshni dete hain, door se dikh jaate hain
        small = self.light_mask(56)
        for item in self.orbs + ([self.key] if self.key else []):
            x, y = item.rect.centerx - cam_x, item.rect.centery - cam_y
            if -60 < x < SCREEN_W + 60 and -60 < y < SCREEN_H + 60:
                self.punch_light(small, x, y)
        screen.blit(self.dark, (0, 0))

    # ----- drawing -----
    def camera(self):
        hero = self.hero
        cam_x = hero.rect.centerx - SCREEN_W // 2
        cam_y = hero.rect.centery - SCREEN_H // 2
        if self.shake > 0:
            cam_x += random.randint(-4, 4)
            cam_y += random.randint(-4, 4)
        # camera map ke bahar na jaye
        return max(0, min(cam_x, self.map_w - SCREEN_W)), max(0, min(cam_y, self.map_h - SCREEN_H))

    def draw_exit(self, screen, cam_x, cam_y):
        x, y = self.exit_rect.x - cam_x, self.exit_rect.y - cam_y
        picture = self.assets.exit_open if self.has_key else self.assets.exit_closed
        if picture:
            screen.blit(picture, (x, y - 16))
            return
        pygame.draw.rect(screen, (70, 52, 40), (x + 2, y - 10, TILE - 4, TILE + 10),
                         border_top_left_radius=22, border_top_right_radius=22)
        inside = (255, 225, 130) if self.has_key else (95, 62, 40)
        pygame.draw.rect(screen, inside, (x + 8, y - 2, TILE - 16, TILE - 4),
                         border_top_left_radius=16, border_top_right_radius=16)
        if not self.has_key:                                    # taala
            pygame.draw.rect(screen, (255, 215, 0), (x + TILE // 2 - 5, y + 18, 10, 9))
            pygame.draw.circle(screen, (255, 215, 0), (x + TILE // 2, y + 17), 4, 2)

    def draw_minimap(self, screen):
        width, height = self.minimap.get_size()
        mx, my = SCREEN_W - width - 12, 12
        screen.blit(self.minimap, (mx, my))
        pygame.draw.rect(screen, (200, 200, 215), (mx - 1, my - 1, width + 2, height + 2), 1)
        hero = self.hero.rect
        pygame.draw.circle(screen, (255, 230, 60), (mx + hero.centerx * 3 // TILE, my + hero.centery * 3 // TILE), 3)
        if self.exit_rect and self.layout.exit in self.seen:
            ex = mx + self.exit_rect.centerx * 3 // TILE
            ey = my + self.exit_rect.centery * 3 // TILE
            pygame.draw.circle(screen, (80, 255, 120), (ex, ey), 3)

    def draw_hud(self, screen):
        hero = self.hero
        for i in range(hero.max_health):
            draw_heart(screen, 28 + i * 34, 28, 13, i < hero.health)

        write(screen, "Mashaal", 14, (255, 200, 120), 16, 50)
        pygame.draw.rect(screen, (40, 25, 10), (16, 70, 140, 10))
        pygame.draw.rect(screen, (255, 160, 40), (16, 70, int(140 * self.torch / 100.0), 10))
        pygame.draw.rect(screen, (200, 150, 90), (16, 70, 140, 10), 1)

        pygame.draw.circle(screen, (255, 215, 0), (26, 100), 9)
        pygame.draw.circle(screen, (180, 140, 0), (26, 100), 9, 2)
        write(screen, "x " + str(self.stats["coins"]), 20, (255, 235, 150), 42, 89, bold=True)
        write(screen, "Score: " + str(self.stats["score"]), 18, (255, 255, 255), 100, 91)
        if self.has_key:
            write(screen, "Key: YES", 16, (255, 170, 60), 16, 118)
        elif self.layout.key:
            write(screen, "Key: NO", 16, (170, 170, 180), 16, 118)

        title = "Level " + str(self.level_no) + "/" + str(TOTAL_LEVELS) + " - " + LEVELS[self.level_no]["name"]
        write(screen, title, 14, (200, 200, 215), 16, 144)
        self.draw_minimap(screen)

        # boss ki health bar (jab paas ho ya wo hamla kar raha ho)
        boss = self.boss
        if boss and not boss.dead:
            near = math.hypot(boss.rect.centerx - self.hero.rect.centerx,
                              boss.rect.centery - self.hero.rect.centery) < 650
            if near or boss.state != "patrol":
                boss.draw_health_bar(screen)

        if self.message_timer > 0:
            write(screen, self.message, 22, (255, 255, 255), SCREEN_W // 2, SCREEN_H - 60, center=True, bold=True)

    def draw(self, screen):
        cam_x, cam_y = self.camera()
        view = pygame.Rect(cam_x - 60, cam_y - 60, SCREEN_W + 120, SCREEN_H + 120)   # sirf jo screen ke paas ho

        screen.blit(self.map_picture, (0, 0), pygame.Rect(cam_x, cam_y, SCREEN_W, SCREEN_H))

        for spikes in self.spikes:
            if view.colliderect(spikes.rect):
                spikes.draw(screen, cam_x, cam_y)
        if self.exit_rect and view.colliderect(self.exit_rect):
            self.draw_exit(screen, cam_x, cam_y)
        for item in self.coins + self.orbs + self.hearts + ([self.key] if self.key else []):
            if view.colliderect(item.rect):
                item.draw(screen, cam_x, cam_y, self.tick, self.assets)
        if self.chest:
            self.chest.draw(screen, cam_x, cam_y)
        for monster in self.monsters:
            if view.colliderect(monster.rect):
                monster.draw(screen, cam_x, cam_y, self.tick, self.assets)
        if self.boss:
            self.boss.draw(screen, cam_x, cam_y)
        self.hero.draw(screen, cam_x, cam_y, self.assets)

        self.draw_darkness(screen, cam_x, cam_y)
        if self.flash > 0:
            red = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
            red.fill((200, 0, 0, self.flash * 5))
            screen.blit(red, (0, 0))
        self.draw_hud(screen)

    # ----- level ka loop -----
    def play(self, screen, clock):
        """Level khelo. Lautata hai: "complete", "dead", "won", "menu" ya "quit"."""
        while True:
            clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_SPACE, pygame.K_j, pygame.K_z):
                        if self.hero.start_attack():
                            sounds.play("attack")
                    elif event.key in (pygame.K_ESCAPE, pygame.K_p):
                        choice = pause_screen(screen, clock)
                        if choice != "resume":
                            return choice

            outcome = self.update(pygame.key.get_pressed())
            self.draw(screen)
            pygame.display.flip()
            if outcome:
                return outcome


# =====================================================================
#  6. PAUSE, CARDS AUR POORA GAME
# =====================================================================
def pause_screen(screen, clock):
    """Lautata hai: "resume", "menu" ya "quit"."""
    frozen = screen.copy()
    shade_layer = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    shade_layer.fill((0, 0, 0, 170))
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
        screen.blit(frozen, (0, 0))
        screen.blit(shade_layer, (0, 0))
        write(screen, "PAUSE", 56, (255, 255, 255), SCREEN_W // 2, 190, center=True, bold=True)
        write(screen, "ESC ya ENTER: wapas khelo", 22, (220, 220, 230), SCREEN_W // 2, 280, center=True)
        write(screen, "M: main menu par jao", 22, (220, 220, 230), SCREEN_W // 2, 315, center=True)
        pygame.display.flip()


def show_card(screen, clock, title, lines, title_color=(255, 255, 255), seconds=None, only_keys=None):
    """Title aur kuch lines wala screen. seconds do to khud aage badh jata hai.
    only_keys do to sirf wahi keys chalengi. Lautata hai: "quit", "timeout" ya dabayi gayi key."""
    started = pygame.time.get_ticks()
    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN and (only_keys is None or event.key in only_keys):
                return event.key
        if seconds is not None and pygame.time.get_ticks() - started >= seconds * 1000:
            return "timeout"

        screen.fill((10, 8, 16))
        write(screen, title, 64, title_color, SCREEN_W // 2, 170, center=True, bold=True)
        for number, line in enumerate(lines):
            write(screen, line, 24, (215, 215, 230), SCREEN_W // 2, 275 + number * 38, center=True)
        pygame.display.flip()


def run_game(screen, clock, start_level=1, max_health=5, attack_damage=12, torch_bonus=0, sound_on=True):
    """Poora game (level 1 se 7). Menu isi ko call karta hai.
    max_health, attack_damage, torch_bonus ko shop se badhaya ja sakta hai."""
    sounds.enabled = sound_on
    assets = Assets()
    stats = {"result": "menu", "level": start_level, "coins": 0, "kills": 0, "deaths": 0, "score": 0}
    health = max_health
    level_no = start_level

    while True:
        stats["level"] = level_no
        info = LEVELS[level_no]

        intro = show_card(screen, clock, "LEVEL " + str(level_no), [info["name"], "", info["tip"]],
                          title_color=(255, 215, 120), seconds=3.0)
        if intro == "quit":
            stats["result"] = "quit"
            return stats

        level = LevelRun(level_no, health, max_health, attack_damage, torch_bonus, assets, stats)
        outcome = level.play(screen, clock)

        if outcome in ("quit", "menu"):
            stats["result"] = outcome
            return stats

        if outcome == "dead":
            stats["deaths"] += 1
            key = show_card(screen, clock, "GAME OVER",
                            ["Hero andhere mein kho gaya...", "", "Final Score: " + str(stats["score"]), "",
                             "R dabao: yehi level dobara", "ESC dabao: main menu"],
                            title_color=(220, 60, 60), only_keys=[pygame.K_r, pygame.K_ESCAPE])
            if key == "quit":
                stats["result"] = "quit"
                return stats
            if key == pygame.K_r:
                health = max_health               # level dobara, poori life ke saath
                continue
            stats["result"] = "dead"
            return stats

        if outcome == "complete":
            health = min(max_health, level.hero.health + 1)        # level jeetne par ek life bonus
            stats["score"] += 50
            key = show_card(screen, clock, "LEVEL PAAR!",
                            ["Score: " + str(stats["score"]), "Coins abhi tak: " + str(stats["coins"]),
                             "Monsters maare: " + str(stats["kills"]), "", "Koi bhi key dabao"],
                            title_color=(120, 255, 150))
            if key == "quit":
                stats["result"] = "quit"
                return stats
            level_no += 1
            continue

        if outcome == "won":
            stats["score"] += level.hero.health * 50              # bachi hui life ka bonus
            show_card(screen, clock, "TUM JEET GAYE!",
                      ["Tumne Dark Lord ko haraa diya aur khazana jeet liya!", "",
                       "Final Score: " + str(stats["score"]), "",
                       "Coins: " + str(stats["coins"]) + "    Monsters: " + str(stats["kills"]) +
                       "    Haar: " + str(stats["deaths"]), "", "Koi bhi key dabao"],
                      title_color=(255, 215, 0))
            stats["result"] = "won"
            return stats


# =====================================================================
#  Seedha chalane par (menu ke bina test)
# =====================================================================
if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))     # assets folder sahi mile
    pygame.init()
    pygame.display.set_caption("Hero in Dark")
    window = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    print("Game khatam:", run_game(window, pygame.time.Clock()))
    pygame.quit()
