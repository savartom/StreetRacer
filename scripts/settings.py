import pygame

vec2 = pygame.math.Vector2

WINDOW_SIZE = WINDOW_WIDTH, WINDOW_HEIGHT = vec2(1000, 700)
CENTER = CENTER_WIDTH, CENTER_HEIGHT = WINDOW_SIZE // 2


PLAYER_SPEED = 0.4
PLAYER_ROT_SPEED = 0.0015

BG_COLOR = (20, 30, 46)
NUMBER_ANGLES = 360

STACKED_SPRITE_ATTRIBUTES = {
    'car1': {
        'path': 'data/images/cars-0.png',
        'number_layers': 13,
        'scale': 7,
    },
    'car2': {
        'path': 'data/images/cars-1.png',
        'number_layers': 14,
        'scale': 7,
    },
    'first_car': {
        'path': 'data/images/first_car.png',
        'number_layers': 10,
        'scale': 7,
    },
    'second_car': {
        'path': 'data/images/second_car.png',
        'number_layers': 10,
        'scale': 7,
    },
    'road': {
        'path': 'data/images/road.png',
        'number_layers': 1,
        'scale': 7,
    },
    'grass': {
        'path': 'data/images/grass.png',
        'number_layers': 1,
        'scale': 7,
    }
}
