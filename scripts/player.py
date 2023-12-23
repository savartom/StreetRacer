import pygame.sprite
from scripts.settings import *
from scripts.entity import BaseEntity
import math


# Класс игрока
class Player(BaseEntity):
    def __init__(self, app, name='player'):
        super().__init__(app, name)

        self.group.change_layer(self, CENTER.y)
        # Размеры спрайта
        self.rect = self.image.get_rect(center=CENTER)

        # Смещение
        self.offset = vec2(0)
        # Вектор движения
        self.inc = vec2(0)
        # Угол поворота
        self.angle = 0

    # Управление игроком
    def control(self):
        # Вектор движения
        self.inc = vec2(0)
        # Скорость движения игрока
        speed = PLAYER_SPEED * self.app.delta_time
        # Скорость поворота игрока
        rot_speed = PLAYER_ROT_SPEED * self.app.delta_time

        # Обработка поворота мира вокруг игрока
        pressed_keys = pygame.key.get_pressed()
        if pressed_keys[pygame.K_LEFT]:
            self.angle += rot_speed
        if pressed_keys[pygame.K_RIGHT]:
            self.angle -= rot_speed

        # Обработка движения игрока
        if pressed_keys[pygame.K_w]:
            self.inc += vec2(0, -speed).rotate_rad(-self.angle)
        if pressed_keys[pygame.K_s]:
            self.inc += vec2(0, speed).rotate_rad(-self.angle)
        if pressed_keys[pygame.K_a]:
            self.inc += vec2(-speed, 0).rotate_rad(-self.angle)
        if pressed_keys[pygame.K_d]:
            self.inc += vec2(speed, 0).rotate_rad(-self.angle)

        # Нормализация вектора движения
        if self.inc.x and self.inc.y:
            self.inc *= 1 / math.sqrt(2)

    # Обновление спрайта
    def update(self):
        super().update()
        self.control()
        self.move()

    # Движение игрока
    def move(self):
        self.offset += self.inc
