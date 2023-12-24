import pygame

# Короткое название для двумерного вектора
vec2 = pygame.math.Vector2

# Размеры экрана
WINDOW_SIZE = WINDOW_WIDTH, WINDOW_HEIGHT = vec2(1000, 700)
# Центра экрана
CENTER = CENTER_WIDTH, CENTER_HEIGHT = WINDOW_SIZE // 2

# Размер тайла на карте
TILE_SIZE = 500

# Скорость игрока
PLAYER_SPEED = 1
# Скорость поворота игрока
PLAYER_ROT_SPEED = 0.0015

# Цвет фона
BG_COLOR = 'olivedrab'
# Количество углов обзора
NUMBER_ANGLES = 360

CARS_ATTRIBUTES = {
    'dodge_challenger': {
        'max_speed': 1,
        'gas': 0.001,
        'brake': 0.001,
        'acceleration': 0.001,
        'slowdown': 0.0005,
        'max_rotation_angle': 1,
        'step_rotation_angle': 0.002,
    }
}

# Словарь словарей объектов
STACKED_SPRITE_ATTRIBUTES = {
    'dodge_challenger': {
        'path': 'data/images/third_car.png',
        'number_layers': 10,
        'scale': 4,
        'y_offset': 0,
    },
    'first_car': {
        'path': 'data/images/first_car.png',
        'number_layers': 10,
        'scale': 4,
        'y_offset': 0,
    },
    'second_car': {
        'path': 'data/images/second_car.png',
        'number_layers': 10,
        'scale': 4,
        'y_offset': 0,
    },
    'road': {
        'path': 'data/images/road.png',
        'number_layers': 1,
        'scale': 10,
        'y_offset': 0,
    },
    'grass': {
        'path': 'data/images/grass.png',
        'number_layers': 1,
        'scale': 4,
        'y_offset': 0,
    },
    'blue_tree': {
        'path': 'data/images/blue_tree.png',
        'number_layers': 43,
        'scale': 4,
        'y_offset': -170,
    }
}
