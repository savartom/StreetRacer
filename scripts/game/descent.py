"""Haruna: station in world pixels, elevation in metres, grade positive downhill."""
from math import sin, cos, pi
from pygame.math import Vector2 as V
from functools import lru_cache


# mass (kg), effective wheel force (N), braking g, lateral g (arcade assistance)
TUNE = {
    'subaru_impreza_gc8': (1260,7380,1.14,1.79),
    'nissan_gt-r_r32': (1430,7900,1.10,1.71),
    'honda_s2000': (1240,6350,1.15,1.86),
    'honda_civic_eg6': (1050, 5460, 1.14, 1.86),
    'toyota_ae86': (960, 4920, 1.16, 1.95),
    'mazda_rx-7': (1260, 6870, 1.12, 1.80),
    'mitsubishi_evo_iii': (1290, 7160, 1.13, 1.76),
    'nissan_skyline_r34': (1550, 8690, 1.07, 1.63),
    'lamborghini_aventador': (1580, 10100, 1.02, 1.47),
    'dodge_challenger': (1880, 9980, 1.01, 1.55),
    'hyundai_creta': (1300, 6300, 1.10, 1.78),
    'toyota_land_cruiser': (2400, 11900, .98, 1.48),
    'ford_f-150': (2150, 10600, .97, 1.49),
}


def resistance(speed, mass):
    return .26 + .43*speed*speed/mass


@lru_cache(maxsize=None)
def stats(name):
    mass, force, brake, _ = TUNE[name]
    v = t = distance = 0.
    while v < 100/3.6:
        v += (force/mass-resistance(v,mass))/120
        t += 1/120
    while v > 0:
        v = max(0,v-(9.81*brake+resistance(v,mass))/120)
        distance += v/120
    return t, distance


class Descent:
    def __init__(self, points, course, summit=1200, drop=550):
        self.uphill = False
        self.summit, self.drop = summit, drop
        self.cells = {}
        self.all_points = []
        distance = 0.
        for i,p in enumerate(points):
            if i:
                distance += p.distance_to(points[i-1])
            if p == course.points[1]:
                start = distance
            if p == course.points[-2]:
                end = distance
            if i%5 == 0:
                a,b = points[max(0,i-3)],points[min(len(points)-1,i+3)]
                tangent = (b-a).normalize()
                key = int(p.x//192),int(p.y//192)
                self.all_points.append((p,distance,tangent))
                self.cells.setdefault(key,[]).append(self.all_points[-1])
        self.start = start
        self.length = (end-start)/16
        self.tangent = V(0,1)
        self.elevation = self.summit
        self.grade = 0.

    @classmethod
    def for_route(cls, route, points, course):
        hill = cls(points,course,1280,590) if route.startswith('iroha') else cls(points,course)
        hill.uphill = route.endswith('_up')
        hill.elevation = hill.summit-hill.drop if hill.uphill else hill.summit
        return hill

    def locate(self, pos):
        x,y = int(pos.x//192),int(pos.y//192)
        candidates = (pt for i in range(x-1,x+2) for j in range(y-1,y+2)
                      for pt in self.cells.get((i,j),()))
        def separation(pt):
            return pos.distance_squared_to(pt[0])
        nearest = min(candidates,key=separation,default=None)
        p,s,self.tangent = nearest or min(self.all_points,key=separation)
        metres = (s-self.start+(pos-p).dot(self.tangent))/16
        self.grade,self.elevation = self.profile(metres)

    def profile(self, metres):
        if self.uphill:
            metres = self.length-metres
        grade = self.drop/self.length
        elevation = self.summit - metres*grade
        # Integrate the same smooth grade used by the tyres and camera.
        for cycles,amp in ((4,.029),(13,.027),(31,.023),(57,.016)):
            k = 2*pi*cycles/self.length
            grade += amp*sin(k*metres)
            elevation -= amp*(1-cos(k*metres))/k
        return (-grade if self.uphill else grade),elevation
