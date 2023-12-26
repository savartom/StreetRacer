import pygame

# Короткое название для двумерного вектора
vec2 = pygame.math.Vector2

# Размеры экрана
WINDOW_SIZE = WINDOW_WIDTH, WINDOW_HEIGHT = vec2(1200, 800)
# Центра экрана
CENTER = CENTER_WIDTH, CENTER_HEIGHT = WINDOW_SIZE // 2

# Размер тайла на карте
TILE_SIZE = 550

# Скорость игрока
PLAYER_SPEED = 1
# Скорость поворота игрока
PLAYER_ROT_SPEED = 0.0015

# Цвет фона
BG_COLOR = '#729809'
# Количество углов обзора
NUMBER_ANGLES = 360

CARS_ATTRIBUTES = {
    'volkswagen_golf': {
        'max_speed': 2.0,
        'reverse_speed': 1,
        'gas': 0.0005,
        'brake': 0.001,
        'slowdown': 0.0001,
        'camera_rotation_angle': 0.001,
        'max_rotation_angle': 0.1,
        'step_rotation_angle': 0.0028,
    },
    'ford_f': {
        'max_speed': 2.2,
        'reverse_speed': 1.5,
        'gas': 0.0006,
        'brake': 0.0025,
        'slowdown': 0.0001,
        'camera_rotation_angle': 0.001,
        'max_rotation_angle': 0.1,
        'step_rotation_angle': 0.0026,
    },
    'nissan_silvia': {
        'max_speed': 2.8,
        'reverse_speed': 1,
        'gas': 0.0007,
        'brake': 0.003,
        'slowdown': 0.0001,
        'camera_rotation_angle': 0.001,
        'max_rotation_angle': 0.1,
        'step_rotation_angle': 0.002,
    },
    'dodge_challenger': {
        'max_speed': 3,
        'reverse_speed': 1,
        'gas': 0.0008,
        'brake': 0.0035,
        'slowdown': 0.0001,
        'camera_rotation_angle': 0.001,
        'max_rotation_angle': 0.1,
        'step_rotation_angle': 0.0016,
    },
}

# Словарь словарей объектов
STACKED_SPRITE_ATTRIBUTES = {
    'dodge_challenger': {
        'path': 'data/images/cars/dodge_challenger.png',
        'number_layers': 10,
        'scale': 4,
        'y_offset': 0,
    },
    'nissan_silvia': {
        'path': 'data/images/cars/nissan_silvia.png',
        'number_layers': 10,
        'scale': 4,
        'y_offset': 0,
    },
    'volkswagen_golf': {
        'path': 'data/images/cars/volkswagen_golf.png',
        'number_layers': 11,
        'scale': 4,
        'y_offset': 0,
    },
    'ford_f': {
        'path': 'data/images/cars/ford_f.png',
        'number_layers': 11,
        'scale': 4,
        'y_offset': 0,
    },
    'tree': {
        'path': 'data/images/objects/tree.png',
        'number_layers': 36,
        'scale': 8,
        'y_offset': 0,
    },
    'road1': {
        'path': 'data/images/objects/road1.png',
        'number_layers': 1,
        'scale': 10,
        'y_offset': 10,
        'outline': False,
    },
    'road2': {
        'path': 'data/images/objects/road2.png',
        'number_layers': 1,
        'scale': 10,
        'y_offset': 10,
        'outline': False,
    },
    'road3': {
        'path': 'data/images/objects/road3.png',
        'number_layers': 1,
        'scale': 10,
        'y_offset': 10,
        'outline': False,
    },
    'road4': {
        'path': 'data/images/objects/road4.png',
        'number_layers': 1,
        'scale': 10,
        'y_offset': 10,
        'outline': False,
    },
    'road5': {
        'path': 'data/images/objects/road5.png',
        'number_layers': 1,
        'scale': 10,
        'y_offset': 10,
        'outline': False,
    },
    'road6': {
        'path': 'data/images/objects/road6.png',
        'number_layers': 1,
        'scale': 10,
        'y_offset': 10,
        'outline': False,
    },
    'road7': {
        'path': 'data/images/objects/road7.png',
        'number_layers': 1,
        'scale': 10,
        'y_offset': 10,
        'outline': False,
    },
    'road8': {
        'path': 'data/images/objects/road8.png',
        'number_layers': 1,
        'scale': 10,
        'y_offset': 10,
        'outline': False,
    },
    'road9': {
        'path': 'data/images/objects/road9.png',
        'number_layers': 1,
        'scale': 10,
        'y_offset': 10,
        'outline': False,
    },
    'road0': {
        'path': 'data/images/objects/road0.png',
        'number_layers': 1,
        'scale': 10,
        'y_offset': 10,
        'outline': False,
    },
}
