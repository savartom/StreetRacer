"""Sample an open or closed Catmull-Rom centreline and build a driveable training course."""
from dataclasses import dataclass
from math import ceil
import pygame as pg
from pygame.math import Vector2 as V

from scripts.settings import TILE_SIZE
from scripts.game.mountains import KNOTS, IROHA


@dataclass(frozen=True)
class Course:
    points: tuple
    width: int
    size: int = 4200
    sprint: bool = False
    span: int = 0

    @property
    def dimensions(self):
        return self.span or self.size, self.size

    def map_offset(self, side):
        return V((self.size-self.dimensions[0])*side/(2*self.size),0)

    def samples(self):
        points = list(map(V, self.points))
        for i, b in enumerate(points):
            if self.sprint:
                if i == len(points)-1:
                    yield b
                    break
                a,c,d = points[max(i-1,0)],points[i+1],points[min(i+2,len(points)-1)]
            else:
                a, c, d = points[i-1], points[(i+1) % len(points)], points[(i+2) % len(points)]
            n = ceil(b.distance_to(c) / 12)
            for j in range(n):
                t = j / n
                yield (2*b + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (3*b-a-3*c+d)*t**3) / 2

    def grid(self):
        origin = V(self.points[int(self.sprint)])
        forward = V(0,1)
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


# North ridge, lower switchbacks, saddle and the eastern ravine.
RIDGE = ((5,3),(5,11),(5,16),(8,20),(9,24),(5,30),(5,34),
(8,36),(14,32),(18,31),(20,33),(19,36),(11,40),(7,44),(4,50),(5,56),(10,60),
(16,60),(20,57),(21,54),(19,52),(13,54),(10,52),(12,48),(19,44),(25,43),
(29,46),(27,52),(27,58),(31,62),(38,61),(41,57),(40,53),(36,52),(33,49),
(34,43),(30,38),(27,30),(23,25),(18,24),(14,26),(12,24),(14,21),
(22,18),(22,15),(19,14),(12,16),(10,14),(12,11),(19,9),(24,5),(30,4),
(34,7),(33,11),(28,15),(28,21),(32,26),(35,34),(40,37),(44,35),(43,31),
(38,28),(36,23),(38,19),(43,17),(46,13),(43,11),(39,12),(39,9),
(46,5),(54,4),(60,8),(62,14),(59,19),(53,20),(47,24),(43,23),(42,25),
(47,28),(53,25),(58,25),(61,28),(60,32),(56,35),(51,33),(49,36),
(52,40),(59,40),(62,44),(60,48),(55,50),(48,44),(43,42),(40,44),(41,47),
(46,49),(49,55),(47,60),(51,63),(57,61),(60,56),(62,54),(64,56),(64,60),(64,64))
WINTER = Course(tuple((x*100,y*100) for x,y in RIDGE), 174, 6800, True)
CITY = Course(((500,1150),(500,2600),(500,4110),(820,4640),(1750,4750),
               (3900,4750),(4580,4440),(4690,3570),(4350,2750),(4690,1650),
               (4650,850),(4120,440),(2650,430),(1280,430),(680,530),(500,780)),260,5200)
MOUNTAINS = ('haruna','iroha')
REVERSE = {name:name+'_up' for name in ('winter',*MOUNTAINS)}
DESCENTS = (*MOUNTAINS,*(REVERSE[key] for key in MOUNTAINS))
SPRINTS = ('winter', REVERSE['winter'], *DESCENTS)
ROUTES = {'iroha': Course(tuple((x*180,y*180) for x,y in IROHA),174,66600,True,5760),
          'haruna': Course(tuple((x*208,y*208) for x,y in KNOTS),174,83200,True,5824),
          'pass': PASS, 'winter': WINTER, 'city': CITY, 'playground': TRAINING,
          'circuit': Course(TRAINING.points,246)}

# Reverse stationing and rotate the world so the starting grid and
# finish crossing still face positive Y. Original replay coordinates stay valid.
for base, reverse in REVERSE.items():
    source = ROUTES[base]
    w,h = source.dimensions
    ROUTES[reverse] = Course(tuple((w-x,h-y) for x,y in reversed(source.points)),
                             source.width,h,True,source.span)


