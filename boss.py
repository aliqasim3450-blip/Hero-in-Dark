#boss ka ghar

import os
import pygame


BOSS_FOLDER = os.path.join("assets", "boss")
CHEST_IMAGE = os.path.join("assets", "items", "chest.png")

DIRECTIONS = ["down", "up", "left", "right"]

_bar_font = None


def make_placeholder(size, text):
    image = pygame.Surface((size, size), pygame.SRCALPHA)

    pygame.draw.rect(
        image, (90, 30, 140),
        (0, 0, size, size),
        border_radius=12
    )

    pygame.draw.rect(
        image, (200, 120, 255),
        (0, 0, size, size),
        3,
        border_radius=12
    )

    font = pygame.font.SysFont("arial", 14)
    label = font.render(text, True, (255, 255, 255))

    label_x = (size - label.get_width()) // 2
    label_y = (size - label.get_height()) // 2

    image.blit(label, (label_x, label_y))

    return image


def get_bar_font():
    global _bar_font

    if _bar_font is None:
        _bar_font = pygame.font.SysFont("arial", 16, bold=True)

    return _bar_font


def load_image(path, height, placeholder_text):
    if not os.path.exists(path):
        return make_placeholder(height, placeholder_text)

    image = pygame.image.load(path).convert_alpha()

    ratio = height / image.get_height()
    width = int(image.get_width() * ratio)

    return pygame.transform.smoothscale(image, (width, height))


def load_frames(kind, count, height):
    frames = {}

    for direction in DIRECTIONS:
        frames[direction] = []

        for number in range(1, count + 1):
            filename = f"{kind}_{direction}_{number}.png"
            path = os.path.join(BOSS_FOLDER, filename)

            image = load_image(
                path,
                height,
                f"{kind} {direction} {number}"
            )

            frames[direction].append(image)

    return frames


class Boss:

    def __init__(self, x, y, patrol_points=None, height=160, max_health=300):

        self.height = height

        hitbox_size = int(height * 0.6)

        self.rect = pygame.Rect(0, 0, hitbox_size, hitbox_size)
        self.rect.center = (x, y)

        self.walk_frames = load_frames("walk", 4, height)
        self.attack_frames = load_frames("attack", 3, height)

        self.max_health = max(1, max_health)
        self.health = self.max_health

        self.dead = False
        self.hurt_timer = 0

        self.speed = 1.6
        self.direction = "down"
        self.frame = 0.0

        self.state = "patrol"

        self.pos_x = float(self.rect.x)
        self.pos_y = float(self.rect.y)

        if not patrol_points:
            patrol_points = [
                (x - 120, y),
                (x + 120, y)
            ]

        self.patrol_points = patrol_points
        self.patrol_index = 0

        self.detect_range = 350
        self.attack_range = 90

        self.attack_damage = 1
        self.attack_cooldown = 0
        self.attack_hit_done = False

    def take_damage(self, amount):

        if self.dead:
            return

        self.health -= amount
        self.hurt_timer = 8

        if self.health <= 0:
            self.health = 0
            self.dead = True

    def update(self, player_rect, walls):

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

            self.frame += 0.12

            if self.frame >= 1 and not self.attack_hit_done:

                self.attack_hit_done = True

                if distance <= self.attack_range * 1.4:
                    damage_to_player = self.attack_damage

            if self.frame >= 3:

                self.state = "chase"
                self.frame = 0.0
                self.attack_cooldown = 70

        else:

            if distance <= self.attack_range and self.attack_cooldown == 0:

                self.state = "attack"
                self.frame = 0.0
                self.attack_hit_done = False

                self.direction = self.direction_from(dx, dy)

            elif distance <= self.detect_range:

                self.state = "chase"

                self.move_towards(
                    player_rect.centerx,
                    player_rect.centery,
                    walls,
                    1.4
                )

            else:

                self.state = "patrol"

                target = self.patrol_points[self.patrol_index]

                self.move_towards(
                    target[0],
                    target[1],
                    walls,
                    1.0
                )

                reached_x = abs(self.rect.centerx - target[0]) < 8
                reached_y = abs(self.rect.centery - target[1]) < 8

                if reached_x and reached_y:
                    self.patrol_index = (
                        self.patrol_index + 1
                    ) % len(self.patrol_points)

        return damage_to_player

    def direction_from(self, dx, dy):

        if abs(dx) > abs(dy):
            return "right" if dx > 0 else "left"

        return "down" if dy > 0 else "up"

    def move_towards(self, target_x, target_y, walls, speed_multiplier):

        dx = target_x - self.rect.centerx
        dy = target_y - self.rect.centery

        distance = (dx * dx + dy * dy) ** 0.5

        if distance == 0:
            return

        step_x = dx / distance * self.speed * speed_multiplier
        step_y = dy / distance * self.speed * speed_multiplier

        self.direction = self.direction_from(dx, dy)

        # Horizontal movement
        self.pos_x += step_x
        self.rect.x = int(self.pos_x)

        for wall in walls:

            if self.rect.colliderect(wall):

                self.pos_x -= step_x
                self.rect.x = int(self.pos_x)
                break

        # Vertical movement
        self.pos_y += step_y
        self.rect.y = int(self.pos_y)

        for wall in walls:

            if self.rect.colliderect(wall):

                self.pos_y -= step_y
                self.rect.y = int(self.pos_y)
                break

        self.frame += 0.12

        if self.frame >= 4:
            self.frame = 0.0

    def draw(self, screen, camera_x=0, camera_y=0):

        if self.dead:
            return

        if self.state == "attack":
            images = self.attack_frames[self.direction]
        else:
            images = self.walk_frames[self.direction]

        frame_index = min(int(self.frame), len(images) - 1)
        image = images[frame_index]

        if self.hurt_timer > 0:

            image = image.copy()

            image.fill(
                (120, 120, 120),
                special_flags=pygame.BLEND_RGB_ADD
            )

        draw_x = (
            self.rect.centerx
            - image.get_width() // 2
            - camera_x
        )

        draw_y = (
            self.rect.bottom
            - image.get_height()
            + 10
            - camera_y
        )

        screen.blit(image, (draw_x, draw_y))

    def draw_health_bar(self, screen):

        if self.dead:
            return

        screen_width = screen.get_width()

        bar_width = 400
        bar_height = 20

        x = screen_width // 2 - bar_width // 2
        y = 15

        health_ratio = self.health / self.max_health

        pygame.draw.rect(
            screen,
            (30, 0, 40),
            (x - 3, y - 3, bar_width + 6, bar_height + 6),
            border_radius=6
        )

        pygame.draw.rect(
            screen,
            (150, 0, 0),
            (x, y, int(bar_width * health_ratio), bar_height),
            border_radius=4
        )

        pygame.draw.rect(
            screen,
            (200, 120, 255),
            (x - 3, y - 3, bar_width + 6, bar_height + 6),
            2,
            border_radius=6
        )

        name = get_bar_font().render(
            "DARK LORD",
            True,
            (255, 255, 255)
        )

        screen.blit(
            name,
            (screen_width // 2 - name.get_width() // 2, y + bar_height + 6)
        )


class LootChest:

    def __init__(self, x, y, size=64):

        self.image = load_image(
            CHEST_IMAGE,
            size,
            "chest"
        )

        self.rect = self.image.get_rect(center=(x, y))
        self.opened = False

    def touched(self, player_rect):

        if player_rect.colliderect(self.rect):
            self.opened = True

        return self.opened

    def draw(self, screen, camera_x=0, camera_y=0):

        screen.blit(
            self.image,
            (
                self.rect.x - camera_x,
                self.rect.y - camera_y
            )
        )
