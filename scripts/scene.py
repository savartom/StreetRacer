from scripts.stacked_sprite import *
from random import uniform

# Обозначения для двумерного списка карты
PP = 'player'
R, B, O, TT = 'nissan_silvia', 'volkswagen_golf', 'dodge_challenger', 'tree'
D3, D4, D1, D2, D5, D6, D7, D8, D9, D0 = 'road1', 'road2', 'road3', 'road4', 'road5', 'road6', 'road7', 'road8', 'road9', 'road0'
# Карта
MAP = [
[00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00],
[00, 00, 00, 00, D2, D6, D3, 00, 00, 00, 00, 00, 00, D2, D6, D6, D3, 00, 00, TT, D8, D6, D9, TT, 00],
[00, 00, 00, 00, D5, TT, D5, 00, 00, 00, 00, 00, 00, D5, 00, 00, D5, 00, TT, D8, D0, 00, D7, D9, 00],
[00, 00, 00, 00, D5, TT, D5, 00, 00, 00, 00, 00, 00, D5, 00, TT, D5, TT, D8, D0, 00, 00, 00, D5, 00],
[00, 00, 00, 00, D5, TT, D5, 00, 00, 00, 00, 00, 00, D5, 00, 00, D5, 00, D5, 00, 00, 00, 00, D5, 00],
[00, 00, 00, 00, D5, TT, D5, 00, 00, 00, 00, 00, 00, D5, 00, TT, D5, TT, D5, 00, 00, 00, D2, D4, 00],
[00, 00, 00, 00, D5, TT, D1, D3, 00, 00, 00, 00, 00, D5, 00, 00, D5, 00, D5, 00, 00, 00, D5, TT, 00],
[00, 00, 00, D8, D0, 00, 00, D5, 00, 00, 00, 00, 00, D5, 00, TT, D5, TT, D5, 00, 00, 00, D1, D3, 00],
[00, 00, D8, D0, 00, 00, 00, D5, 00, 00, 00, 00, 00, D5, 00, 00, D5, 00, D7, D9, 00, 00, TT, D5, 00],
[00, D2, D0, 00, 00, 00, 00, D5, 00, 00, 00, 00, 00, D5, 00, TT, D5, TT, 00, D5, 00, 00, D2, D4, 00],
[00, D5, 00, 00, 00, 00, 00, D7, D9, 00, 00, 00, D8, D0, 00, 00, D5, 00, 00, D5, 00, 00, D5, TT, 00],
[00, D5, 00, 00, 00, 00, 00, 00, D7, D9, TT, D8, D0, 00, 00, TT, D5, TT, 00, D7, D9, 00, D1, D3, 00],
[00, D5, 00, 00, 00, 00, 00, 00, 00, D7, D6, D0, 00, 00, 00, 00, D5, 00, 00, 00, D5, 00, TT, D5, 00],
[00, D5, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, TT, D5, TT, 00, 00, D5, 00, D2, D4, 00],
[00, D5, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, D5, 00, 00, 00, D5, 00, D5, TT, 00],
[00, D7, D9, 00, 00, D2, D3, D2, D3, D2, D6, D3, 00, 00, 00, 00, D7, D9, TT, D8, D0, 00, D1, D3, 00],
[00, TT, D5, 00, 00, D5, D5, D5, D5, D5, TT, D5, 00, 00, 00, 00, 00, D7, D6, D0, 00, 00, 00, D5, 00],
[00, 00, D5, 00, 00, D5, D5, D5, D5, D5, 00, D5, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, D5, 00],
[00, 00, D7, D9, 00, D5, D5, D5, D5, D5, 00, D5, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, D8, D0, 00],
[00, 00, 00, D5, 00, D5, D5, D5, D5, D5, 00, D5, 00, 00, D2, D6, D3, 00, 00, 00, 00, D8, D0, TT, 00],
[00, TT, TT, D5, 00, D5, D5, D5, D5, D5, 00, D5, TT, TT, D5, TT, D5, 00, 00, 00, D8, D0, TT, 00, 00],
[00, PP, TT, D1, D6, D4, D1, D4, D1, D4, 00, D1, D6, D6, D4, TT, D1, D6, D6, D6, D0, TT, 00, 00, 00],
[00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00, 00],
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
                elif name == 'tree':
                    StackedSprite(self.app, name=name, pos=random_position(pos), rot=random_rotate())
                elif name:
                    StackedSprite(self.app, name=name, pos=pos)
