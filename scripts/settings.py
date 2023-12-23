import pygame

# Короткое название для двумерного вектора
vec2 = pygame.math.Vector2

# Размеры экрана
WINDOW_SIZE = WINDOW_WIDTH, WINDOW_HEIGHT = vec2(1000, 700)
# Центра экрана
CENTER = CENTER_WIDTH, CENTER_HEIGHT = WINDOW_SIZE // 2

# Размер тайла на карте
TILE_SIZE = 250

# Скорость игрока
PLAYER_SPEED = 0.4
# Скорость поворота игрока
PLAYER_ROT_SPEED = 0.0015

# Цвет фона
BG_COLOR = 'olivedrab'
# Количество углов обзора
NUMBER_ANGLES = 60

# Словарь словарей сущностей
ENTITY_SPRITE_ATTRIBUTES = {
    'player': {
        'path': 'data/images/player.png',
        'number_layers': 7,
        'scale': 0.35,
        'y_offset': 0,
    },
}

# Словарь словарей объектов
STACKED_SPRITE_ATTRIBUTES = {
    'first_car': {
        'path': 'data/images/first_car.png',
        'number_layers': 10,
        'scale': 7,
        'y_offset': 0,
    },
    'second_car': {
        'path': 'data/images/second_car.png',
        'number_layers': 10,
        'scale': 7,
        'y_offset': 0,
    },
    'road': {
        'path': 'data/images/road.png',
        'number_layers': 1,
        'scale': 7,
        'y_offset': 0,
    },
    'grass': {
        'path': 'data/images/grass.png',
        'number_layers': 1,
        'scale': 7,
        'y_offset': 0,
    },
    'blue_tree': {
        'path': 'data/images/blue_tree.png',
        'number_layers': 43,
        'scale': 7,
        'y_offset': -170,
    }
}
