"""Short lived, distance-projected effects in world space."""
from collections import deque
import random
import pygame as pg


class Effects:
    def __init__(self):
        self.marks = deque(maxlen=240)
        self.puffs = deque(maxlen=45)
        self.last = None
        self.rng = random.Random(86)

    def update(self, car, now):
        dirt = car.motion.surface != 'asphalt'
        if car.velocity.length() < 65 or (not dirt and abs(car.motion.slip_angle) < 14):
            self.last = None
            return
        axle = car.pos + pg.Vector2(0, 21).rotate_rad(car.heading)
        if self.last and self.last[0].distance_to(axle) < 7:
            return
        side = pg.Vector2(11, 0).rotate_rad(car.heading)
        if self.last and self.last[0].distance_to(axle) < 30:
            for sign in (-1, 1):
                self.marks.append((self.last[0]+self.last[1]*sign, axle+side*sign))
        self.last = axle, side
        self.puffs.append((axle + side * self.rng.choice((-1, 1)), now, '#ceb080' if dirt else '#d3d9db'))

    def draw(self, app, renderer):
        def project(p):
            rel = (p-app.camera.offset).rotate_rad(app.camera.angle)
            if rel.y < 140:
                return renderer.projection.project(rel)[0]
        for a,b in self.marks:
            x,y = project(a),project(b)
            if x is not None and y is not None:
                pg.draw.line(renderer.target, '#36383f', x,y,3)
        for pos, birth, color in self.puffs:
            age = app.time-birth
            if 0 <= age < .5:
                p = project(pos)
                if p is not None:
                    r = int(3+age*18)
                    puff = pg.Surface((2*r,2*r),pg.SRCALPHA)
                    pg.draw.circle(puff, pg.Color(color)[:3]+(int(95*(1-age*2)),),(r,r),r)
                    renderer.target.blit(puff,p-(r,r+age*32))
