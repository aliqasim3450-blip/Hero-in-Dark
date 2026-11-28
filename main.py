# =====================================================================
#  HERO IN DARK  -  2D Adventure / Exploration game (Python + Pygame)
#  Controls: WASD ya Arrow keys se move | ENTER = start | ESC = quit
# =====================================================================

# ===== 1. IMPORT aur SETUP =====
import math
import sys
import pygame

pygame.init()

WIDTH, HEIGHT = 900, 600          # window ka size
TILE = 30                         # map ka ek block 30x30 pixel ka hai
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Hero in Dark")
clock = pygame.time.Clock()

font = pygame.font.SysFont(None, 28)       # chhota text (HUD)
big_font = pygame.font.SysFont(None, 72)   # bada text (title)


# ===== 2. COLORS =====
BACKGROUND = (15, 18, 28)
WALL_COLOR = (90, 95, 120)
PLAYER_COLOR = (0, 255, 0)
COIN_COLOR = (255, 215, 0)
TRAP_COLOR = (220, 50, 50)
ORB_COLOR = (120, 200, 255)
KEY_COLOR = (255, 140, 0)
EXIT_LOCKED = (120, 60, 60)
EXIT_OPEN = (60, 220, 120)
WHITE = (240, 240, 240)


# ===== 3. LEVELS (map) =====
# Har level 20 rows x 30 columns ka hai.
#  #  = wall        P = player start     K = key (chaabi)
#  C  = coin        T = trap (jaal)      L = light orb (energy)
#  E  = exit door   .  = khali raasta
LEVELS = [
    # ---------- Level 1 ----------
    [
        "##############################",
        "#P....#.........C.....#......#",
        "#.....#.......#.......#......#",
        "#.....#.......#.......#...C..#",
        "#.....#####...#...#####......#",
        "#.............#...#..........#",
        "#.............#...#..........#",
        "#######.......#...#####.######",
        "#.............#..............#",
        "#...C.........#..............#",
        "#.......#######..............#",
        "#.......#....................#",
        "#.......#....K...............#",
        "#.......#..........###########",
        "#.......#..........#.........#",
        "#.......######.....#....C....#",
        "#............................#",
        "#..................#......E..#",
        "#........L.........#.........#",
        "##############################",
    ],
    # ---------- Level 2 ----------
    [
        "##############################",
        "#P.....#.........#...........#",
        "#......#....K....#.....C.....#",
        "#..##..#.........#...........#",
        "#..##..#####.#####.....T.....#",
        "#..##..............#.........#",
        "#..#########.#####.#.........#",
        "#............................#",
        "#.####.####.####.####.####...#",
        "#............................#",
        "#.##########.##########.######",
        "#.#........#.#........#.#....#",
        "#.#...C....#.#...T....#.#.E..#",
        "#.#........#.#........#.#....#",
        "#.#........#.#........#.#....#",
        "#.#........#.#........#.#....#",
        "#.#........#.#........#.#....#",
        "#.#...L....#.#........#.#....#",
        "#............................#",
        "##############################",
    ],
    # ---------- Level 3 ----------
    [
        "##############################",
        "#P......C.........T..........#",
        "#...........T................#",
        "###########################..#",
        "#..........C.............T...#",
        "#.....T.............K......L.#",
        "#..###########################",
        "#........T.........C.........#",
        "#.............T..........T...#",
        "###########################..#",
        "#..L..........T..............#",
        "#.........T.........T........#",
        "#..###########################",
        "#.........C..........T.......#",
        "#...T.........T..............#",
        "###########################..#",
        "#........T..........C.....T..#",
        "#..........T..............E..#",
        "##############################",
        "##############################",
    ],
    #-----------------Leval 4 ------------- 
    [
        "##############################",
        "#P...............T...........#",
        "#.....C...###########........#",
        "#........C.............C.....#",
        "#####################........#",
        "#...C...................L....#",
        "########....T......###########",
        "#.....T...........C..........#",
        "#########################....#",
        "#...............T............#",
        "#.C..###################....##",
        "#...................T.K......#",
        "#....C.....###################",
        "####.................L.......#",
        "#.............####...........#",
        "####......T...####...C....####",
        "#......C.....................#",
        "#########################....#",
        "#....T...CC....CCC......CCC..#",
        "########......E.....##########",
        "##############################",
    ],

    # ---------- Level 5 : THE NARROW PASSAGE ----------
    [
        "##############################",
        "#P...........................#",
        "#####.#.....#..########......#",
        "#.....#..C..T#...............#",
        "#.....########..#####..#####.#",
        "#...........#................#",
        "####..T....#..##########.....#",
        "##.........#.............C...#",
        "##.#########....##########...#",
        "#..............#.............#",
        "###########..T..#..###########",
        "#..............#.............#",
        "#....C..###########..T.......#",
        "#...............#............#",
        "#########..#####..########...#",
        "#.......#...............K....#",
        "#..T....#..################..#",
        "#....L..#..............C.....#",
        "#.......################...E.#",
        "##############################",
    ],

    # ---------- Level 6 : THE TRAP MAZE ----------
    [
        "##############################",
        "#P........T.............#....#",
        "###...###########.####..#..###",
        "#..............C..#.....#....#",
        "#..##########..####..T..#..###",
        "#....K..#....................#",
        "#########...#...############.#",
        "#...........#.............C..#",
        "#..T..#######..##########..###",
        "#.....#.................#....#",
        "#.....#..T..###########..#...#",
        "#.....#......#...........#...#",
        "######..####.#..T...##########",
        "#........#..#................#",
        "#....C...#..###########..#...#",
        "########...#.............#...#",
        "#...........#############....#",
        "#..T....#....................#",
        "############..K......T.......#",
        "#.............L.............E#",
        "##############################",
    ],

    # ---------- Level 7 : THE FINAL TRIAL ----------
    [
        "##############################",
        "#P.....#....T.............#..#",
        "#####.....#########..####.#..#",
        "#.....#........C.....#.......#",
        "#..T..########...#####..T..###",
        "#...........#................#",
        "##########..#..############..#",
        "##.........................#.#",
        "##..C..T...#..###########..#.#",
        "#########................#..##",
        "#..........T..########..#..#.#",
        "########..#.............#..#.#",
        "##......#..#############...#.#",
        "##..T...#..................#.#",
        "##......########..T..#########",
        "#...............#............#",
        "###############..#..##########",
        "##.....C........#............#",
        "##..###########..K..T..#######",
        "##L.........................E#",
        "##############################",
    ],
    
]


