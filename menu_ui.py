# =====================================================================
#  menu_ui.py  -  Hero in Dark ka REAL main menu
#  Buttons code se draw hote hain (photo ka hissa nahi), isliye
#  hover, press, glow, keyboard sab kaam karta hai.
# =====================================================================
import math
import random
import pygame

CROP_X = 130            # background ko left se itna crop karte hain (buttons/title fit ho jayein)
TORCH_POS = (399, 185)  # artwork mein torch ki jagah (glow yahin lagta hai)


def _make_glow(radius, color):
    """Soft gol roshni (torch glow ke liye)."""
    s = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    for r in range(radius, 0, -3):
        a = int(90 * (1 - r / radius) ** 2)
        pygame.draw.circle(s, (*color, a), (radius, radius), r)
    return s


def _draw_icon(surf, kind, cx, cy, color, hole):
    if kind == "play":
        pygame.draw.polygon(surf, color, [(cx - 8, cy - 11), (cx - 8, cy + 11), (cx + 11, cy)])

    elif kind == "gear":
        for i in range(8):
            a = i * math.pi / 4
            pygame.draw.line(surf, color,
                             (cx + math.cos(a) * 7, cy + math.sin(a) * 7),
                             (cx + math.cos(a) * 12, cy + math.sin(a) * 12), 4)
        pygame.draw.circle(surf, color, (cx, cy), 9)
        pygame.draw.circle(surf, hole, (cx, cy), 4)

    elif kind == "cart":
        pygame.draw.lines(surf, color, False,
                          [(cx - 13, cy - 10), (cx - 8, cy - 10), (cx - 4, cy + 4),
                           (cx + 8, cy + 4), (cx + 11, cy - 5), (cx - 7, cy - 5)], 3)
        pygame.draw.circle(surf, color, (cx - 3, cy + 10), 3)
        pygame.draw.circle(surf, color, (cx + 7, cy + 10), 3)

    elif kind == "stats":
        pygame.draw.rect(surf, color, (cx - 11, cy + 1, 6, 10))
        pygame.draw.rect(surf, color, (cx - 3, cy - 5, 6, 16))
        pygame.draw.rect(surf, color, (cx + 5, cy - 11, 6, 22))

    elif kind == "quit":
        pygame.draw.rect(surf, color, (cx - 10, cy - 11, 14, 22), 3)
        pygame.draw.line(surf, color, (cx - 2, cy), (cx + 10, cy), 3)
        pygame.draw.polygon(surf, color, [(cx + 6, cy - 6), (cx + 13, cy), (cx + 6, cy + 6)])


class MenuButton:
    """Ek lakdi ka button: hover pe bada + golden glow, click pe dab jata hai."""

    def __init__(self, label, icon, center, size=(215, 46)):
        self.label = label
        self.icon = icon
        self.base = pygame.Rect(0, 0, *size)
        self.base.center = center
        self.hover = 0.0     # 0..1 smooth
        self.press = 0.0     # 0..1 smooth

    def update(self, is_selected, is_pressed):
        self.hover += ((1.0 if is_selected else 0.0) - self.hover) * 0.25
        self.press += ((1.0 if is_pressed else 0.0) - self.press) * 0.40

    def draw(self, screen, font):
        w, h = self.base.size
        pad = 12
        surf = pygame.Surface((w + pad * 2, h + pad * 2), pygame.SRCALPHA)
        r = pygame.Rect(pad, pad, w, h)
        g = self.hover

        # golden glow
        if g > 0.03:
            for i in range(5, 0, -1):
                a = int(34 * g * (6 - i) / 5)
                pygame.draw.rect(surf, (255, 200, 60, a), r.inflate(i * 4, i * 4), border_radius=14)

        # lakdi ka body
        body = (int(112 + 34 * g), int(66 + 22 * g), int(36 + 10 * g))
        pygame.draw.rect(surf, body, r, border_radius=10)
        for gy in (r.y + int(h * 0.32), r.y + int(h * 0.66)):          # wood grain
            pygame.draw.line(surf, (82, 46, 22), (r.x + 8, gy), (r.right - 8, gy), 1)
        pygame.draw.rect(surf, (178, 118, 66), (r.x + 5, r.y + 3, w - 10, 3), border_radius=2)  # upar ki chamak
        border = (int(62 + 193 * g), int(36 + 164 * g), int(18 + 30 * g))
        pygame.draw.rect(surf, border, r, 3, border_radius=10)

        # icon + text
        icon_color = (255, int(225 + 20 * g), int(170 + 40 * g))
        _draw_icon(surf, self.icon, r.x + 30, r.centery, icon_color, body)
        shadow = font.render(self.label, True, (40, 20, 8))
        text = font.render(self.label, True, (255, 244, 220))
        tc = (r.centerx + 16, r.centery)
        surf.blit(shadow, shadow.get_rect(center=(tc[0] + 1, tc[1] + 2)))
        surf.blit(text, text.get_rect(center=tc))

        # scale: hover = thoda bada, press = dab jaye
        scale = 1.0 + 0.05 * self.hover - 0.08 * self.press
        size = (max(1, int(surf.get_width() * scale)), max(1, int(surf.get_height() * scale)))
        scaled = pygame.transform.smoothscale(surf, size)
        cx = self.base.centerx + int(6 * self.hover)           # hover pe thoda aage slide
        cy = self.base.centery + int(3 * self.press)
        screen.blit(scaled, scaled.get_rect(center=(cx, cy)))


