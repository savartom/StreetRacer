import pygame
import os
import sys


# Класс Кнопки.
class Button:
    def __init__(self, background, position, text, font, peace_color, hover_color):
        # Инициализируем кнопку.
        # Сохраняем текст кнопки и его шрифт.
        # Сохраняем и устанавливаем нужные изображения для кнопки.
        # Получаем координаты и нужные размеры для отображения на экране.
        self.background = background
        self.pos_x, self.pos_y = position
        self.font = font
        self.label = text
        self.text = self.font.render(text, True, peace_color)
        self.colors = peace_color, hover_color
        if background is None:
            self.background = self.text
        self.rect = self.background.get_rect(center=(self.pos_x, self.pos_y))
        self.text_rect = self.text.get_rect(center=(self.pos_x, self.pos_y))

    # Функция для размещения кнопки на экране.
    def update(self, screen):
        if self.background is not None:
            screen.blit(self.background, self.rect)
        screen.blit(self.text, self.text_rect)

    # Функция проверяет навели ли на кнопку мышкой или же нет.
    # В соответствии с этим меняем внешний вид кнопки.
    def hover(self):
        if self.rect.collidepoint(pygame.mouse.get_pos()):
            self.text = self.font.render(self.label, True, self.colors[1])
        else:
            self.text = self.font.render(self.label, True, self.colors[0])

    # Функция, которая возвращает результат проверки нажатия на кнопку.
    def click(self):
        if self.rect.collidepoint(pygame.mouse.get_pos()):
            return True
        return False
