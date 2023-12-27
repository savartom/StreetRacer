import pytmx
from scripts.stacked_sprite import *
from scripts.tile import Tile
from random import uniform


# Класс карты
class Scene:
    def __init__(self, app, name):
        # Приложение
        self.app = app
        # Название карты
        self.name = name
        # Карта, высота, ширина
        self.map = self.height = self.width = None
        # Загрузить карту и объекты
        self.load_scene(name)

    # Загрузить карту и объекты
    def load_scene(self, name):
        # Название карты
        self.name = name
        # Карта
        self.map = pytmx.load_pygame(f'data/maps/{name}/road.tmx')
        # Высота
        self.height = self.map.height
        # Ширина
        self.width = self.map.width

        # Функция случайного угла поворота
        random_rotate = lambda: uniform(0, 360)
        # Функция случайного изменения позиции
        random_position = lambda pos: pos + vec2(uniform(-0.25, 0.25))

        void_tile = len(self.app.cache.map_cache[name])
        # Проходим по всем клеткам
        for i in range(self.height):
            for j in range(self.width):
                tile_id = self.map.tiledgidmap[self.map.get_tile_gid(j, i, 0)]
                if tile_id != void_tile:
                    # Позиция объекта
                    pos = vec2(j, i)
                    Tile(self.app, name, tile_id, pos)
        # Положение игрока
        pos = vec2(self.width // 2, self.height // 2) * TILE_SIZE
        self.app.player.camera_offset = pos
        self.app.player.pos = pos
