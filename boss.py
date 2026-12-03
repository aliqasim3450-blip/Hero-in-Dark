# =====================================================================
#  boss.py  -  Dark Lord (boss) aur khazane ka chest
#
#  dungeon.py in dono ko use karta hai:
#     boss = Boss(x, y, patrol_points, height=130, max_health=150)
#     damage = boss.update(hero_rect, walls)     # hero ko kitni chot lagi (0 ya zyada)
#     boss.take_damage(12)
#     boss.draw(screen, cam_x, cam_y)
#     boss.draw_health_bar(screen)
#
#  Boss ki images assets/boss/ mein hoti hain:
#     walk_down_1.png ... walk_down_4.png   (aur up, left, right)
#     attack_down_1.png ... attack_down_3.png   (aur up, left, right)
#  Koi image na mile to purple dabba dikhta hai, game phir bhi chalta hai.
# =====================================================================
import math
import os

import pygame

BOSS_FOLDER = os.path.join("assets", "boss")
CHEST_PATH = os.path.join("assets", "items", "chest.png")
FACES = ("down", "up", "left", "right")

WALK_FRAMES = 4
ATTACK_FRAMES = 3


# ---------------------------------------------------------------------
#  images
# ---------------------------------------------------------------------
def purple_box(size, text):
    """Image na mile to ye dabba dikhao."""
    box = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.rect(box, (90, 30, 140), box.get_rect(), border_radius=12)
    pygame.draw.rect(box, (200, 120, 255), box.get_rect(), 3, border_radius=12)
    label = pygame.font.SysFont("arial", 14).render(text, True, (255, 255, 255))
    box.blit(label, label.get_rect(center=box.get_rect().center))
    return box


def load_with_height(path, height, fallback_text):
    """Image ko is height par laata hai (chaudai usi ratio mein)."""
    if not os.path.exists(path):
        return purple_box(height, fallback_text)
    picture = pygame.image.load(path).convert_alpha()
    width = int(picture.get_width() * height / picture.get_height())
    return pygame.transform.smoothscale(picture, (width, height))


def load_animation(kind, count, height):
    """Har direction ke liye frames ki list. Jaise {"down": [img1, img2, ...], ...}"""
    animation = {}
    for face in FACES:
        animation[face] = []
        for number in range(1, count + 1):
            path = os.path.join(BOSS_FOLDER, f"{kind}_{face}_{number}.png")
            animation[face].append(load_with_height(path, height, f"{kind} {face} {number}"))
    return animation


def face_for(dx, dy):
    """Kis taraf dekhna hai: jo taraf zyada door hai wahi."""
    if abs(dx) > abs(dy):
        return "right" if dx > 0 else "left"
    return "down" if dy > 0 else "up"


_name_font = None


def name_font():
    global _name_font
    if _name_font is None:
        _name_font = pygame.font.SysFont("arial", 16, bold=True)
    return _name_font


