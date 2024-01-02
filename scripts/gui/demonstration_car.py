from scripts.settings import *
import math


class DemonstrationSprite(pygame.sprite.Sprite):
    def __init__(self, app, name, pos):
        super().__init__(app.demo_group)

        self.app = app
        self.name = name
        self.pos = vec2(pos)
        self.group = app.demo_group

        self.attrs = STACKED_SPRITE_ATTRIBUTES[name]
        self.cache = app.cache.stacked_sprite_cache
        self.viewing_angle = app.cache.viewing_angle
        self.rotated_sprites = self.cache[name]['rotated_sprites']
        self.angle = 0

    def get_angle(self):
        self.angle = -math.degrees(self.app.time) // self.viewing_angle
        self.angle = int(self.angle % NUMBER_ANGLES)

    def update(self):
        self.get_angle()
        self.get_image()

    def get_image(self):
        image = self.rotated_sprites[self.angle]
        self.image = pygame.transform.scale(image, vec2(image.get_size()) * 2)
        self.rect = self.image.get_rect(center=self.pos)
