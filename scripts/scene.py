from scripts.stacked_sprite import *
from random import uniform

# Обозначения для двумерного списка карты
P = 'player'
R, B, T = 'first_car', 'second_car', 'blue_tree'
# Карта
MAP = [
    [0, T, T, T, 0, 0, 0, 0, 0],
    [0, T, T, T, 0, 0, 0, 0, 0],
    [0, 0, R, R, R, B, B, 0, 0],
    [0, 0, R, T, R, B, B, 0, 0],
    [0, 0, R, R, P, B, B, 0, 0],
    [0, 0, 0, B, 0, T, 0, 0, 0],
    [0, 0, B, 0, 0, 0, R, 0, 0],
    [0, T, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0],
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
                    self.app.player.offset = pos * TILE_SIZE
                elif name:
                    StackedSprite(self.app, name=name, pos=random_position(pos), rot=random_rotate())
