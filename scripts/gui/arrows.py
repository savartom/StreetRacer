import pygame
import os
import sys


# Класс Кнопки-Стрелочки(в дальнейшем может использоваться как кнопка с меняющимся оформлением).
class Arrow:
    def __init__(self, position, peace_image, hover_image):
        # Инициализируем кнопку.
        # Сохраняем и устанавливаем нужные изображения для кнопки.
        # Получаем координаты и нужные размеры для отображения на экране.
        self.image = peace_image
        self.images = peace_image, hover_image
        self.pos_x, self.pos_y = position
        self.rect = self.image.get_rect(center=(self.pos_x, self.pos_y))

    # Функция для размещения кнопки на экране.
    def update(self, screen):
        screen.blit(self.image, self.rect)

    # Функция проверяет навели ли на кнопку мышкой.
    # В соответствии с этим меняем внешний вид кнопки.
    def hover(self):
        if self.rect.collidepoint(pygame.mouse.get_pos()):
            self.image = self.images[1]
        else:
            self.image = self.images[0]

    # Функция, которая возвращает результат проверки нажатия на кнопку.
    def click(self):
        if self.rect.collidepoint(pygame.mouse.get_pos()):
            return True
        return False