class MainMenu:
    ITEMS = [
        ("Start", "play", "start"),
        ("Settings", "gear", "settings"),
        ("Shop", "cart", "shop"),
        ("Stats", "stats", "stats"),
        ("Quit", "quit", "quit"),
    ]

    def __init__(self, bg_path, size):
        self.w, self.h = size

        # background: height ke hisaab se scale + side se crop (photo stretch nahi hoti)
        img = pygame.image.load(bg_path).convert()
        scale = self.h / img.get_height()
        img = pygame.transform.smoothscale(img, (int(img.get_width() * scale), self.h))
        if img.get_width() >= CROP_X + self.w:
            self.bg = img.subsurface(pygame.Rect(CROP_X, 0, self.w, self.h)).copy()
        else:
            self.bg = pygame.transform.smoothscale(img, size)

        self.font = pygame.font.Font(None, 34)
        self.small_font = pygame.font.Font(None, 26)

        self.buttons = [MenuButton(label, icon, (721, 289 + 52 * i))
                        for i, (label, icon, _) in enumerate(self.ITEMS)]
        self.actions = [a for _, _, a in self.ITEMS]
        self.selected = 0
        self.pressed = None

        # buttons ke peeche halka dark panel
        self.panel = pygame.Surface((250, 290), pygame.SRCALPHA)
        pygame.draw.rect(self.panel, (12, 8, 28, 150), self.panel.get_rect(), border_radius=16)
        pygame.draw.rect(self.panel, (255, 200, 80, 70), self.panel.get_rect(), 2, border_radius=16)

        self.glow = _make_glow(110, (255, 170, 60))
        self.embers = [self._new_ember(True) for _ in range(30)]

    # ---------- embers (udti hui chingariyan) ----------
    def _new_ember(self, anywhere=False):
        y = random.uniform(0, self.h) if anywhere else self.h + 5
        return [random.uniform(0, self.w), y, random.uniform(0.3, 1.0),
                random.randint(1, 3), random.uniform(0, 6.28)]

    def _draw_embers(self, screen):
        t = pygame.time.get_ticks() / 1000
        for e in self.embers:
            e[1] -= e[2]
            e[0] += math.sin(t * 1.5 + e[4]) * 0.3
            if e[1] < -5:
                e[:] = self._new_ember()
            b = 0.5 + 0.5 * math.sin(t * 4 + e[4])
            dot = pygame.Surface((8, 8))
            pygame.draw.circle(dot, (int(255 * b), int(150 * b), int(40 * b)), (4, 4), e[3])
            screen.blit(dot, (e[0], e[1]), special_flags=pygame.BLEND_RGB_ADD)

    # ---------- background (settings/shop/stats mein bhi use hota hai) ----------
    def draw_background(self, screen):
        screen.blit(self.bg, (0, 0))
        t = pygame.time.get_ticks() / 1000
        flicker = 0.75 + 0.25 * math.sin(t * 9) * math.sin(t * 4.3)
        self.glow.set_alpha(int(255 * flicker))
        screen.blit(self.glow, self.glow.get_rect(center=TORCH_POS))
        self._draw_embers(screen)

    # ---------- loading screen ----------
    def draw_loading(self, screen, progress):
        self.draw_background(screen)
        box = pygame.Surface((300, 62), pygame.SRCALPHA)
        pygame.draw.rect(box, (10, 6, 20, 190), box.get_rect(), border_radius=12)
        screen.blit(box, (12, 524))
        dots = "." * (int(pygame.time.get_ticks() / 350) % 4)
        screen.blit(self.small_font.render("Loading" + dots, True, (255, 230, 150)), (26, 530))
        bar = pygame.Rect(24, 556, 265, 14)
        pygame.draw.rect(screen, (30, 16, 30), bar, border_radius=7)
        fill = bar.copy()
        fill.width = int(bar.width * progress)
        if fill.width > 0:
            pygame.draw.rect(screen, (255, 190, 50), fill, border_radius=7)
        pygame.draw.rect(screen, (255, 220, 120), bar, 2, border_radius=7)

    # ---------- events: koi action mile to string return karta hai ----------
    def _index_at(self, pos):
        for i, b in enumerate(self.buttons):
            if b.base.collidepoint(pos):
                return i
        return None

    def handle_event(self, event):
        n = len(self.buttons)

        if event.type == pygame.MOUSEMOTION:
            i = self._index_at(event.pos)
            if i is not None:
                self.selected = i

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            i = self._index_at(event.pos)
            if i is not None:
                self.selected = i
                self.pressed = i

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            i = self._index_at(event.pos)
            p = self.pressed
            self.pressed = None
            if p is not None and p == i:          # button par hi chhoda to click maana jaye
                return self.actions[i]

        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % n
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % n
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self.actions[self.selected]

        return None

    # ---------- menu draw ----------
    def draw(self, screen):
        self.draw_background(screen)
        screen.blit(self.panel, (596, 252))
        for i, b in enumerate(self.buttons):
            b.update(i == self.selected, i == self.pressed)
            b.draw(screen, self.font)
