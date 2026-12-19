"""Solo opponents. Only fixed simulation ticks are recorded, never wall time."""
import json
from collections import defaultdict
from copy import copy
from pathlib import Path

import pygame as pg

from scripts.game.camera import Camera
from scripts.game.player import Player
from scripts.game.stacked_sprite import StackedSprite
from scripts.settings import CARS_ATTRIBUTES

SAVE = Path('data/local')


class Rival:
    def __init__(self, app):
        # Share the static track and draw group, isolate lap counters and camera.
        self.world = copy(app)
        self.world.camera = Camera()
        self.world.player = self.car = Player(self.world, 'nissan_skyline_r34')
        self.car.pos = app.scene.start[1].copy()
        self.car.finish_line = app.player.finish_line
        self.route = list(app.scene.course.samples())
        self.index = 0
        self.finished = None

    def step(self, app, dt):
        if self.finished is not None:
            return
        self.world.state = 'running'
        car = self.car
        while self.route[self.index % len(self.route)].distance_to(car.pos) < 155:
            self.index += 1
        aim = self.route[self.index % len(self.route)] - car.pos
        forward = pg.Vector2(0, -1).rotate_rad(car.heading)
        error = (forward.angle_to(aim) + 180) % 360 - 180
        speed = car.velocity.length()
        target = 225 if abs(error) > 12 else 315
        car.step(dt, defaultdict(int, {
            pg.K_w: speed < target, pg.K_s: speed > target + 30,
            pg.K_d: error > 2, pg.K_a: error < -2,
        }))
        if self.world.number_of_laps > 1:
            self.finished = app.time
            car.kill()

    def status(self, app):
        if app.state == 'ending':
            return '2 место' if self.finished is not None else '1 место'
        return 'Бот  %.2f с' % self.finished if self.finished is not None else 'Соперник  Skyline'


class Ghost:
    def __init__(self, app, folder=SAVE):
        self.path = folder / 'ring-v1.json'
        self.frames = []
        self.best = []
        self.record = False
        try:
            data = json.loads(self.path.read_text())
            frames = data['frames']
            if data['car'] in CARS_ATTRIBUTES and frames and all(
                    len(f) == 3 and all(isinstance(n, (float, int)) and abs(n) < 1e6 for n in f)
                    for f in frames):
                self.best = frames
        except (OSError, ValueError, KeyError, TypeError):
            return
        if self.best:
            self.car = StackedSprite(app, data['car'], (0, 0))
            self.car.ghost = True
            self.car.pos = app.player.pos.copy()
            self.car.rot = 180

    def step(self, app, dt):
        i = len(self.frames)
        if i < len(self.best):
            x, y, self.car.rot = self.best[i]
            self.car.pos.update(x, y)
        elif self.best:
            self.car.kill()
        p = app.player
        self.frames.append([round(p.pos.x, 2), round(p.pos.y, 2), round(p.rot % 360, 2)])
        if app.number_of_laps > 1 and (not self.best or len(self.frames) < len(self.best)):
            self.path.parent.mkdir(exist_ok=True, parents=True)
            tmp = self.path.with_suffix('.tmp')
            tmp.write_text(json.dumps(dict(car=p.name, frames=self.frames)))
            tmp.replace(self.path)
            self.record = True

    def status(self, app):
        if self.record:
            return 'Новый рекорд!'
        if self.best:
            return 'Тень  %.2f с' % ((len(self.best)-1)/120)
        return 'Запись первого круга'
