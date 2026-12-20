"""Use the simulation profile on static route diagrams and scrolling minimaps."""
from functools import lru_cache
import pygame as pg
from scripts.game.course import ROUTES, DESCENTS
from scripts.game.descent import Descent
from scripts.game.opponents import sector_cuts


def grade_color(grade):
    # Positive in the descent model means downhill.
    if grade < 0:
        return pg.Color('#fff1dd').lerp('#ff4a42',min(1,-grade/.045))
    if grade < .065:
        return pg.Color('#edf3fb').lerp('#74f89a',grade/.065)
    return pg.Color('#74f89a').lerp('#00ac85',min(1,(grade-.065)/.075))


@lru_cache(None)
def path(route):
    course = ROUTES[route]
    pts = list(course.samples())
    gates = course.points[2:-2] if course.sprint else course.points[2::2]
    hill = Descent.for_route(route,pts,course) if route in DESCENTS else None
    if course.sprint:
        pts = pts[pts.index(pg.Vector2(course.points[1])):pts.index(pg.Vector2(course.points[-2]))+1]
    else:
        pts.append(pts[0])
    cuts = [pts.index(pg.Vector2(gates[i])) for i in sector_cuts(len(gates))]
    colors = []
    metres = 0.
    if hill:
        for a,b in zip(pts,pts[1:]):
            colors.append(grade_color(hill.profile(metres)[0]))
            metres += a.distance_to(b)/16
    return pts,colors,cuts


def draw_route(surface,route,points,width):
    _,colors,cuts = path(route)
    if colors:
        for a,b,color in zip(points,points[1:],colors):
            pg.draw.line(surface,color,a,b,width)
    else:
        pg.draw.lines(surface,'#e8ede7',False,points,width)
    for i in cuts:
        pg.draw.circle(surface,'#102232',points[i],5)
        pg.draw.circle(surface,'#ffd36e',points[i],3)
    pg.draw.circle(surface,'#86eedb',points[0],4)
    if ROUTES[route].sprint:
        pg.draw.circle(surface,'white',points[-1],4)