# ===== 4. GAME KE VARIABLES =====
player = pygame.Rect(0, 0, 22, 22)   # player ek rectangle hai (x, y, width, height)
SPEED = 4

MAX_ENERGY = 100
ENERGY_DRAIN = 4 / FPS               # har second 4 energy kam hoti hai
ORB_REFILL = 40

state = "menu"          # "menu", "play", "gameover", "win"
level_index = 0
score = 0
lives = 3
has_key = False
energy = MAX_ENERGY
hurt_timer = 0          # trap lagne ke baad thodi der safety
message = ""
message_timer = 0

walls, coins, traps, orbs = [], [], [], []
key_rect = None
exit_rect = None
start_pos = (0, 0)


# ===== 5. FUNCTIONS =====
def load_level(number):
    """Map ke text se asli objects (walls, coins, etc.) banata hai."""
    global walls, coins, traps, orbs, key_rect, exit_rect, start_pos
    global has_key, energy

    walls, coins, traps, orbs = [], [], [], []
    key_rect = None
    exit_rect = None

    for row_number, row in enumerate(LEVELS[number]):
        for col_number, symbol in enumerate(row):
            x = col_number * TILE
            y = row_number * TILE

            if symbol == "#":
                walls.append(pygame.Rect(x, y, TILE, TILE))
            elif symbol == "C":
                coins.append(pygame.Rect(x + 9, y + 9, 12, 12))
            elif symbol == "T":
                traps.append(pygame.Rect(x + 3, y + 3, 24, 24))
            elif symbol == "L":
                orbs.append(pygame.Rect(x + 7, y + 7, 16, 16))
            elif symbol == "K":
                key_rect = pygame.Rect(x + 6, y + 6, 18, 18)
            elif symbol == "E":
                exit_rect = pygame.Rect(x, y, TILE, TILE)
            elif symbol == "P":
                start_pos = (x + 4, y + 4)

    player.topleft = start_pos
    has_key = False
    energy = MAX_ENERGY


