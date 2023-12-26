import pygame.sprite
from scripts.settings import *
from scripts.stacked_sprite import StackedSprite
import math


# Класс игрока
class Player(StackedSprite):
    def __init__(self, app, name):
        super().__init__(app, name, (0, 0))
        self.camera.set_target(self)
        # Смещение
        self.camera_offset = vec2(0)
        # Вектор движения
        self.movement = vec2(0)
        # Скорость
        self.speed = 0
        self.steering_wheel = 0
        # Угол поворота камеры
        self.camera_angle = 0
        # Угол поворота руля
        self.steering_angle = 0
        # Атрибуты автомобиля
        self.cars_attrs = CARS_ATTRIBUTES[name]
        # Максимальная скорость
        self.max_speed = self.cars_attrs['max_speed']
        self.reverse_speed = self.cars_attrs['reverse_speed']
        # Увеличение скорости при газе
        self.gas = self.cars_attrs['gas']
        # Уменьшение скорости при тормозе
        self.brake = self.cars_attrs['brake']
        # Замедление автомобиля
        self.slowdown = self.cars_attrs['slowdown']
        self.camera_rotation_angle = self.cars_attrs['camera_rotation_angle']
        # Максимальный угол поворота
        self.max_angle = self.cars_attrs['max_rotation_angle']
        # Шаг поворота руля
        self.step_angle = self.cars_attrs['step_rotation_angle']
        self.acceleration_offset = 0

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
        slowdown = self.slowdown * self.app.delta_time
        step_angle = self.step_angle * self.app.delta_time
        camera_rot = self.camera_rotation_angle * self.app.delta_time

        # Обработка движения игрока
        if pressed_keys[pygame.K_w] or pressed_keys[pygame.K_UP]:
            self.speed += gas
            self.acceleration_offset += 40 * gas
        if pressed_keys[pygame.K_s] or pressed_keys[pygame.K_DOWN]:
            self.speed -= brake
            self.acceleration_offset -= 80 * gas
        if pressed_keys[pygame.K_a] and abs(self.speed) > 0.01:
            self.rot += math.degrees(step_angle)
            self.steering_angle -= step_angle
            self.steering_wheel -= step_angle
        if pressed_keys[pygame.K_d] and abs(self.speed) > 0.01:
            self.rot -= math.degrees(step_angle)
            self.steering_angle += step_angle
            self.steering_wheel += step_angle

        sign = lambda x : 0 if x == 0 else abs(x) // x
        if abs(self.camera_angle + self.steering_angle) % math.tau < 0.003:
            self.camera_angle = -self.steering_angle
        elif abs(self.camera_angle + self.steering_angle) % math.tau > math.pi - 0.003:
            self.camera_angle = -self.steering_angle + sign(self.camera_angle + self.steering_angle) * (math.pi - 0.0031)
        else:
            self.camera_angle -= sign(self.camera_angle + self.steering_angle) * camera_rot

        self.steering_wheel = min(self.max_angle, max(-self.max_angle, self.steering_wheel))

        self.speed = min(self.max_speed, max(-self.reverse_speed, self.speed))
        if self.speed != 0:
            self.speed += (-1 if self.speed > 0 else 1) * slowdown

        self.acceleration_offset = max(0, min(self.acceleration_offset, 40 * self.speed))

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
