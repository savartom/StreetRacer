import pygame

# Короткое название для двумерного вектора
vec2 = pygame.math.Vector2

# Размеры экрана
WINDOW_SIZE = WINDOW_WIDTH, WINDOW_HEIGHT = vec2(600, 400)
# Центра экрана
CENTER = CENTER_WIDTH, CENTER_HEIGHT = WINDOW_SIZE // 2
# Смещение игрока на экране
PLAYER_OFFSET = CENTER_HEIGHT // 2 + 30

# Размер тайла на карте
TILE_SIZE = 219

# Цвет фона
BG_COLOR = '#729809'
# Количество углов обзора
NUMBER_ANGLES = 360

CARS_ATTRIBUTES = {
    'volkswagen_golf': {
        'max_speed': 1,
        'reverse_speed': 0.5,
        'gas': 0.0004,
        'brake': 0.0004,
        'slowdown': 0.00001,
        'camera_rotation_angle': 0.001,
        'max_rotation_angle': 0.1,
        'step_rotation_angle': 0.0024,
    },
    'ford_f': {
        'max_speed': 1,
        'reverse_speed': 0.5,
        'gas': 0.0004,
        'brake': 0.0004,
        'slowdown': 0.00001,
        'camera_rotation_angle': 0.001,
        'max_rotation_angle': 0.1,
        'step_rotation_angle': 0.0024,
    },
    'toyota_land_cruiser': {
        'max_speed': 1,
        'reverse_speed': 0.5,
        'gas': 0.0004,
        'brake': 0.0004,
        'slowdown': 0.00001,
        'camera_rotation_angle': 0.001,
        'max_rotation_angle': 0.1,
        'step_rotation_angle': 0.0024,
    },
    'nissan_silvia': {
        'max_speed': 1,
        'reverse_speed': 0.5,
        'gas': 0.0004,
        'brake': 0.0004,
        'slowdown': 0.00001,
        'camera_rotation_angle': 0.001,
        'max_rotation_angle': 0.1,
        'step_rotation_angle': 0.0024,
    },
    'dodge_challenger': {
        'max_speed': 1,
        'reverse_speed': 0.5,
        'gas': 0.0004,
        'brake': 0.0004,
        'slowdown': 0.00001,
        'camera_rotation_angle': 0.001,
        'max_rotation_angle': 0.1,
        'step_rotation_angle': 0.0024,
    },
}

# Словарь словарей объектов
STACKED_SPRITE_ATTRIBUTES = {
    'dodge_challenger': {
        'path': 'data/images/cars/dodge_challenger.png',
        'number_layers': 10,
        'scale': 2,
        'y_offset': 0,
    },
    'nissan_silvia': {
        'path': 'data/images/cars/nissan_silvia.png',
        'number_layers': 10,
        'scale': 2,
        'y_offset': 0,
    },
    'volkswagen_golf': {
        'path': 'data/images/cars/volkswagen_golf.png',
        'number_layers': 11,
        'scale': 2,
        'y_offset': 0,
    },
    'ford_f': {
        'path': 'data/images/cars/ford_f.png',
        'number_layers': 11,
        'scale': 2,
        'y_offset': 0,
    },
    'toyota_land_cruiser': {
        'path': 'data/images/cars/toyota_land_cruiser.png',
        'number_layers': 13,
        'scale': 2,
        'y_offset': 0,
    },
}

MAP_ATTRIBUTES = {
    'green_forest': {
        'path': 'data/maps/green_forest',
        'scale': 4,
    }
}
