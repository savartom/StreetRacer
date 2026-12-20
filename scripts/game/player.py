from scripts.game.course import SPRINTS
import math
from scripts.preferences import settings

import pygame
from pygame.math import Vector2 as Vec

from scripts.game.stacked_sprite import StackedSprite
from scripts.settings import CARS_ATTRIBUTES, TILE_SIZE

from scripts.game.dynamics import Dynamics, SPEED_UNIT


class Player(StackedSprite):
    def __init__(self, app, name):
        super().__init__(app, name, (0, 0))
        app.camera.set_target(self)
        self.motion = Dynamics(name)
        self.spec = CARS_ATTRIBUTES[name]
        self.velocity = Vec()
        self.camera_angle = self.heading = math.pi
        self.rot = 180
        self.acceleration_offset = 0
        self.next_gate = 1 if app.map_name in SPRINTS else 0

    @property
    def camera_offset(self):
        return self.pos

    def step(self, dt, keys):
        if self.app.state == 'ending':
            # Brake on the existing heading without feeding steering or throttle back in.
            self.motion.yaw = self.motion.slide = 0
            self.velocity *= math.exp(-10*dt)
            if self.velocity.length() < 5:
                self.velocity.update(0,0)
            self.app.track.move(self,dt)
            self.app.speed = round(self.velocity.length() * 3.6 / 16)
            return
        active = self.app.state == 'running'
        throttle = int(keys[pygame.K_w] or keys[pygame.K_UP]) if active else 0
        self.throttle = throttle
        reverse = int(keys[pygame.K_s] or keys[pygame.K_DOWN]) if active else 0
        steering = (int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) -
                    int(keys[pygame.K_a] or keys[pygame.K_LEFT])) if active else 0
        handbrake = active and keys[settings['brake']]
        forward = Vec(0,-1).rotate_rad(self.heading)
        self.braking = bool(handbrake or (throttle-reverse)*self.velocity.dot(forward)<-1)
        track = self.app.track
        if hasattr(self.app.scene, 'surface'):
            self.motion.surface = self.app.scene.surface(self.pos)
        self.motion.integrate(self, dt, throttle - reverse, steering, handbrake)
        forward = Vec(0, -1).rotate_rad(self.heading)
        old = self.pos.copy()
        track.move(self, dt)
        if not self.app.free:
            self.check_lap(old)
        self.app.speed = round(self.velocity.length() * 3.6 / 16)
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
            self.app.number_of_laps += 2 if self.app.map_name in SPRINTS else 1
            self.next_gate = 1