def ribbon(surface, line, color, width, closed):
    pg.draw.lines(surface, color, closed, line, width)
    for pt in line:
        pg.draw.circle(surface, color, pt, width // 2)


class TrainingScene:
    def __init__(self, app, free):
        self.free = free
        course = ROUTES[app.map_name]
        self.map_name = app.map_name
        self.course = course
        # Release cyclic references from a previous large race before allocating.
        import gc
        gc.collect()
        self.width, self.height = (ceil(axis/TILE_SIZE) for axis in course.dimensions)
        self.attr = {'finish_width': course.width + 32, 'checkpoints': [V(course.points[i]) / TILE_SIZE
                                     for i in range(2, len(course.points), 2)]}
        if course.sprint:
            self.attr['checkpoints'] = [V(pt)/TILE_SIZE for pt in course.points[2:-2]]
        self.ground = pg.Surface(course.dimensions)
        self.ground.fill('#668837')
        line = list(course.samples())
        self.rails = pg.Mask(self.ground.get_size())
        self.cones = []
        pg.event.pump()
        self.paint(line)
        pg.event.pump()
        self.start = list(course.grid())
        app.player.finish_line = V(course.points[-2 if course.sprint else 0])
        self.draw_grid(line[:120] if course.sprint else line)
        app.player.pos = self.start[0].copy()
        pg.draw.rect(self.ground, "#668837", self.ground.get_rect(), 2)

    def paint(self, line):
        ground, width = self.ground, self.course.width
        ribbon(ground, line, '#b89d65', width + 128, not self.course.sprint)
        if not self.free:
            ribbon(ground, line, '#353444', width + 68, not self.course.sprint)
            ribbon(ground, line, '#aeb8bf', width + 58, not self.course.sprint)
            ribbon(ground, line, '#b89d65', width + 32, not self.course.sprint)
            self.rails = pg.mask.from_threshold(ground, pg.Color('#aeb8bf'), (1, 1, 1, 255))
        ribbon(ground, line, '#fff0d3', width + 12, not self.course.sprint)
        ribbon(ground, line, '#505461', width, not self.course.sprint)
        if self.free:
            # Aprons connect the circular skidpad, braking lane and slalom.
            pg.draw.rect(ground, '#505461', (710, 1390, 2370, 930), border_radius=100)
            pg.draw.circle(ground, '#505461', (1730, 1920), 720)
            pg.draw.rect(ground, '#505461', (2540, 1150, 590, 1630), border_radius=140)
            pg.draw.rect(ground, '#b89d65', (880, 2700, 1310, 550), border_radius=100)
        pg.event.pump()
        self.asphalt = pg.mask.from_threshold(ground, pg.Color('#505461'), (1, 1, 1, 255))
        pg.event.pump()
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
            for x in (0, self.course.dimensions[0] - 26):
                pg.draw.rect(ground, '#b74739', (x, y, 26, 40))

    def draw_grid(self, line):
        x, y = self.course.points[int(self.course.sprint)]
        if self.course.sprint:
            self.checker(*self.course.points[-2])
        self.checker(x,y)
        for index, pt in enumerate(self.start):
            near = min((q for q in line if abs(q.x-x)<225), key=lambda q: abs(q.y-pt.y))
            pt = V(near.x+(.19 if pt.x>x else -.19)*self.course.width,pt.y)
            self.start[index] = pt
            pg.draw.lines(self.ground,'white',False,
                          [pt+(-26,18),pt+(-26,-40),pt+(26,-40),pt+(26,18)],4)

    def checker(self,x,y):
        half = round(self.course.width / 32)
        for i in range(-half, half):
            for j in range(2):
                pg.draw.rect(self.ground, ('white', '#181826')[(i+j)%2],
                             (x + i*16, y + j*16, 16, 16))
    def surface(self, pos):
        p = round(pos[0]), round(pos[1])
        if self.asphalt.get_at(p):
            return 'asphalt'
        return 'dirt' if self.dirt.get_at(p) else 'grass'

    def barriers(self, walls, pad):
        walls.draw(self.rails, pad)
        w0,n = self.course.dimensions
        for rect in [(0, 0, w0, 26), (0, n-26, w0, 26), (0, 0, 26, n), (w0-26, 0, 26, n)]:
            x, y, w, h = rect
            walls.draw(pg.Mask((w, h), fill=True), pad + (x, y))
        cone = pg.Mask((33, 33))
        for x in range(33):
            for y in range(33):
                if (x-16)**2 + (y-16)**2 <= 256:
                    cone.set_at((x, y))
        for pos in self.cones:
            walls.draw(cone, pad + pos - (16, 16))
