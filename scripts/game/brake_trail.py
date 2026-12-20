"""Short exposure of visible brake lenses, anchored in world coordinates."""
from collections import deque
from functools import lru_cache

import numpy as np
import pygame as pg


@lru_cache(20)
def lenses(normal, lit):
    # Measure once from the straight rear view. Rotating a low-resolution
    # sprite can temporarily drop an entire lens at shallow angles.
    off, on = normal[0], lit[0]
    x,y = np.nonzero(pg.surfarray.array2d(off) != pg.surfarray.array2d(on))
    if not len(x):
        return ()
    # Separate the two clusters along the rotated axle.
    side = x
    pivot = (side.min()+side.max())*.5
    if side.max()-side.min()<9:
        return ()
    return tuple(pg.Vector2(x[m].mean()+.5,y[m].mean()+.5)-pg.Vector2(on.get_size())/2
                 for m in (side<pivot,side>=pivot))


class BrakeTrail:
    lifetime = .135

    def __init__(self):
        self.samples = deque(maxlen=24)
        self.active = False
        self.layer = pg.Surface((192,192),pg.SRCALPHA)

    def draw(self, app, projection, target, car):
        now = app.time
        history = self.samples
        if history and (now<history[-1][0] or now-history[-1][0]>.2):
            history.clear()
        while history and now-history[0][0]>self.lifetime:
            history.popleft()
        car.get_angle()
        if getattr(car,'braking',False):
            model = car.cache[car.name]
            offsets = lenses(model['rotated_sprites'],model['braking']) if min(car.angle,360-car.angle)<78 else ()
            if offsets and (not history or now>history[-1][0]):
                points = tuple(car.pos+(p+car.y_offset).rotate(-car.rot) for p in offsets)
                history.append((now,points,self.active))
            self.active = bool(offsets)
        else:
            self.active = False
        if len(history)<2:
            return
        center = projection.origin
        scale = 1.
        if getattr(car,'ghost',False):
            delta = (car.pos-app.camera.offset).rotate_rad(app.camera.angle)
            if delta.y>180:
                return
            center,scale = projection.project(delta)
        origin = center-pg.Vector2(96,96)
        self.layer.fill((0,0,0,0))
        previous = None
        for stamp,points,connected in history:
            pair = []
            for point in points:
                delta = (point-app.camera.offset).rotate_rad(app.camera.angle)
                if delta.y>180:
                    break
                pair.append(projection.project(delta)[0]-origin)
            if len(pair)!=2:
                previous = None
                continue
            if previous and connected:
                fade = 1-(now-stamp)/self.lifetime
                for a,b in zip(previous,pair):
                    if .01 < a.distance_squared_to(b) < 2500:
                        pg.draw.line(self.layer,(255,18,24,int(96*fade)),a,b,max(2,round(6*scale)))
                        pg.draw.line(self.layer,(255,48,38,int(225*fade)),a,b,2)
            previous = pair
        if getattr(car,'ghost',False):
            self.layer.set_alpha(160)
        target.blit(self.layer,origin)
