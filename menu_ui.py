# =====================================================================
#  menu_ui.py  -  Hero in Dark ka main menu
#
#  Menu ki picture (main_menu_clean.png) mein buttons nahi hain.
#  Buttons yahan code se bante hain, isliye hover, click aur keyboard
#  sab sach mein kaam karte hain.
#
#  hero_in_dark.py in cheezon ko use karta hai:
#     menu = MainMenu(image_path, (width, height))
#     menu.handle_event(event)   -> "start" / "settings" / "shop" / "stats" / "quit" ya None
#     menu.draw(screen)
#     menu.draw_background(screen)       (settings, shop, stats page ke peeche)
#     menu.draw_loading(screen, 0..1)
# =====================================================================
import math
import random

import pygame

# --- jagah-jagah ke numbers (ye menu ki picture ke hisaab se hain) ---
BG_CROP_LEFT = 130           # picture ko left se itna kaat dete hain
TORCH_POS = (399, 185)       # picture mein torch yahan hai, glow yahin lagta hai
BUTTON_CENTER_X = 721
BUTTON_FIRST_Y = 289
BUTTON_GAP = 52
BUTTON_SIZE = (215, 46)
PANEL_RECT = pygame.Rect(596, 252, 250, 290)

# (text, icon ka naam, action ka naam)
MENU_ITEMS = [
    ("Start", "play", "start"),
    ("Settings", "gear", "settings"),
    ("Shop", "cart", "shop"),
    ("Stats", "stats", "stats"),
    ("Quit", "quit", "quit"),
]

WOOD = (112, 66, 36)
WOOD_DARK = (62, 36, 18)
GOLD = (255, 200, 60)
CREAM = (255, 244, 220)


# ---------------------------------------------------------------------
#  chhote helper functions
# ---------------------------------------------------------------------
def mix(color_a, color_b, t):
    """Do rangon ko milao. t = 0 to color_a, t = 1 to color_b."""
    return tuple(int(a + (b - a) * t) for a, b in zip(color_a, color_b))


def make_round_glow(radius, color):
    """Gol, naram roshni ki picture (torch ke liye)."""
    size = radius * 2
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    for r in range(radius, 0, -3):
        alpha = int(90 * (1 - r / radius) ** 2)
        pygame.draw.circle(surf, (*color, alpha), (radius, radius), r)
    return surf


def draw_icon(surf, name, cx, cy, color, hole_color):
    """Button ke bayein taraf ka chhota icon, sirf shapes se banaya hai."""
    if name == "play":
        pygame.draw.polygon(surf, color, [(cx - 8, cy - 11), (cx - 8, cy + 11), (cx + 11, cy)])

    elif name == "gear":
        for k in range(8):
            angle = k * math.pi / 4
            inner = (cx + math.cos(angle) * 7, cy + math.sin(angle) * 7)
            outer = (cx + math.cos(angle) * 12, cy + math.sin(angle) * 12)
            pygame.draw.line(surf, color, inner, outer, 4)
        pygame.draw.circle(surf, color, (cx, cy), 9)
        pygame.draw.circle(surf, hole_color, (cx, cy), 4)

    elif name == "cart":
        pygame.draw.lines(surf, color, False, [
            (cx - 13, cy - 10), (cx - 8, cy - 10), (cx - 4, cy + 4),
            (cx + 8, cy + 4), (cx + 11, cy - 5), (cx - 7, cy - 5)], 3)
        pygame.draw.circle(surf, color, (cx - 3, cy + 10), 3)
        pygame.draw.circle(surf, color, (cx + 7, cy + 10), 3)

    elif name == "stats":
        for k, height in enumerate((10, 16, 22)):
            pygame.draw.rect(surf, color, (cx - 11 + k * 8, cy + 11 - height, 6, height))

    elif name == "quit":
        pygame.draw.rect(surf, color, (cx - 10, cy - 11, 14, 22), 3)
        pygame.draw.line(surf, color, (cx - 2, cy), (cx + 10, cy), 3)
        pygame.draw.polygon(surf, color, [(cx + 6, cy - 6), (cx + 13, cy), (cx + 6, cy + 6)])


