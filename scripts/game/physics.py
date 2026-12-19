"""World-space contacts. All distances are map pixels, all times seconds."""
import math
from functools import lru_cache

import pygame
from pygame.math import Vector2 as Vec

from scripts.settings import TILE_SIZE


@lru_cache(maxsize=720)
def body(surface, degrees):
    return pygame.mask.from_surface(pygame.transform.rotate(surface, degrees))


class Track:
    def __init__(self, app):
        self.app = app
        self.pad = Vec(TILE_SIZE, TILE_SIZE)
        size = ((app.scene.width + 2) * TILE_SIZE, (app.scene.height + 2) * TILE_SIZE)
        self.walls = pygame.Mask(size)
        if hasattr(app.scene, 'barriers'):
            app.scene.barriers(self.walls, self.pad)
        for obj in app.collision_group:
            if obj is app.player:
                continue
            mask = self.shape(obj)
            self.walls.draw(mask, self.offset(obj.pos + self.pad, mask))

    @staticmethod
    def shape(obj):
        return body(obj.cache[obj.name]['footprint'], round(obj.rot) % 360)

    @staticmethod
    def offset(pos, mask):
        w, h = mask.get_size()
        return round(pos.x - w / 2), round(pos.y - h / 2)

    def contact(self, pos, mask):
        x, y = self.offset(pos + self.pad, mask)
        if self.walls.overlap(mask, (x, y)):
            return self.walls, x, y
        for other in self.app.players.values():
            if other.pos.distance_squared_to(pos) < 120 ** 2:
                target = self.shape(other)
                ox, oy = self.offset(other.pos + self.pad, target)
                if target.overlap(mask, (x - ox, y - oy)):
                    return target, x - ox, y - oy
        return None

    def can_turn(self, car):
        mask = self.shape(car)
        hit = self.contact(car.pos, mask)
        if not hit:
            return True
        target, x, y = hit
        area = target.overlap_area
        n = Vec(area(mask,(x-3,y))-area(mask,(x+3,y)),
                area(mask,(x,y-3))-area(mask,(x,y+3)))
        if n:
            n.normalize_ip()
            for step in (1, 2):
                new = car.pos + n*step
                if not self.contact(new, mask):
                    car.pos = new
                    return True
        return False

    def move(self, car, dt):
        mask = self.shape(car)
        # Sample at most two pixels apart, including at maximum speed.
        distance = car.velocity.length() * dt
        steps = max(1, math.ceil(distance / 2))
        for _ in range(steps):
            delta = car.velocity * (dt / steps)
            candidate = car.pos + delta
            hit = self.contact(candidate, mask)
            if not hit:
                car.pos = candidate
                continue
            target, x, y = hit
            area = target.overlap_area
            normal = Vec(area(mask, (x - 2, y)) - area(mask, (x + 2, y)),
                         area(mask, (x, y - 2)) - area(mask, (x, y + 2)))
            if not normal:
                car.velocity *= 0
                break
            normal.normalize_ip()
            # Leave clearance for steering on the next step, including glancing hits.
            for separation in (2.5, 1.0):
                safe = car.pos + normal * separation
                if not self.contact(safe, mask):
                    car.pos = safe
                    break
            impact = car.velocity.dot(normal)
            if impact < -80:
                self.app.effects.impact(car.pos-normal*20, normal, self.app.time)
            if impact < 0:
                restitution = car.motion.profile.bounce * min(1, -impact / 160)
                car.velocity -= (1 + restitution) * impact * normal
                alignment = abs(normal.dot(Vec(0, -1).rotate_rad(car.heading)))
                if alignment > .9 and car.velocity.length() < 15:
                    car.velocity.update(0, 0)
                    break
                # Scrubbing a rail must cost more than taking the corner cleanly.
                speed = car.velocity.length()
                car.velocity *= 1 - min(.52, abs(impact)/850 + .17*min(1, speed/300))
            slide = delta - normal * delta.dot(normal)
            if not self.contact(car.pos + slide, mask):
                car.pos += slide
            else:
                car.velocity -= normal * car.velocity.dot(normal)
                break
