# boss.py - Dark Lord boss aur loot chest ka code (Hero in Dark)
#
# Is file ko apne game wali folder mein hero_in_dark.py ke bagal mein rakho.
# Boss ki 28 images is folder mein honi chahiye:  assets/boss/
#
#   walking  (4 direction x 4 frame = 16 images)
#       walk_down_1.png ... walk_down_4.png
#       walk_up_1.png   ... walk_up_4.png
#       walk_left_1.png ... walk_left_4.png
#       walk_right_1.png ... walk_right_4.png
#
#   attacking (4 direction x 3 frame = 12 images)
#       attack_down_1.png ... attack_down_3.png
#       attack_up_1.png   ... attack_up_3.png
#       attack_left_1.png ... attack_left_3.png
#       attack_right_1.png ... attack_right_3.png
#
# Agar koi image nahi mili to boss ek purple dibba ban kar dikhega,
# isliye game image ke bina bhi chalta hai.

import os
import pygame

BOSS_FOLDER = os.path.join("assets", "boss")
CHEST_IMAGE = os.path.join("assets", "items", "chest.png")
DIRECTIONS = ["down", "up", "left", "right"]


# ---------------------------------------------------------------
# Images load karne ke chhote helper functions
# ---------------------------------------------------------------
def make_placeholder(size, text):
    """Image na mile to ye purple dibba dikhega."""
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.rect(surf, (90, 30, 140), (0, 0, size, size), border_radius=12)
    pygame.draw.rect(surf, (200, 120, 255), (0, 0, size, size), 3, border_radius=12)
    font = pygame.font.SysFont("arial", 14)
    label = font.render(text, True, (255, 255, 255))
    surf.blit(label, (size // 2 - label.get_width() // 2,
                      size // 2 - label.get_height() // 2))
    return surf


_bar_font = None


def get_bar_font():
    """Font ek hi baar banta hai, phir wahi use hota hai (game slow nahi hota)."""
    global _bar_font
    if _bar_font is None:
        _bar_font = pygame.font.SysFont("arial", 16, bold=True)
    return _bar_font


def load_image(path, height, placeholder_text):
    """Ek image load karo aur height ke hisaab se chhota/bada karo
    (width apne aap ratio ke saath badal jayegi)."""
    if not os.path.exists(path):
        return make_placeholder(height, placeholder_text)
    img = pygame.image.load(path).convert_alpha()
    ratio = height / img.get_height()
    new_width = int(img.get_width() * ratio)
    return pygame.transform.smoothscale(img, (new_width, height))


def load_frames(kind, count, height):
    """kind = 'walk' ya 'attack'. Har direction ki list banata hai.
    Example: frames['left'] = [img1, img2, img3, img4]"""
    frames = {}
    for direction in DIRECTIONS:
        frames[direction] = []
        for i in range(1, count + 1):
            path = os.path.join(BOSS_FOLDER, f"{kind}_{direction}_{i}.png")
            frames[direction].append(load_image(path, height, f"{kind} {direction} {i}"))
    return frames


# ---------------------------------------------------------------
# Boss
# ---------------------------------------------------------------
class Boss:
    def __init__(self, x, y, patrol_points=None, height=160, max_health=300):
        # x, y = boss ki shuruaati jagah (hitbox ka center)
        self.height = height                      # screen par boss kitna lamba dikhe
        hitbox_size = int(height * 0.6)           # takkar wala dibba sprite se chhota rakha
        self.rect = pygame.Rect(0, 0, hitbox_size, hitbox_size)
        self.rect.center = (x, y)

        # Images
        self.walk_frames = load_frames("walk", 4, height)
        self.attack_frames = load_frames("attack", 3, height)

        # Health
        self.max_health = max_health
        self.health = max_health
        self.dead = False
        self.hurt_timer = 0                       # hit lagne par thodi der chamakne ke liye

        # Chalna
        self.speed = 1.6
        self.direction = "down"
        self.frame = 0.0                          # animation ka current frame (decimal mein)
        self.state = "patrol"                     # patrol / chase / attack
        self.pos_x = float(self.rect.x)           # decimal position, taaki dheemi speed chale
        self.pos_y = float(self.rect.y)

        # Patrol: in points ke beech aana-jaana. Na do to jagah par thoda ghoomega.
        if patrol_points is None or len(patrol_points) == 0:
            patrol_points = [(x - 120, y), (x + 120, y)]
        self.patrol_points = patrol_points
        self.patrol_index = 0

        # Attack ki settings (inhe badal ke game easy/hard kar sakte ho)
        self.detect_range = 350                   # itni door se player dikh jayega
        self.attack_range = 90                    # itne paas aane par attack karega
        self.attack_damage = 1                    # player ki kitni life jayegi
        self.attack_cooldown = 0                  # dobara attack se pehle ka wait
        self.attack_hit_done = False              # ek attack mein ek hi baar damage

    # ---------- player boss ko maare to ye call karo ----------
    def take_damage(self, amount):
        if self.dead:
            return
        self.health -= amount
        self.hurt_timer = 8
        if self.health <= 0:
            self.health = 0
            self.dead = True

    # ---------- har frame par ye call karo ----------
    def update(self, player_rect, walls):
        """player_rect = player ka pygame.Rect, walls = deewaron ke Rect ki list.
        Ye number lautata hai: player ki kitni life jaani chahiye (aksar 0)."""
        if self.dead:
            return 0

        damage_to_player = 0

        if self.hurt_timer > 0:
            self.hurt_timer -= 1
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1

        dx = player_rect.centerx - self.rect.centerx
        dy = player_rect.centery - self.rect.centery
        distance = (dx * dx + dy * dy) ** 0.5

        if self.state == "attack":
            # attack animation chal rahi hai (3 frame)
            self.frame += 0.12
            # beech wale frame par asli chot lagti hai
            if self.frame >= 1 and not self.attack_hit_done:
                self.attack_hit_done = True
                if distance <= self.attack_range * 1.4:
                    damage_to_player = self.attack_damage
            if self.frame >= 3:
                self.state = "chase"
                self.frame = 0.0
                self.attack_cooldown = 70         # lagbhag 1 second ka rest
        else:
            if distance <= self.attack_range and self.attack_cooldown == 0:
                # paas aa gaya -> attack shuru
                self.state = "attack"
                self.frame = 0.0
                self.attack_hit_done = False
                self.direction = self.direction_from(dx, dy)
            elif distance <= self.detect_range:
                # player dikh gaya -> peeche daudo
                self.state = "chase"
                self.move_towards(player_rect.centerx, player_rect.centery, walls, 1.4)
            else:
                # kuch nahi dikha -> patrol
                self.state = "patrol"
                target = self.patrol_points[self.patrol_index]
                self.move_towards(target[0], target[1], walls, 1.0)
                # point par pahunch gaya to agle point par jao
                if abs(self.rect.centerx - target[0]) < 8 and abs(self.rect.centery - target[1]) < 8:
                    self.patrol_index = (self.patrol_index + 1) % len(self.patrol_points)

        return damage_to_player

    # ---------- chalne ka code ----------
    def direction_from(self, dx, dy):
        if abs(dx) > abs(dy):
            return "right" if dx > 0 else "left"
        return "down" if dy > 0 else "up"

    def move_towards(self, target_x, target_y, walls, speed_multiplier):
        dx = target_x - self.rect.centerx
        dy = target_y - self.rect.centery
        length = (dx * dx + dy * dy) ** 0.5
        if length == 0:
            return
        step_x = dx / length * self.speed * speed_multiplier
        step_y = dy / length * self.speed * speed_multiplier
        self.direction = self.direction_from(dx, dy)

        # pehle left-right chalo, deewar mile to wapas
        self.pos_x += step_x
        self.rect.x = int(self.pos_x)
        for wall in walls:
            if self.rect.colliderect(wall):
                self.pos_x -= step_x
                self.rect.x = int(self.pos_x)
                break

        # phir upar-neeche chalo
        self.pos_y += step_y
        self.rect.y = int(self.pos_y)
        for wall in walls:
            if self.rect.colliderect(wall):
                self.pos_y -= step_y
                self.rect.y = int(self.pos_y)
                break

        # walking animation aage badhao
        self.frame += 0.12
        if self.frame >= 4:
            self.frame = 0.0

    # ---------- screen par banana ----------
    def draw(self, screen, camera_x=0, camera_y=0):
        """camera_x, camera_y: agar tumhara map scroll hota hai to camera ka offset do."""
        if self.dead:
            return
        if self.state == "attack":
            images = self.attack_frames[self.direction]
        else:
            images = self.walk_frames[self.direction]
        index = min(int(self.frame), len(images) - 1)
        img = images[index]

        if self.hurt_timer > 0:
            # chot lagne par safed chamak
            img = img.copy()
            img.fill((120, 120, 120), special_flags=pygame.BLEND_RGB_ADD)

        # sprite ko hitbox ke beech mein rakho (pair hitbox ke neeche)
        draw_x = self.rect.centerx - img.get_width() // 2 - camera_x
        draw_y = self.rect.bottom - img.get_height() + 10 - camera_y
        screen.blit(img, (draw_x, draw_y))

    def draw_health_bar(self, screen):
        """Screen ke upar bada boss health bar (camera se alag, hamesha ek jagah)."""
        if self.dead:
            return
        screen_w = screen.get_width()
        bar_w = 400
        bar_h = 20
        x = screen_w // 2 - bar_w // 2
        y = 15
        ratio = self.health / self.max_health

        pygame.draw.rect(screen, (30, 0, 40), (x - 3, y - 3, bar_w + 6, bar_h + 6), border_radius=6)
        pygame.draw.rect(screen, (150, 0, 0), (x, y, int(bar_w * ratio), bar_h), border_radius=4)
        pygame.draw.rect(screen, (200, 120, 255), (x - 3, y - 3, bar_w + 6, bar_h + 6), 2, border_radius=6)

        name = get_bar_font().render("DARK LORD", True, (255, 255, 255))
        screen.blit(name, (screen_w // 2 - name.get_width() // 2, y + bar_h + 6))


# ---------------------------------------------------------------
# Loot chest (boss marne ke baad dikhegi)
# ---------------------------------------------------------------
class LootChest:
    def __init__(self, x, y, size=64):
        self.image = load_image(CHEST_IMAGE, size, "chest")
        self.rect = self.image.get_rect(center=(x, y))
        self.opened = False

    def touched(self, player_rect):
        """True lautata hai jab player chest ko chhoo le -> matlab game jeet gaye."""
        if player_rect.colliderect(self.rect):
            self.opened = True
        return self.opened

    def draw(self, screen, camera_x=0, camera_y=0):
        screen.blit(self.image, (self.rect.x - camera_x, self.rect.y - camera_y))
