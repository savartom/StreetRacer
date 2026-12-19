"""Inverse sample the road plane, then project stacked sprites from their feet."""
import math

import numpy as np
import pygame

from scripts.settings import TILE_SIZE, WINDOW_SIZE


class Projection:
    PRESETS = (0, 35, 70, 100)

    def __init__(self, value=70):
        self.set(value)

    def set(self, value):
        value = max(0, min(100, value))
        if getattr(self, 'value', None) == value:
            return
        self.value = value
        fraction = self.value / 100
        self.pitch = 1 - .24 * fraction
        self.k = .79 * fraction / 265
        self.origin = pygame.Vector2(300, 265)
        # Invert y = pitch*d / (1 - pitch*k*d), once per adjustment.
        rows = np.arange(360, dtype=np.float32)[:, None] - self.origin.y
        inv = 1 / (1 + self.k * rows)
        self.x = (np.arange(600, dtype=np.float32) - self.origin.x) * inv
        self.y = rows * inv / self.pitch

    def project(self, delta):
        depth = delta.y * self.pitch
        scale = 1 / (1 - depth * self.k)
        return self.origin + (delta.x * scale, depth * scale), scale

    def sample(self, texture, camera, target):
        c, s = math.cos(camera.angle), math.sin(camera.angle)
        x = (self.x * c + self.y * s + camera.offset.x).astype(np.int32)
        y = (self.y * c - self.x * s + camera.offset.y).astype(np.int32)
        h, w = texture.shape
        np.clip(x, 0, w - 1, out=x)
        np.clip(y, 0, h - 1, out=y)
        pixels = pygame.surfarray.pixels2d(target)
        plane = texture[y, x]
        pixels.T[:] = plane
        # The rail material marks the wall footprint in both track formats.
        rows, cols = np.nonzero(plane == 0xaeb8bf)
        if rows.size:
            rise = np.maximum(2, (13 * (1 + self.k * (rows-265))).astype(int))
            for level in range(1, int(rise.max()) + 1):
                keep = (rows >= level) & (rise >= level)
                pixels[cols[keep], rows[keep]-level] = 0x554331
            pixels[cols, np.maximum(0, rows-rise)] = 0xe7bd74


def forest_ground(app):
    ground = pygame.Surface((app.scene.width * TILE_SIZE, app.scene.height * TILE_SIZE))
    ground.fill(app.background)
    for tile in app.tile_group:
        image = tile.rotated_sprites[0]
        ground.blit(image, image.get_rect(center=tile.pos))
    for obj in app.main_group:
        if obj.name.isdigit():
            base = obj.cache[obj.name]['footprint']
            mask = pygame.mask.from_surface(base)
            mask.to_surface(ground, setcolor='#aeb8bf', unsetcolor=None,
                            dest=base.get_rect(center=obj.pos).topleft)
    return ground


class Renderer:
    def __init__(self):
        self.target = pygame.Surface(WINDOW_SIZE)
        self.projection = Projection()
        self.texture = None

    def visible(self, app):
        camera = app.camera
        p = self.projection
        for obj in app.main_group:
            if obj.name.isdigit():
                continue
            delta = (obj.pos - camera.offset).rotate_rad(camera.angle)
            if delta.y > 340:
                continue
            point, scale = p.project(delta)
            r = obj.radius * scale
            if point.x < -r or point.x > 600 + r or point.y < -r or point.y > 360 + r:
                continue
            obj.screen_pos = point
            obj.get_angle()
            image = obj.rotated_sprites[obj.angle]
            tree = obj.name in ('oak', 'birch')
            height = scale if tree else scale * p.pitch
            if scale != 1 or height != 1:
                image = pygame.transform.scale_by(image, (scale, height))
            rect = image.get_rect(center=point + obj.y_offset * height)
            if getattr(obj, 'ghost', False):
                image = pygame.mask.from_surface(image).to_surface(setcolor='#66eaff', unsetcolor=None)
                image.set_alpha(108)
            yield delta.y, image, rect, tree, getattr(obj, "ghost", False)

    def draw(self, app):
        if self.texture is None:
            ground = getattr(app.scene, 'ground', None) or forest_ground(app)
            self.texture = pygame.surfarray.pixels2d(ground).T
        self.projection.sample(self.texture, app.camera, self.target)
        app.effects.draw(app, self)
        car = self.projection.origin
        for _, image, rect, tree, ghost in sorted(self.visible(app), key=lambda item: item[0]):
            if tree and rect.colliderect(pygame.Rect(car.x - 42, car.y - 48, 84, 96)):
                image = image.copy()
                image.set_alpha(75)
            if not tree and not ghost:
                shadow = pygame.mask.from_surface(image).to_surface(setcolor='#171926', unsetcolor=None)
                shadow.set_alpha(90)
                self.target.blit(shadow, rect.move(4, 6))
            self.target.blit(image, rect)
        pygame.transform.scale(self.target, app.screen.get_size(), app.screen)
        app.labels.draw()
        app.minimap.draw()
        pygame.display.flip()
