from scripts.settings import *
import math


class StackedSprite(pygame.sprite.Sprite):
    def __init__(self, app, name, pos, rot=0):
        super().__init__(app.main_group)

        self.app = app
        self.name = name
        self.pos = vec2(pos)
        self.player = app.player
        self.group = app.main_group

        self.attrs = STACKED_SPRITE_ATTRIBUTES[name]
        self.cache = app.cache.stacked_sprite_cache
        self.viewing_angle = app.cache.viewing_angle
        self.rotated_sprites = self.cache[name]['rotated_sprites']
        self.angle = 0
        self.screen_pos = vec2(0)
        self.rot = (rot % 360) // self.viewing_angle

    def transform(self):
        pos = self.pos - self.player.offset
        pos = pos.rotate_rad(self.player.angle)
        self.screen_pos = pos + CENTER

    def get_angle(self):
        self.angle = -math.degrees(self.player.angle) // self.viewing_angle + self.rot
        self.angle = int(self.angle % NUMBER_ANGLES)

    def update(self):
        self.transform()
        self.get_angle()
        self.get_image()

    def get_image(self):
        self.image = self.rotated_sprites[self.angle]
        self.rect = self.image.get_rect(center=self.screen_pos)
