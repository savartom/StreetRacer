import sys
import pygame
from scripts.settings import BG_COLOR
from scripts.demonstration_car import DemonstrationSprite
from scripts.cache import Cache


class DemoApp:
    def __init__(self, screen, cache, name_car):
        self.screen = screen
        self.clock = pygame.time.Clock()  # Часы
        self.time = 0  # Время, прошедшее с начала запуска
        self.delta_time = 0.01  # Время, прошедшее с прошлой работы цикла
        self.cache = cache
        self.demo_group = pygame.sprite.Group()
        DemonstrationSprite(self, name=name_car, pos=(screen.get_width() // 2,
                                                      screen.get_height() // 2))

    def get_time(self):
        self.time = pygame.time.get_ticks() * 0.001

    def update(self):
        self.demo_group.update()
        self.delta_time = self.clock.tick()

    def draw(self):
        self.screen.fill(pygame.Color('#004953'))
        self.screen.set_colorkey(pygame.Color('#004953'))
        self.demo_group.draw(self.screen)

    def run(self):
        self.get_time()
        self.update()
        self.draw()