# ---------------------------------------------------------------------
#  Boss
# ---------------------------------------------------------------------
class Boss:
    PATROL_SPEED = 1.6
    CHASE_SPEED = 2.24                    # peechha karte waqt boss tez chalta hai
    SEE_RANGE = 350                       # itni door se hero dikhe to peeche padta hai
    HIT_RANGE = 90                        # itne paas aane par attack shuru
    COOLDOWN = 70                         # do attacks ke beech ke frames

    def __init__(self, x, y, patrol_points=None, height=160, max_health=300):
        self.height = height
        side = int(height * 0.6)                       # takrane wala dabba sprite se chhota hai
        self.rect = pygame.Rect(0, 0, side, side)
        self.rect.center = (x, y)
        self.pos = [float(self.rect.x), float(self.rect.y)]

        self.walk = load_animation("walk", WALK_FRAMES, height)
        self.attack = load_animation("attack", ATTACK_FRAMES, height)

        self.max_health = max(1, max_health)
        self.health = self.max_health
        self.dead = False
        self.hurt_timer = 0

        self.state = "patrol"          # "patrol", "chase" ya "attack"
        self.face = "down"
        self.frame = 0.0
        self.attack_damage = 1
        self.cooldown = 0
        self.hit_landed = False

        self.patrol_points = patrol_points or [(x - 120, y), (x + 120, y)]
        self.next_point = 0

    # ----- chot lagna -----
    def take_damage(self, amount):
        if self.dead:
            return
        self.health -= amount
        self.hurt_timer = 8
        if self.health <= 0:
            self.health = 0
            self.dead = True

    # ----- chalna (deewar se takrane par ruk jata hai) -----
    def walk_towards(self, tx, ty, speed, walls):
        dx = tx - self.rect.centerx
        dy = ty - self.rect.centery
        length = math.hypot(dx, dy)
        if length == 0:
            return
        self.face = face_for(dx, dy)
        move_x = dx / length * speed
        move_y = dy / length * speed

        # pehle x mein, phir y mein, taaki deewar ke saath sarakta hua chale
        old_x = self.pos[0]
        self.pos[0] += move_x
        self.rect.x = int(self.pos[0])
        if any(self.rect.colliderect(w) for w in walls):
            self.pos[0] = old_x
            self.rect.x = int(old_x)

        old_y = self.pos[1]
        self.pos[1] += move_y
        self.rect.y = int(self.pos[1])
        if any(self.rect.colliderect(w) for w in walls):
            self.pos[1] = old_y
            self.rect.y = int(old_y)

        self.frame = (self.frame + 0.12) % WALK_FRAMES

    # ----- har frame ka kaam -----
    def update(self, hero_rect, walls):
        """Hero ko lagne wali chot lautata hai (0 agar kuch nahi)."""
        if self.dead:
            return 0

        if self.hurt_timer > 0:
            self.hurt_timer -= 1
        if self.cooldown > 0:
            self.cooldown -= 1

        dx = hero_rect.centerx - self.rect.centerx
        dy = hero_rect.centery - self.rect.centery
        distance = math.hypot(dx, dy)

        if self.state == "attack":
            return self.update_attack(distance)

        if distance <= self.HIT_RANGE and self.cooldown == 0:
            self.state = "attack"
            self.frame = 0.0
            self.hit_landed = False
            self.face = face_for(dx, dy)
        elif distance <= self.SEE_RANGE:
            self.state = "chase"
            self.walk_towards(hero_rect.centerx, hero_rect.centery, self.CHASE_SPEED, walls)
        else:
            self.state = "patrol"
            tx, ty = self.patrol_points[self.next_point]
            self.walk_towards(tx, ty, self.PATROL_SPEED, walls)
            if abs(self.rect.centerx - tx) < 8 and abs(self.rect.centery - ty) < 8:
                self.next_point = (self.next_point + 1) % len(self.patrol_points)
        return 0

    def update_attack(self, distance):
        self.frame += 0.12
        damage = 0
        # talwar tab lagti hai jab animation ka doosra frame aata hai (sirf ek baar)
        if self.frame >= 1 and not self.hit_landed:
            self.hit_landed = True
            if distance <= self.HIT_RANGE * 1.4:
                damage = self.attack_damage
        if self.frame >= ATTACK_FRAMES:
            self.state = "chase"
            self.frame = 0.0
            self.cooldown = self.COOLDOWN
        return damage

    # ----- drawing -----
    def draw(self, screen, cam_x=0, cam_y=0):
        if self.dead:
            return
        frames = self.attack[self.face] if self.state == "attack" else self.walk[self.face]
        picture = frames[min(int(self.frame), len(frames) - 1)]

        if self.hurt_timer > 0:                        # chot lagne par thodi der safed chamak
            picture = picture.copy()
            picture.fill((120, 120, 120), special_flags=pygame.BLEND_RGB_ADD)

        x = self.rect.centerx - picture.get_width() // 2 - cam_x
        y = self.rect.bottom - picture.get_height() + 10 - cam_y
        screen.blit(picture, (x, y))

    def draw_health_bar(self, screen):
        if self.dead:
            return
        bar = pygame.Rect(0, 15, 400, 20)
        bar.centerx = screen.get_width() // 2
        frame = bar.inflate(6, 6)
        fill = pygame.Rect(bar.x, bar.y, int(bar.w * self.health / self.max_health), bar.h)

        pygame.draw.rect(screen, (30, 0, 40), frame, border_radius=6)
        pygame.draw.rect(screen, (150, 0, 0), fill, border_radius=4)
        pygame.draw.rect(screen, (200, 120, 255), frame, 2, border_radius=6)

        title = name_font().render("DARK LORD", True, (255, 255, 255))
        screen.blit(title, title.get_rect(midtop=(bar.centerx, bar.bottom + 6)))


# ---------------------------------------------------------------------
#  Khazane ka chest (boss ke girne par aata hai)
# ---------------------------------------------------------------------
class LootChest:
    def __init__(self, x, y, size=64):
        self.image = load_with_height(CHEST_PATH, size, "chest")
        self.rect = self.image.get_rect(center=(x, y))
        self.opened = False

    def touched(self, hero_rect):
        if hero_rect.colliderect(self.rect):
            self.opened = True
        return self.opened

    def draw(self, screen, cam_x=0, cam_y=0):
        screen.blit(self.image, (self.rect.x - cam_x, self.rect.y - cam_y))