def start_new_game():
    global level_index, score, lives, state
    level_index = 0
    score = 0
    lives = 3
    load_level(level_index)
    state = "play"


def show_message(text, seconds=2):
    global message, message_timer
    message = text
    message_timer = seconds * FPS


def move_player(dx, dy):
    """Pehle x mein chalo aur wall check karo, phir y mein. Isse player wall mein nahi ghusta."""
    player.x += dx
    for wall in walls:
        if player.colliderect(wall):
            if dx > 0:
                player.right = wall.left
            elif dx < 0:
                player.left = wall.right

    player.y += dy
    for wall in walls:
        if player.colliderect(wall):
            if dy > 0:
                player.bottom = wall.top
            elif dy < 0:
                player.top = wall.bottom

    player.clamp_ip(screen.get_rect())   # screen se bahar jaane se rokna


def draw_text(text, fnt, color, center):
    image = fnt.render(text, True, color)
    screen.blit(image, image.get_rect(center=center))


def draw_darkness(center, radius):
    """Poori screen par andhera, sirf torch ke aas-paas roshni."""
    dark = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    dark.fill((0, 0, 0, 245))
    for i in range(10):
        ring_radius = int(radius * (1 - i * 0.04))
        alpha = int(245 * (1 - (i + 1) / 10))   # beech mein bilkul saaf
        pygame.draw.circle(dark, (0, 0, 0, alpha), center, ring_radius)
    screen.blit(dark, (0, 0))


