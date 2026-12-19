from scripts.settings import *
import math


# Класс тайла
class Tile(pygame.sprite.Sprite):
    def __init__(self, app, map_name, tile_id, pos):
        super().__init__(app.tile_group)
        # Приложение
        self.app = app
        # Имя спрайта
        self.name = tile_id
        # Позиция спрайта
        self.pos = vec2(pos) * TILE_SIZE
        # Камера
        self.camera = app.camera
        # Основная группа спрайтов
        self.group = app.tile_group
        # Класс кеширования
        self.cache = app.cache.map_cache
        # Угол обзора
        self.viewing_angle = app.cache.viewing_angle
        # Словарь изображений
        self.rotated_sprites = self.cache[map_name]['map'][tile_id]
        # Угол поворота
        self.angle = 0
        self.radius = 160
        # Позиция на экране
        self.screen_pos = vec2(0)

    # Перемещение спрайта
    def get_angle(self):
        self.angle = round(-math.degrees(self.camera.angle)) % 360

    def get_image(self):
        self.image = self.rotated_sprites[self.angle]
        self.rect = self.image.get_rect(center=self.screen_pos)
