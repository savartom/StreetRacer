import pygame.sprite
from scripts.settings import *
from scripts.game.stacked_sprite import StackedSprite
from copy import deepcopy
import math


# Класс игрока
class Player(StackedSprite):
    def __init__(self, app, name):
        super().__init__(app, name, (0, 0))
        # Устанавливаем цель для камеры
        app.camera.set_target(self)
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
        # Максимальная скорость вперёд
        self.max_speed = self.cars_attrs['max_speed']
        # Максимальная скорость назад
        self.reverse_speed = self.cars_attrs['reverse_speed']
        # Увеличение скорости при газе
        self.gas = self.cars_attrs['gas']
        # Уменьшение скорости при тормозе
        self.brake = self.cars_attrs['brake']
        # Замедление автомобиля
        self.slowdown = self.cars_attrs['slowdown']
        # Угол поворота камеры
        self.camera_rotation_angle = self.cars_attrs['camera_rotation_angle']
        # Шаг поворота руля
        self.step_angle = self.cars_attrs['step_rotation_angle']
        # Смещение автомобиля от ускорения
        self.acceleration_offset = 0
        # Есть ли столкновение сейчас
        self.collision = False
        # Были ли столкновение до этого
        self.prev_collision = False
        self.prev = None
        self.remember()

    # Управление игроком
    def control(self):
        # Словарь клавиш
        pressed_keys = pygame.key.get_pressed()

        # Газ
        gas = self.gas * self.app.delta_time
        # Тормоз
        brake = self.brake * self.app.delta_time
        # Замедление
        slowdown = self.slowdown * self.app.delta_time
        # Угол поворота руля
        step_angle = self.step_angle * self.app.delta_time
        # Угол поворота камеры
        camera_rot = self.camera_rotation_angle * self.app.delta_time

        # Обработка движения игрока
        # Движение вперёд
        if pressed_keys[pygame.K_w] or pressed_keys[pygame.K_UP]:
            self.speed += gas
            self.acceleration_offset += 40 * gas
        # Движение назад
        if pressed_keys[pygame.K_s] or pressed_keys[pygame.K_DOWN]:
            self.speed -= brake
            self.acceleration_offset -= 80 * gas
        # Поворот налево
        if (pressed_keys[pygame.K_a] and self.speed > 0.0001 or
                pressed_keys[pygame.K_d] and self.speed < -0.0001):
            self.rot += math.degrees(step_angle)
            self.steering_angle -= step_angle
        # Поворот направо
        if (pressed_keys[pygame.K_a] and self.speed < -0.0001 or
                pressed_keys[pygame.K_d] and self.speed > 0.0001):
            self.rot -= math.degrees(step_angle)
            self.steering_angle += step_angle

        # Знак числа
        sign = lambda x : 0 if x == 0 else abs(x) // x
        # Угол поворота
        angle = self.camera_angle + self.steering_angle
        # Если углы почти равны
        if abs(angle) % math.tau < 0.003:
            self.camera_angle = -self.steering_angle
        # Если угол больше 180 градусов
        elif abs(angle) % math.tau > math.pi - 0.003:
            self.camera_angle = -self.steering_angle + sign(angle) * (math.pi - 0.0031)
        # Если угол в диапазоне (0;pi)
        else:
            self.camera_angle -= sign(angle) * camera_rot

        # Ограничиваем скорость
        self.speed = min(self.max_speed, max(-self.reverse_speed, self.speed))
        # Замедление работает, если скорость не нулевая
        if abs(self.speed) > 0.0003:
            self.speed += (-1 if self.speed > 0 else 1) * slowdown
        else:
            self.speed = 0

        # Ограничиваем смещение от ускорения
        self.acceleration_offset = max(0, min(self.acceleration_offset, 40 * self.speed))

        # Вычисляем вектор движения
        self.movement = vec2(0, -self.speed).rotate_rad(self.steering_angle)

    def remember(self):
        self.prev = {'speed': deepcopy(self.speed),
                     'acceleration_offset': deepcopy(self.acceleration_offset),
                     'rot': deepcopy(self.rot),
                     'steering_angle': deepcopy(self.steering_angle),
                     'camera_angle': deepcopy(self.camera_angle),
                     'movement': deepcopy(self.movement),
                     'pos': deepcopy(self.pos),
                     'camera_offset': deepcopy(self.camera_offset),
                     'collision': deepcopy(self.collision),
                     'screen_pos': deepcopy(self.screen_pos),
                     'angle': deepcopy(self.angle),
                     'rect': deepcopy(self.rect),
                     }

    def return_back(self):
        self.speed = self.prev['speed']
        self.acceleration_offset = self.prev['acceleration_offset']
        self.rot = self.prev['rot']
        self.steering_angle = self.prev['steering_angle']
        self.camera_angle = self.prev['camera_angle']
        self.movement = self.prev['movement']
        self.pos = self.prev['pos']
        self.camera_offset = self.prev['camera_offset']
        self.collision = self.prev['collision']
        self.screen_pos = self.prev['screen_pos']
        self.angle = self.prev['angle']
        self.rect = self.prev['rect']

    # Проверка столкновений
    def check_collision(self):
        self.prev_collision = self.collision
        collide = pygame.sprite.spritecollide(self, self.app.collision_group,
                                              False, pygame.sprite.collide_mask)
        self.collision = len(collide) > 1
        if self.collision:
            ...
            #self.return_back()

    # Обновление спрайта
    def update(self):
        self.remember()
        self.control()
        self.move()
        super().update()
        self.check_collision()
        self.camera.update()

    # Движение игрока
    def move(self):
        self.pos += self.movement
        self.camera_offset += self.movement

    # Поворот игрока на угол в градусах
    def rotate(self, angle):
        self.rot -= math.degrees(angle)
        self.camera_angle += angle
        self.steering_angle -= angle