# ---------------------------------------------------------------------
#  Ek button
# ---------------------------------------------------------------------
class WoodButton:
    def __init__(self, text, icon, center):
        self.text = text
        self.icon = icon
        self.rect = pygame.Rect(0, 0, BUTTON_SIZE[0], BUTTON_SIZE[1])
        self.rect.center = center
        self.glow = 0.0      # 0 se 1: mouse/keyboard upar ho to dheere dheere 1 hota hai
        self.push = 0.0      # 0 se 1: dabaye rakhne par 1

    def update(self, selected, pressed):
        # har frame target ki taraf thoda sa badhte hain, isse smooth animation milti hai
        self.glow += ((1.0 if selected else 0.0) - self.glow) * 0.25
        self.push += ((1.0 if pressed else 0.0) - self.push) * 0.4

    def draw(self, screen, font):
        # hover par thoda bada aur thoda right, dabane par thoda neeche
        box = self.rect.inflate(int(10 * self.glow - 14 * self.push), int(4 * self.glow - 6 * self.push))
        box.x += int(6 * self.glow)
        box.y += int(3 * self.push)

        # golden glow (sirf jab button selected ho)
        if self.glow > 0.03:
            halo = pygame.Surface((box.w + 40, box.h + 40), pygame.SRCALPHA)
            for k in range(5, 0, -1):
                alpha = int(34 * self.glow * (6 - k) / 5)
                pygame.draw.rect(halo, (*GOLD, alpha),
                                 pygame.Rect(20, 20, box.w, box.h).inflate(k * 4, k * 4),
                                 border_radius=14)
            screen.blit(halo, (box.x - 20, box.y - 20))

        # lakdi ka body, upar ki chamak aur do lakeerein
        body = mix(WOOD, (146, 88, 46), self.glow)
        pygame.draw.rect(screen, body, box, border_radius=10)
        pygame.draw.rect(screen, (178, 118, 66), (box.x + 5, box.y + 3, box.w - 10, 3), border_radius=2)
        for frac in (0.32, 0.66):
            y = box.y + int(box.h * frac)
            pygame.draw.line(screen, (82, 46, 22), (box.x + 8, y), (box.right - 8, y), 1)
        pygame.draw.rect(screen, mix(WOOD_DARK, GOLD, self.glow), box, 3, border_radius=10)

        # icon aur text
        draw_icon(screen, self.icon, box.x + 30, box.centery, mix(CREAM, (255, 245, 210), self.glow), body)
        text_center = (box.centerx + 16, box.centery)
        shadow = font.render(self.text, True, (40, 20, 8))
        label = font.render(self.text, True, CREAM)
        screen.blit(shadow, shadow.get_rect(center=(text_center[0] + 1, text_center[1] + 2)))
        screen.blit(label, label.get_rect(center=text_center))