def draw_hud():
    # upar ki patti
    pygame.draw.rect(screen, (0, 0, 0), (0, 0, WIDTH, 30))
    screen.blit(font.render(f"Level: {level_index + 1}/{len(LEVELS)}", True, WHITE), (10, 6))
    screen.blit(font.render(f"Score: {score}", True, COIN_COLOR), (150, 6))
    screen.blit(font.render(f"Lives: {lives}", True, TRAP_COLOR), (290, 6))
    screen.blit(font.render("Key: YES" if has_key else "Key: NO", True,
                            KEY_COLOR if has_key else WHITE), (410, 6))
    # energy bar
    screen.blit(font.render("Energy", True, ORB_COLOR), (560, 6))
    pygame.draw.rect(screen, (60, 60, 60), (640, 8, 200, 14))
    pygame.draw.rect(screen, ORB_COLOR, (640, 8, int(200 * energy / MAX_ENERGY), 14))

    if message_timer > 0:
        draw_text(message, font, WHITE, (WIDTH // 2, HEIGHT - 25))


# ===== 6. GAME LOOP =====
running = True

while running:

    # ----- 6.1 EVENTS -----
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            if event.key == pygame.K_RETURN and state != "play":
                start_new_game()

    # ----- 6.2 MENU / GAMEOVER / WIN SCREEN -----
    if state != "play":
        screen.fill(BACKGROUND)
        draw_text("HERO IN DARK", big_font, PLAYER_COLOR, (WIDTH // 2, 170))

        if state == "menu":
            draw_text("Andhere mein raasta dhundo, chaabi lo, exit tak pahuncho!",
                      font, WHITE, (WIDTH // 2, 260))
            draw_text("Controls: W A S D ya Arrow keys", font, WHITE, (WIDTH // 2, 320))
            draw_text("Coins = points | Neela orb = torch ki energy | Laal = jaal (trap)",
                      font, WHITE, (WIDTH // 2, 355))
        elif state == "gameover":
            draw_text("GAME OVER", big_font, TRAP_COLOR, (WIDTH // 2, 280))
            draw_text(f"Final Score: {score}", font, WHITE, (WIDTH // 2, 340))
        elif state == "win":
            draw_text("TUM JEET GAYE!", big_font, COIN_COLOR, (WIDTH // 2, 280))
            draw_text(f"Final Score: {score + lives * 50}", font, WHITE, (WIDTH // 2, 340))

        draw_text("ENTER dabao start karne ke liye  |  ESC = band karo",
                  font, ORB_COLOR, (WIDTH // 2, 460))
        pygame.display.update()
        clock.tick(FPS)
        continue

    # ----- 6.3 PLAYER MOVEMENT -----
    keys = pygame.key.get_pressed()
    dx = 0
    dy = 0

    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        dx -= SPEED
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        dx += SPEED
    if keys[pygame.K_w] or keys[pygame.K_UP]:
        dy -= SPEED
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        dy += SPEED

    move_player(dx, dy)

    # ----- 6.4 COINS, KEY, ORBS -----
    for coin in coins[:]:
        if player.colliderect(coin):
            coins.remove(coin)
            score += 10

    if key_rect is not None and player.colliderect(key_rect):
        key_rect = None
        has_key = True
        show_message("Chaabi mil gayi! Ab exit dhundo.")

    for orb in orbs[:]:
        if player.colliderect(orb):
            orbs.remove(orb)
            energy = min(MAX_ENERGY, energy + ORB_REFILL)
            show_message("Torch ki energy badh gayi!")

    # ----- 6.5 TRAPS -----
    if hurt_timer > 0:
        hurt_timer -= 1

    for trap in traps:
        if player.colliderect(trap) and hurt_timer == 0:
            lives -= 1
            hurt_timer = 90
            player.topleft = start_pos
            show_message("Jaal lag gaya! Ek life gayi.")
            if lives <= 0:
                state = "gameover"
            break

    # ----- 6.6 EXIT DOOR -----
    if state == "play" and player.colliderect(exit_rect):
        if has_key:
            score += 50
            level_index += 1
            if level_index >= len(LEVELS):
                state = "win"
            else:
                load_level(level_index)
                show_message(f"Level {level_index + 1} shuru!")
        else:
            show_message("Darwaza band hai! Pehle chaabi (key) dhundo.")

    # ----- 6.7 TORCH ENERGY -----
    energy = max(0, energy - ENERGY_DRAIN)
    if message_timer > 0:
        message_timer -= 1

    # ----- 6.8 DRAWING -----
    if state == "play":
        screen.fill(BACKGROUND)

        for wall in walls:
            pygame.draw.rect(screen, WALL_COLOR, wall)
        for trap in traps:
            pygame.draw.rect(screen, TRAP_COLOR, trap)
        for coin in coins:
            pygame.draw.circle(screen, COIN_COLOR, coin.center, 6)
        for orb in orbs:
            pygame.draw.circle(screen, ORB_COLOR, orb.center, 8)
        if key_rect is not None:
            pygame.draw.rect(screen, KEY_COLOR, key_rect)

        pygame.draw.rect(screen, EXIT_OPEN if has_key else EXIT_LOCKED, exit_rect)

        # player (hurt hone par blink karta hai)
        if hurt_timer == 0 or (hurt_timer // 6) % 2 == 0:
            pygame.draw.rect(screen, PLAYER_COLOR, player)

        # andhera: torch ka size energy par depend karta hai
        flicker = math.sin(pygame.time.get_ticks() / 120) * 3
        torch_radius = 70 + energy * 1.1 + flicker
        draw_darkness(player.center, torch_radius)

        draw_hud()

    # ----- 6.9 SCREEN UPDATE -----
    pygame.display.update()
    clock.tick(FPS)


# ===== 7. QUIT =====
pygame.quit()
sys.exit()

