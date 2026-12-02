# =====================================================================
#  HERO IN DARK  -  2D Adventure / Exploration game (Python + Pygame)
#  Controls: WASD ya Arrow keys se move | SPACE = attack | ESC = pause
#  Menu: mouse se click karo ya W/S + ENTER se chalo
#
#  Is file mein: loading screen, main menu, settings, shop, stats.
#  Asli game (maps, monsters, boss) dungeon.py mein hai aur boss.py mein boss.
# =====================================================================

# ===== 1. IMPORT aur SETUP =====
import os
import sys
import pygame

from menu_ui import MainMenu      # mera working menu (menu_ui.py file mein hai)
from dungeon import run_game      # asli game yahan se chalta hai

# Agar game exe (PyInstaller) se chal raha hai to assets exe ke andar hote hain.
# Neeche wali line unhe sahi jagah se dhundhne mein madad karti hai.
if getattr(sys, "frozen", False):
    bundle_folder = getattr(sys, "_MEIPASS", None)
    if bundle_folder and os.path.isdir(os.path.join(bundle_folder, "assets")):
        os.chdir(bundle_folder)

pygame.init()

WIDTH, HEIGHT = 900, 600          # window ka size
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Hero in Dark")
clock = pygame.time.Clock()


# ===== 2. COLORS =====
WHITE = (240, 240, 240)
GOLD = (255, 220, 120)


# ===== 3. MAIN MENU =====
# Ye wali image bina buttons ki hai (main_menu_clean.png).
# Buttons menu_ui.py mein code se bante hain, isliye sach mein kaam karte hain.
menu = MainMenu("assets/menu/main_menu_clean.png", (WIDTH, HEIGHT))

# Game state: loading -> menu -> (start dabane par game) -> wapas menu
state = "loading"
loading_start = pygame.time.get_ticks()
loading_time = 3000

sound_enabled = True

# Settings / Shop / Stats page ke buttons
back_button = pygame.Rect(30, 530, 160, 50)
sound_button = pygame.Rect(300, 350, 300, 55)

# ===== 4. STATS (pichhle game ka hisaab) =====
last_game = None      # run_game ka result yahan aata hai
best_score = 0
games_played = 0


# ===== 5. FUNCTIONS =====
def start_game():
    """Start dabane par: asli game chalao, khatam hone par menu par wapas aao."""
    global last_game, best_score, games_played, state, running

    result = run_game(screen, clock, sound_on=sound_enabled)

    last_game = result
    games_played += 1
    best_score = max(best_score, result["score"])

    if result["result"] == "quit":       # game ke andar window band ki thi
        running = False

    pygame.event.clear()                 # purani key presses menu mein na jayein
    state = "menu"


# ===== 6. MAIN LOOP =====
running = True
start_requested = False

while running:

    # ----- 6.1 EVENTS -----
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # MAIN MENU: menu khud mouse hover / click / keyboard sambhalta hai
        # handle_event ek naam return karta hai jab koi button dabta hai
        if state == "menu":
            action = menu.handle_event(event)

            if action == "start":
                start_requested = True

            elif action in ("settings", "shop", "stats"):
                state = action

            elif action == "quit":
                running = False

        # SETTINGS / SHOP / STATS ke andar mouse click
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            if state in ("settings", "shop", "stats"):

                if back_button.collidepoint(event.pos):
                    state = "menu"

                elif state == "settings":

                    if sound_button.collidepoint(event.pos):
                        sound_enabled = not sound_enabled

        # KEYBOARD
        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:

                if state in ("settings", "shop", "stats"):
                    state = "menu"
                else:
                    running = False

    # ----- 6.2 GAME SHURU KARNA -----
    if start_requested and running:
        start_requested = False
        start_game()
        continue

    # ----- 6.3 LOADING / MENU / SETTINGS / SHOP / STATS -----

    # LOADING
    if state == "loading":

        progress = (pygame.time.get_ticks() - loading_start) / loading_time
        progress = max(0, min(1, progress))

        menu.draw_loading(screen, progress)

        if progress >= 1:
            state = "menu"

    # MAIN MENU
    elif state == "menu":

        menu.draw(screen)

    # SETTINGS / SHOP / STATS
    elif state in ("settings", "shop", "stats"):

        menu.draw_background(screen)

        panel = pygame.Surface((500, 300), pygame.SRCALPHA)
        panel.fill((15, 10, 35, 230))
        screen.blit(panel, (200, 150))

        page_font = pygame.font.Font(None, 48)
        small_font = pygame.font.Font(None, 32)

        if state == "settings":

            title = "SETTINGS"

            info = "Sound: ON" if sound_enabled else "Sound: OFF"

            screen.blit(
                small_font.render(info, True, GOLD),
                (350, 280)
            )

            pygame.draw.rect(screen, (180, 120, 50), sound_button)

            screen.blit(
                small_font.render("Toggle Sound", True, WHITE),
                (350, 365)
            )

        elif state == "shop":

            title = "SHOP"

            screen.blit(
                small_font.render(
                    "Upgrades coming soon!",
                    True, GOLD
                ),
                (320, 290)
            )

        else:

            title = "STATS"

            if last_game is None:
                screen.blit(
                    small_font.render("Abhi tak koi game nahi khela", True, GOLD),
                    (260, 290)
                )
            else:
                lines = [
                    f"Pichhla game: Level {last_game['level']}/7",
                    f"Score: {last_game['score']}    Coins: {last_game['coins']}",
                    f"Monsters maare: {last_game['kills']}    Haar: {last_game['deaths']}",
                    f"Best score: {best_score}    Games: {games_played}",
                ]
                for i, line in enumerate(lines):
                    screen.blit(small_font.render(line, True, GOLD), (230, 265 + i * 38))

        screen.blit(
            page_font.render(title, True, (255, 210, 80)),
            (350, 205)
        )

        pygame.draw.rect(screen, (100, 60, 40), back_button)

        screen.blit(
            small_font.render("BACK", True, WHITE),
            (65, 540)
        )

    pygame.display.update()
    clock.tick(FPS)


# ===== 7. QUIT =====
pygame.quit()
sys.exit()
