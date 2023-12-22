import pygame.sprite

from scripts.settings import *
import math


class Player(pygame.sprite.Sprite):
    def __init__(self, app):
        self.app = app
        self.group = app.main_group
        super().__init__(self.group)
        size = vec2([50, 50])
        self.image = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.circle(self.image, 'red', size / 2, size[0] / 2)
        self.rect = self.image.get_rect(center=CENTER)

        self.offset = vec2(0)
        self.inc = vec2(0)
        self.angle = 0

    def control(self):
        self.inc = vec2(0)
        speed = PLAYER_SPEED * self.app.delta_time
        rot_speed = PLAYER_ROT_SPEED * self.app.delta_time

        pressed_keys = pygame.key.get_pressed()
        if pressed_keys[pygame.K_LEFT]:
            self.angle += rot_speed
        if pressed_keys[pygame.K_RIGHT]:
            self.angle -= rot_speed

        if pressed_keys[pygame.K_w]:
            self.inc += vec2(0, -speed).rotate_rad(-self.angle)
        if pressed_keys[pygame.K_s]:
            self.inc += vec2(0, speed).rotate_rad(-self.angle)
        if pressed_keys[pygame.K_a]:
            self.inc += vec2(-speed, 0).rotate_rad(-self.angle)
        if pressed_keys[pygame.K_d]:
            self.inc += vec2(speed, 0).rotate_rad(-self.angle)

        if self.inc.x and self.inc.y:
            self.inc *= 1 / math.sqrt(2)

    def update(self):
        self.control()
        self.move()

    def move(self):
        self.offset += self.inc
