"""Prepaint one extra repeat so scrolling only needs a shifted blit."""
import pygame
from scripts.settings import WINDOW_SIZE


class BackgroundMain:
    def __init__(self, size, color, alternate=None):
        self.period = size * (2 if alternate else 1)
        self.offset = 0
        self.image = pygame.Surface(WINDOW_SIZE * 2 + (self.period, self.period))
        for y in range(0, self.image.get_height(), size):
            for x in range(0, self.image.get_width(), size):
                rect = (x, y, size, size)
                odd = (x // size + y // size) % 2
                self.image.fill(alternate if odd and alternate else color, rect)
                if not alternate:
                    pygame.draw.rect(self.image, 'white', rect, 4)

    def update(self):
        self.offset = (self.offset + 5) % self.period

    def draw(self, screen):
        screen.blit(self.image, (-self.offset, -self.offset))


class BackgroundLobby(BackgroundMain):
    def __init__(self, size, colors):
        super().__init__(size, *colors)
