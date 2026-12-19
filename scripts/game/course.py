"""Sample a closed Catmull-Rom centreline and build a driveable training course."""
from dataclasses import dataclass
from math import ceil
import pygame as pg
from pygame.math import Vector2 as V

from scripts.settings import TILE_SIZE


@dataclass(frozen=True)
class Course:
    points: tuple
    width: int
    size: int = 4200

    def samples(self):
        points = list(map(V, self.points))
        for i, b in enumerate(points):
            a, c, d = points[i-1], points[(i+1) % len(points)], points[(i+2) % len(points)]
            n = ceil(b.distance_to(c) / 12)
            for j in range(n):
                t = j / n
                yield (2*b + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (3*b-a-3*c+d)*t**3) / 2

    def grid(self):
        origin = V(self.points[0])
        forward = (V(self.points[1]) - self.points[-1]).normalize()
        for row in range(4):
            for side in (-1, 1):
                yield origin - forward * (120 + row * 115) + forward.rotate(90) * side * self.width * .19


TRAINING = Course(((600, 1250), (600, 2600), (600, 3400), (950, 3740),
                   (2160, 3740), (2450, 3490), (2640, 3000), (2980, 2940),
                   (3200, 3530), (3570, 3670), (3840, 3380), (3730, 2670),
                   (3450, 2070), (3860, 1340), (3660, 540), (2830, 440),
                   (2180, 850), (1420, 450), (820, 390), (600, 700)), 320)


PASS = Course(((480, 1150), (480, 1700), (1000, 2170), (480, 2720),
               (480, 3520), (960, 3690), (1390, 3190), (1860, 3680),
               (2650, 3700), (3660, 3700), (3740, 3260), (2380, 3030),
               (2340, 2640), (3540, 2490), (3640, 2110), (2510, 1820),
               (2560, 1450), (3650, 1240), (3660, 530), (2920, 410),
               (2020, 800), (1900, 2090), (1500, 2090), (1390, 600),
               (820, 390), (480, 660)), 174)


def ribbon(surface, line, color, width):
    pg.draw.lines(surface, color, True, line, width)
    for pt in line:
        pg.draw.circle(surface, color, pt, width // 2)


class TrainingScene:
    def __init__(self, app, free, course=TRAINING, technical=False):
        self.free = free
        if not free:
            course = PASS if technical else Course(course.points, 246, course.size)
        self.course = course
        self.width = self.height = ceil(course.size / TILE_SIZE)
        self.attr = {'finish_width': course.width + 32, 'checkpoints': [V(course.points[i]) / TILE_SIZE
                                     for i in range(2, len(course.points), 2)]}
        self.ground = pg.Surface((course.size, course.size))
        self.ground.fill('#668837')
        line = list(course.samples())
        self.rails = pg.Mask(self.ground.get_size())
        self.cones = []
        self.paint(line)
        self.start = list(course.grid())
        app.player.pos = self.start[0].copy()
        app.player.finish_line = V(course.points[0])
        self.draw_grid()
        pg.draw.rect(self.ground, "#668837", self.ground.get_rect(), 2)

    def paint(self, line):
        ground, width = self.ground, self.course.width
        ribbon(ground, line, '#b89d65', width + 128)
        if not self.free:
            ribbon(ground, line, '#353444', width + 68)
            ribbon(ground, line, '#aeb8bf', width + 58)
            ribbon(ground, line, '#b89d65', width + 32)
            self.rails = pg.mask.from_threshold(ground, pg.Color('#aeb8bf'), (1, 1, 1, 255))
        ribbon(ground, line, '#fff0d3', width + 12)
        ribbon(ground, line, '#505461', width)
        if self.free:
            # Aprons connect the circular skidpad, braking lane and slalom.
            pg.draw.rect(ground, '#505461', (710, 1390, 2370, 930), border_radius=100)
            pg.draw.circle(ground, '#505461', (1730, 1920), 720)
            pg.draw.rect(ground, '#505461', (2540, 1150, 590, 1630), border_radius=140)
            pg.draw.rect(ground, '#b89d65', (880, 2700, 1310, 550), border_radius=100)
        self.asphalt = pg.mask.from_threshold(ground, pg.Color('#505461'), (1, 1, 1, 255))
        self.dirt = pg.mask.from_threshold(ground, pg.Color('#b89d65'), (1, 1, 1, 255))
        for i in range(0, len(line)-4, 9):
            pg.draw.lines(ground, '#c6c6bd', False, line[i:i+5], 5)
        if self.free:
            for r in (230, 470, 660):
                pg.draw.circle(ground, '#efbc4c', (1730, 1920), r, 7)
            for i in range(7):
                pos = (2780 + 100 * (i % 2), 1330 + i * 205)
                self.cones.append(pos)
                for radius, color in [(20, '#303341'), (16, '#ff7628'), (10, 'white'), (6, '#ff7628')]:
                    pg.draw.circle(ground, color, pos, radius)
            for y in range(3050, 3360, 45):
                pg.draw.rect(ground, '#facc58', (465, y, 270, 10))
        pg.draw.rect(ground, '#e8d8a4', ground.get_rect(), 26)
        for y in range(0, self.course.size, 80):
            for x in (0, self.course.size - 26):
                pg.draw.rect(ground, '#b74739', (x, y, 26, 40))

    def draw_grid(self):
        x, y = self.course.points[0]
        half = self.course.width // 32
        for i in range(-half, half):
            for j in range(2):
                pg.draw.rect(self.ground, ('white', '#181826')[(i+j)%2],
                             (x + i*16, y + j*16, 16, 16))
        for pt in self.start:
            pg.draw.lines(self.ground, 'white', False,
                          [pt+(-35, 18), pt+(-35, -45), pt+(35, -45), pt+(35, 18)], 4)

    def surface(self, pos):
        p = round(pos[0]), round(pos[1])
        if self.asphalt.get_at(p):
            return 'asphalt'
        return 'dirt' if self.dirt.get_at(p) else 'grass'

    def barriers(self, walls, pad):
        walls.draw(self.rails, pad)
        n = self.course.size
        for rect in [(0, 0, n, 26), (0, n-26, n, 26), (0, 0, 26, n), (n-26, 0, 26, n)]:
            x, y, w, h = rect
            walls.draw(pg.Mask((w, h), fill=True), pad + (x, y))
        cone = pg.Mask((33, 33))
        for x in range(33):
            for y in range(33):
                if (x-16)**2 + (y-16)**2 <= 256:
                    cone.set_at((x, y))
        for pos in self.cones:
            walls.draw(cone, pad + pos - (16, 16))
