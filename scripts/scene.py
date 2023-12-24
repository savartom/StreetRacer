from scripts.stacked_sprite import *
from random import uniform

# Обозначения для двумерного списка карты
P = 'player'
R, B, O, T = 'first_car', 'second_car', 'dodge_challenger', 'blue_tree'
D, G = 'road', 'grass'
# Карта
MAP = [
    [T, 0, 0, T, 0, T, 0, 0, T],
    [0, D, D, D, 0, D, D, D, 0],
    [0, D, T, D, 0, D, T, D, 0],
    [0, D, 0, D, 0, D, 0, D, 0],
    [0, D, R, D, P, D, B, D, 0],
    [0, D, 0, D, D, D, 0, D, 0],
    [0, D, 0, T, 0, T, 0, D, 0],
    [0, D, D, D, D, D, D, D, 0],
    [T, 0, 0, T, 0, T, 0, 0, T],
]
# Размеры карты
MAP_SIZE = MAP_WIDTH, MAP_HEIGHT = vec2(len(MAP), len(MAP[0]))
# Центр карты
MAP_CENTER = MAP_SIZE / 2


# Класс карты
class Scene:
    def __init__(self, app):
        # Приложение
        self.app = app
        # Загрузить карту и объекты
        self.load_scene()

    # Загрузить карту и объекты
    def load_scene(self):
        # Функция случайного угла поворота
        random_rotate = lambda: uniform(0, 360)
        # Функция случайного изменения позиции
        random_position = lambda pos: pos + vec2(uniform(-0.25, 0.25))
        # Проходим по всем клеткам
        for j, row in enumerate(MAP):
            for i, name in enumerate(row):
                # Позиция объекта
                pos = vec2(i, j) + vec2(0.5)
                if name == 'player':
                    self.app.player.camera_offset = pos * TILE_SIZE
                    self.app.player.pos = pos * TILE_SIZE
                elif name == 'road':
                    StackedSprite(self.app, name=name, pos=pos)
                elif name:
                    StackedSprite(self.app, name=name, pos=random_position(pos), rot=random_rotate())