# ---------------------------------------------------------------------
#  Poora menu
# ---------------------------------------------------------------------
class MainMenu:
    def __init__(self, image_path, size):
        self.width, self.height = size

        # picture ko height ke hisaab se scale karte hain (stretch nahi hoti), phir side se kaat dete hain
        picture = pygame.image.load(image_path).convert()
        ratio = self.height / picture.get_height()
        scaled_w = int(picture.get_width() * ratio)
        picture = pygame.transform.smoothscale(picture, (scaled_w, self.height))
        if scaled_w >= BG_CROP_LEFT + self.width:
            crop = pygame.Rect(BG_CROP_LEFT, 0, self.width, self.height)
            self.background = picture.subsurface(crop).copy()
        else:
            self.background = pygame.transform.smoothscale(picture, size)

        self.big_font = pygame.font.Font(None, 34)
        self.small_font = pygame.font.Font(None, 26)

        self.buttons = []
        self.actions = []
        for number, (text, icon, action) in enumerate(MENU_ITEMS):
            center = (BUTTON_CENTER_X, BUTTON_FIRST_Y + BUTTON_GAP * number)
            self.buttons.append(WoodButton(text, icon, center))
            self.actions.append(action)

        self.selected = 0        # kaun sa button chuna hua hai
        self.pressed = None      # kaun sa button dabaya hua hai

        # buttons ke peeche halka kaala panel
        self.panel = pygame.Surface(PANEL_RECT.size, pygame.SRCALPHA)
        pygame.draw.rect(self.panel, (12, 8, 28, 150), self.panel.get_rect(), border_radius=16)
        pygame.draw.rect(self.panel, (*GOLD, 70), self.panel.get_rect(), 2, border_radius=16)

        self.torch_glow = make_round_glow(110, (255, 170, 60))
        self.embers = [self.new_ember(anywhere=True) for _ in range(30)]

    # ----- chingariyan -----
    def new_ember(self, anywhere=False):
        y = random.uniform(0, self.height) if anywhere else self.height + 5
        return {
            "x": random.uniform(0, self.width),
            "y": y,
            "speed": random.uniform(0.3, 1.0),
            "size": random.randint(1, 3),
            "phase": random.uniform(0, 6.28),
        }

    def draw_embers(self, screen, seconds):
        for ember in self.embers:
            ember["y"] -= ember["speed"]
            ember["x"] += math.sin(seconds * 1.5 + ember["phase"]) * 0.3
            if ember["y"] < -5:
                ember.update(self.new_ember())
            blink = 0.5 + 0.5 * math.sin(seconds * 4 + ember["phase"])
            color = (int(255 * blink), int(150 * blink), int(40 * blink))
            pygame.draw.circle(screen, color, (int(ember["x"]), int(ember["y"])), ember["size"])

    # ----- background (settings, shop, stats page bhi isi ko use karte hain) -----
    def draw_background(self, screen):
        seconds = pygame.time.get_ticks() / 1000
        screen.blit(self.background, (0, 0))
        flicker = 0.75 + 0.25 * math.sin(seconds * 9) * math.sin(seconds * 4.3)
        self.torch_glow.set_alpha(int(255 * flicker))
        screen.blit(self.torch_glow, self.torch_glow.get_rect(center=TORCH_POS))
        self.draw_embers(screen, seconds)

    def draw_loading(self, screen, progress):
        self.draw_background(screen)

        box = pygame.Surface((300, 62), pygame.SRCALPHA)
        pygame.draw.rect(box, (10, 6, 20, 190), box.get_rect(), border_radius=12)
        screen.blit(box, (12, 524))

        dots = "." * ((pygame.time.get_ticks() // 350) % 4)
        screen.blit(self.small_font.render("Loading" + dots, True, (255, 230, 150)), (26, 530))

        bar = pygame.Rect(24, 556, 265, 14)
        filled = pygame.Rect(bar.x, bar.y, int(bar.w * progress), bar.h)
        pygame.draw.rect(screen, (30, 16, 30), bar, border_radius=7)
        if filled.w > 0:
            pygame.draw.rect(screen, (255, 190, 50), filled, border_radius=7)
        pygame.draw.rect(screen, (255, 220, 120), bar, 2, border_radius=7)

    # ----- events -----
    def button_at(self, pos):
        for number, button in enumerate(self.buttons):
            if button.rect.collidepoint(pos):
                return number
        return None

    def handle_event(self, event):
        """Koi button dabe to uska action ka naam lautata hai, nahi to None."""
        count = len(self.buttons)

        if event.type == pygame.MOUSEMOTION:
            number = self.button_at(event.pos)
            if number is not None:
                self.selected = number

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            number = self.button_at(event.pos)
            if number is not None:
                self.selected = number
                self.pressed = number

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            number = self.button_at(event.pos)
            was_pressed = self.pressed
            self.pressed = None
            # click tabhi maana jayega jab mouse usi button par chhoda jaye
            if was_pressed is not None and was_pressed == number:
                return self.actions[number]

        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % count
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % count
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self.actions[self.selected]

        return None

    # ----- menu draw -----
    def draw(self, screen):
        self.draw_background(screen)
        screen.blit(self.panel, PANEL_RECT.topleft)
        for number, button in enumerate(self.buttons):
            button.update(number == self.selected, number == self.pressed)
            button.draw(screen, self.big_font)
