import pygame.sprite
from scripts.settings import *
from scripts.stacked_sprite import StackedSprite
import math


# Класс игрока
class Player(StackedSprite):
    def __init__(self, app, name):
        super().__init__(app, name, (0, -CENTER_HEIGHT // 2))
        self.camera.set_target(self)
        # Смещение
        self.camera_offset = vec2(0)
        # Вектор движения
        self.movement = vec2(0)
        # Скорость
        self.speed = 0
        # Угол поворота камеры
        self.camera_angle = 0
        # Угол поворота руля
        self.steering_angle = 0
        # Атрибуты автомобиля
        self.cars_attrs = CARS_ATTRIBUTES[name]
        # Максимальная скорость
        self.max_speed = self.cars_attrs['max_speed']
        # Увеличение скорости при газе
        self.gas = self.cars_attrs['gas']
        # Уменьшение скорости при тормозе
        self.brake = self.cars_attrs['brake']
        # Максимальное ускорение автомобиля
        self.acceleration = self.cars_attrs['acceleration']
        # Замедление автомобиля
        self.slowdown = self.cars_attrs['slowdown']
        # Максимальный угол поворота
        self.max_angle = self.cars_attrs['max_rotation_angle']
        # Шаг поворота руля
        self.step_angle = self.cars_attrs['step_rotation_angle']

    # Управление игроком
    def control(self):
        # Скорость поворота камеры
        rot_speed = PLAYER_ROT_SPEED * self.app.delta_time

        # Обработка поворота мира вокруг игрока
        pressed_keys = pygame.key.get_pressed()
        if pressed_keys[pygame.K_LEFT]:
            self.camera_angle -= rot_speed
        if pressed_keys[pygame.K_RIGHT]:
            self.camera_angle += rot_speed

        gas = self.gas * self.app.delta_time
        brake = self.brake * self.app.delta_time
        acceleration = self.acceleration * self.app.delta_time
        slowdown = self.slowdown * self.app.delta_time
        max_angle = self.max_angle * self.app.delta_time
        step_angle = self.step_angle * self.app.delta_time

        # Обработка движения игрока
        if pressed_keys[pygame.K_w]:
            self.speed += gas
        if pressed_keys[pygame.K_s]:
            self.speed -= brake
        if pressed_keys[pygame.K_a] and self.speed > 0.1:
            self.rot += math.degrees(step_angle)
            self.camera_angle += step_angle
            self.steering_angle -= step_angle
        if pressed_keys[pygame.K_d] and self.speed > 0.1:
            self.rot -= math.degrees(step_angle)
            self.camera_angle -= step_angle
            self.steering_angle += step_angle

        self.speed = min(self.max_speed, max(-self.max_speed, self.speed))
        if self.speed != 0:
            self.speed += (-1 if self.speed > 0 else 1) * slowdown

        self.movement = vec2(0, -self.speed).rotate_rad(self.steering_angle)

    # Обновление спрайта
    def update(self):
        super().update()
        self.control()
        self.move()
        self.camera.update()

    # Движение игрока
    def move(self):
        self.pos += self.movement
        self.camera_offset += self.movement
