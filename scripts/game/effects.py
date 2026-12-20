"""Short lived, distance-projected effects in world space."""
from collections import deque
import random
from math import sin
import pygame as pg


class Effects:
    def __init__(self):
        self.marks = deque(maxlen=240)
        self.puffs = deque(maxlen=45)
        self.sparks = deque(maxlen=50)
        self.hits = 0
        self.last_hit = -1
        self.last = None
        self.rng = random.Random(86)
        rng = self.rng
        self.flakes = [(rng.random()*600, rng.random()*360, rng.uniform(23,94),
                        rng.uniform(-12,23), rng.uniform(0,6.28)) for _ in range(94)]

        drops = random.Random(406)
        self.rain = [(drops.random()*600,drops.random()*360,drops.uniform(16,100),
                      drops.uniform(-35,58),drops.uniform(0,6.28)) for _ in range(214)]

    def impact(self, point, normal, now):
        from scripts.game.sound import cue
        if now-self.last_hit > .25:
            self.hits += 1
            cue('hit',.64)
        self.last_hit = now
        for i in range(10):
            direction = normal.rotate(self.rng.uniform(-85,85))
            self.sparks.append((point, direction * self.rng.uniform(40,250), now))

    def update(self, car, now):
        dirt = car.motion.surface != 'asphalt'
        wet = car.app.weather & 2
        if car.velocity.length() < 65 or (not wet and not dirt and abs(car.motion.slip_angle) < 14):
            self.last = None
            return
        axle = car.pos + pg.Vector2(0, 21).rotate_rad(car.heading)
        if self.last and self.last[0].distance_to(axle) < 7:
            return
        side = pg.Vector2(11, 0).rotate_rad(car.heading)
        if not wet and self.last and self.last[0].distance_to(axle) < 30:
            for sign in (-1, 1):
                self.marks.append((self.last[0]+self.last[1]*sign, axle+side*sign))
        self.last = axle, side
        self.puffs.append((axle + side * self.rng.choice((-1, 1)), now, '#adcada' if wet else '#ceb080' if dirt else '#d3d9db'))

    def draw(self, app, renderer):
        def project(p):
            rel = (p-app.camera.offset).rotate_rad(app.camera.angle)
            if rel.y < 140:
                return renderer.projection.project(rel)[0]
        if not app.weather & 2 and app.map_name.startswith('winter'):
            t = (app.countdown if app.state != "beginning" else 0) + app.time
            for x,y,speed,drift,phase in self.flakes:
                size = 1+int(speed>50)+int(speed>83)
                dx = drift*t + 13*sin(.84*t+phase)
                renderer.target.fill('#f6fcff' if size>1 else '#cfdfed',
                                     ((x*renderer.projection.width/600+dx)%renderer.projection.width,(y+t*speed)%360,size,size))
        elif not app.weather & 2 and not app.free and app.map_name != 'city':
            # Small leaves move across the verge, anchored in track coordinates.
            for i in range(28):
                t = app.time + i*11
                world = pg.Vector2((i*97+t*9-app.camera.offset.x)%720-360,
                                   (i*163+t*4-app.camera.offset.y)%720-360)
                pos = project(app.camera.offset+world)
                if pos is not None:
                    pos.y -= 90 - (t*23)%90
                    colors = ('#ffe3d9','#ffb9cf','#fa97bb') if app.map_name.startswith('iroha') else ('#f39c38','#db6b30','#d4ce59')
                    color = colors[i%3]
                    renderer.target.fill(color,(pos.x,pos.y,2+int(t*4)%3,2))
        for point, velocity, birth in self.sparks:
            age = app.time-birth
            if 0 <= age < .32:
                start = project(point+velocity*age)
                end = project(point+velocity*(age+.037))
                if start is not None and end is not None:
                    pg.draw.line(renderer.target, '#ffefac' if age < .13 else '#ff922e', start, end, 2)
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
