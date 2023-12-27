import pygame
import os
import sys


class Button:
    def __init__(self, size, background, position, text, font, peace_color, hover_color):
        if background:
            self.background = pygame.Surface(size)
            self.background.fill(background)
        self.pos_x, self.pos_y = position
        self.font = font
        self.label = text
        self.text = self.font.render(text, True, peace_color)
        self.colors = peace_color, hover_color
        if background is None:
            self.background = self.text
        self.rect = self.background.get_rect(center=(self.pos_x, self.pos_y))
        self.text_rect = self.text.get_rect(center=(self.pos_x, self.pos_y))

    def update(self, screen):
        if self.background is not None:
            screen.blit(self.background, self.rect)
        screen.blit(self.text, self.text_rect)

    def hover(self):
        if self.rect.collidepoint(pygame.mouse.get_pos()):
            self.text = self.font.render(self.label, True, self.colors[1])

    def click(self):
        if self.rect.collidepoint(pygame.mouse.get_pos()):
            return True
        return False
