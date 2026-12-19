"""Inverse sample the road plane, then project stacked sprites from their feet."""
import math
from scripts.preferences import settings

import numpy as np
from scripts import video
import pygame

from scripts.settings import TILE_SIZE, WINDOW_SIZE, CARS_ATTRIBUTES
from scripts.game.decor import decorate
from scripts.game.paint import finish
from scripts.game.accelerator import road


class Projection:
    PRESETS = (0, 35, 70, 100)

    def __init__(self, value=70, width=600):
        self.width = width
        self.set(value)

    def set(self, value):
        value = max(0, min(100, value))
        if getattr(self, 'value', None) == value:
            return
        self.value = value
        fraction = self.value / 100
        self.pitch = 1 - .24 * fraction
        self.k = .79 * fraction / 265
        self.origin = pygame.Vector2(self.width/2, 265)
        # Invert y = pitch*d / (1 - pitch*k*d), once per adjustment.
        rows = np.arange(386, dtype=np.float32)[:, None] - self.origin.y
        inv = 1 / (1 + self.k * rows)
        self.x = (np.arange(self.width, dtype=np.float32) - self.origin.x) * inv
        self.y = rows * inv / self.pitch

    def project(self, delta):
        depth = delta.y * self.pitch
        scale = 1 / (1 - depth * self.k)
        return self.origin + (delta.x * scale, depth * scale), scale

    def sample(self, texture, camera, target, texel=1):
        c, s = math.cos(camera.angle), math.sin(camera.angle)
        c, s = c/texel, s/texel
        cx, cy = camera.offset.x/texel, camera.offset.y/texel
        if (road and texture.dtype == np.uint32 and texture.flags.c_contiguous
                and target.get_size() == (self.width,360) and target.get_pitch() == self.width*4
                and target.get_bytesize() == 4):
            road(texture.ctypes.data, texture.shape[1], texture.shape[0], target._pixels_address,
                 c, s, cx, cy, self.k, self.pitch, self.width)
            return
        x = (self.x * c + self.y * s + cx).astype(np.int32)
        y = (self.y * c - self.x * s + cy).astype(np.int32)
        h, w = texture.shape
        np.clip(x, 0, w - 1, out=x)
        np.clip(y, 0, h - 1, out=y)
        pixels = pygame.surfarray.pixels2d(target)
        plane = texture[y, x]
        pixels.T[:] = plane[:360]
        # Include the unseen road under the lower edge so rail tops fade out last.
        rows, cols = np.nonzero(plane == 0xaeb8bf)
        if rows.size:
            rise = np.maximum(2, (12 * (1 + self.k * (rows-265))).astype(int))
            top = rows-rise
            stripe = ((x[rows,cols]//60 + y[rows,cols]//60) % 2).astype(bool)
            for level in range(1, int(rise.max())+1):
                dest = rows-level
                keep = (dest >= 0) & (dest < 360) & (rise >= level)
                pixels[cols[keep],dest[keep]] = 0x343448 if level<4 else 0x73788a
            keep = (top>=0) & (top<360)
            pixels[cols[keep],top[keep]] = np.where(stripe[keep],0xe4523c,0xffefcf)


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

    def nearby(self, app):
        if not hasattr(app.scene, 'course'):
            yield from app.main_group
            return
        if not hasattr(self, 'cells'):
            self.cells = {}
            for obj in app.main_group:
                if obj.name not in CARS_ATTRIBUTES:
                    key = int(obj.pos.x//512), int(obj.pos.y//512)
                    self.cells.setdefault(key, []).append(obj)
        yield app.player
        if app.opponent and app.opponent.car and app.opponent.car.alive():
            yield app.opponent.car
        yield from app.players.values()
        p = self.projection
        # Transform the four frustum corners once, not every tree on the mountain.
        extent = 1/(1-265*p.k)
        half = p.width/2
        corners = [app.camera.offset + pygame.Vector2(x,y).rotate_rad(-app.camera.angle)
                   for x,y in ((-half,200),(half,200),(-half*extent,-265*extent/p.pitch),
                               (half*extent,-265*extent/p.pitch))]
        xs,ys = zip(*corners)
        for x in range(int((min(xs)-240)//512),int((max(xs)+240)//512)+1):
            for y in range(int((min(ys)-240)//512),int((max(ys)+240)//512)+1):
                yield from self.cells.get((x,y),())

    def visible(self, app):
        camera = app.camera
        p = self.projection
        extent = 1/(1-265*p.k)
        for obj in self.nearby(app):
            if obj.name.isdigit():
                continue
            delta = (obj.pos - camera.offset).rotate_rad(camera.angle)
            if not settings["detail"] and delta.y < -800 and obj.name not in CARS_ATTRIBUTES:
                continue
            if abs(delta.x)>p.width/2*extent+220 or delta.y < -2000 or delta.y > 340:
                continue
            point, scale = p.project(delta)
            r = obj.radius * scale
            if point.x < -r or point.x > p.width + r or point.y < -r or point.y > 360 + r:
                continue
            tree = obj.name not in CARS_ATTRIBUTES
            if tree:
                # Reject surfaces above/below the frustum before rotating layers.
                half = (obj.cache[obj.name]['footprint'].get_width()*.75 + abs(obj.y_offset.y))*scale
                if abs(point.y + obj.y_offset.y*scale - 180) > 180+half:
                    continue
            obj.screen_pos = point
            obj.get_angle()
            image = obj.rotated_sprites[obj.angle]
            if obj is app.player:
                image = finish(image,obj.name)
            height = scale if tree else scale * p.pitch
            zoom = obj.attrs['scale'] if tree else 1
            if scale != 1 or height != 1 or zoom != 1:
                image = pygame.transform.scale_by(image, (scale*zoom, height*zoom))
            rect = image.get_rect(center=point + obj.y_offset * height)
            if getattr(obj, 'ghost', False):
                tint = pygame.Surface(image.get_size(), pygame.SRCALPHA)
                tint.blit(image,(0,0))
                tint.fill((0,100,150,0),special_flags=pygame.BLEND_RGBA_ADD)
                tint.set_alpha(136)
                image = tint
            yield delta.y, image, rect, tree, getattr(obj, "ghost", False)

    def draw(self, app):
        width = video.world_width()
        if self.projection.width != width:
            self.projection = Projection(self.projection.value,width)
            self.target = pygame.Surface((width,360))
        if self.texture is None:
            ground = getattr(app.scene, 'ground', None) or forest_ground(app)
            # Keep decoration out of the rail material used by the projection.
            if not hasattr(app.scene,"texel"):
                decorate(app, ground)
            if hasattr(app.scene, 'rails'):
                app.scene.rails.to_surface(ground,setcolor='#aeb8bf',unsetcolor=None)
            self.texture = pygame.surfarray.pixels2d(ground).T
        self.projection.sample(self.texture, app.camera, self.target, getattr(app.scene,"texel",1))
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
        if video.viewport.size == video.SIZE and width == 600:
            pygame.transform.scale(self.target,video.SIZE,app.screen)
            app.labels.draw()
            app.minimap.draw()
            video.present()
            return
        # Keep the HUD at the same aspect ratio on every monitor.
        app.screen.fill((1,2,3))
        app.screen.set_colorkey((1,2,3))
        app.labels.draw()
        app.minimap.draw()
        video.present(self.target)
        app.screen.set_colorkey(None)
