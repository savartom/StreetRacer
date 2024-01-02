import pygame
import os
import sys


class Arrow:
    def __init__(self, position, peace_image, hover_image):
        self.image = peace_image
        self.images = peace_image, hover_image
        self.pos_x, self.pos_y = position
        self.rect = self.image.get_rect(center=(self.pos_x, self.pos_y))

    def update(self, screen):
        screen.blit(self.image, self.rect)

    def hover(self):
        if self.rect.collidepoint(pygame.mouse.get_pos()):
            self.image = self.images[1]
        else:
            self.image = self.images[0]

    def click(self):
        if self.rect.collidepoint(pygame.mouse.get_pos()):
            return True
        return False
