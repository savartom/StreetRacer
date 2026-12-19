import math

import pygame
from pygame.math import Vector2 as Vec

from scripts.game.stacked_sprite import StackedSprite
from scripts.settings import CARS_ATTRIBUTES, TILE_SIZE

# Convert legacy tuning (pixels per frame at 170 Hz) once into world units.
SPEED_UNIT = 170


class Player(StackedSprite):
    def __init__(self, app, name):
        super().__init__(app, name, (0, 0))
        app.camera.set_target(self)
        self.spec = CARS_ATTRIBUTES[name]
        self.velocity = Vec()
        self.camera_angle = self.heading = math.pi
        self.rot = 180
        self.acceleration_offset = 0
        self.next_gate = 0

    @property
    def camera_offset(self):
        return self.pos

    def step(self, dt, keys):
        active = self.app.state == 'running'
        throttle = int(keys[pygame.K_w] or keys[pygame.K_UP]) if active else 0
        reverse = int(keys[pygame.K_s] or keys[pygame.K_DOWN]) if active else 0
        steering = (int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) -
                    int(keys[pygame.K_a] or keys[pygame.K_LEFT])) if active else 0
        handbrake = active and keys[pygame.K_SPACE]
        spec = self.spec
        track = self.app.track
        forward = Vec(0, -1).rotate_rad(self.heading)
        speed = self.velocity.dot(forward)
        turn = steering * min(1, max(-1, speed / 100))
        yaw = spec['step_rotation_angle'] * 1000 * turn * (1.32 if handbrake else 1)
        heading = self.heading + yaw * dt
        self.rot = -math.degrees(heading)
        if yaw and track.contact(self.pos, track.shape(self)):
            self.rot = -math.degrees(self.heading)
        else:
            self.heading = heading
        forward = Vec(0, -1).rotate_rad(self.heading)
        speed = self.velocity.dot(forward)
        lateral = self.velocity - forward * speed
        speed += (throttle * spec['gas'] - reverse * spec['brake']) * 1000 * SPEED_UNIT * dt
        drag = spec['slowdown'] * 1000 * SPEED_UNIT * dt * (5 if handbrake else 1)
        speed = math.copysign(max(0, abs(speed) - drag), speed)
        speed = max(-spec['reverse_speed'] * SPEED_UNIT, min(spec['max_speed'] * SPEED_UNIT, speed))
        self.velocity = forward * speed + lateral * math.exp(-(3 if handbrake else 16) * dt)
        old = self.pos.copy()
        track.move(self, dt)
        if not self.app.free:
            self.check_lap(old)
        self.app.speed = round(self.velocity.length() * 20 / SPEED_UNIT)
        self.acceleration_offset = 15 * self.velocity.dot(forward) / SPEED_UNIT
        error = math.remainder(-self.heading - self.camera_angle, math.tau)
        self.camera_angle += error * (1 - math.exp(-7 * dt))

    def check_lap(self, old):
        gates = self.app.scene.attr['checkpoints']
        if self.next_gate:
            target = Vec(gates[self.next_gate - 1]) * TILE_SIZE
            if self.pos.distance_to(target) < TILE_SIZE * 0.8:
                self.next_gate = (self.next_gate + 1) % (len(gates) + 1)
        elif old.y < self.finish_line.y <= self.pos.y and abs(self.pos.x - self.finish_line.x) < self.app.scene.attr.get("finish_width", TILE_SIZE) / 2:
            self.app.number_of_laps += 1
            self.next_gate = 1
