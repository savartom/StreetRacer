import pygame

vec2 = pygame.math.Vector2

WINDOW_SIZE = WINDOW_WIDTH, WINDOW_HEIGHT = vec2(1000, 700)
CENTER = CENTER_WIDTH, CENTER_HEIGHT = WINDOW_SIZE // 2

BG_COLOR = (20, 30, 46)
NUMBER_ANGLES = 360

STACKED_SPRITE_ATTRIBUTES = {
    'car1': {
        'path': 'data/images/cars-0.png',
        'number_layers': 13,
        'scale': 8,
    },
    'car2': {
        'path': 'data/images/cars-1.png',
        'number_layers': 14,
        'scale': 8,
    }
}
