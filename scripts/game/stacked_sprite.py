from scripts.settings import *
import math


# Класса спрайта, использующего технику sprite stacking
class StackedSprite(pygame.sprite.Sprite):
    def __init__(self, app, name, pos, rot=0):
        super().__init__(app.main_group, app.collision_group)
        # Приложение
        self.app = app
        # Имя спрайта
        self.name = name
        # Позиция спрайта
        self.pos = vec2(pos) * TILE_SIZE
        # Камера
        self.camera = app.camera
        # Основная группа спрайтов
        self.group = app.main_group
        # Атрибуты
        self.attrs = STACKED_SPRITE_ATTRIBUTES.get(name, {'y_offset': -10})
        # Смещение по координате y
        self.y_offset = vec2(0, self.attrs.get('y_offset', 0))
        # Класс кеширования
        self.cache = app.cache.stacked_sprite_cache
        # Угол обзора
        self.viewing_angle = app.cache.viewing_angle
        # Словарь изображений
        self.rotated_sprites = self.cache[name]['rotated_sprites']
        self.screen_pos = vec2()
        self.rot = rot
        self.radius = math.ceil(vec2(self.cache[name]['footprint'].get_size()).length() / 2 +
                                (160 if name in ('oak', 'birch', 'maple', 'pine', 'tent', 'flag') else 16))

    def get_angle(self):
        self.angle = round(self.rot - math.degrees(self.camera.angle)) % 360

    def get_image(self):
        self.image = self.rotated_sprites[self.angle]
        self.rect = self.image.get_rect(center=self.screen_pos + self.y_offset)
