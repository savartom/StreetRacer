"""Two fixed mountain itineraries. Expand a backbone into clear, non-crossing
switchbacks, then soften and displace the bends before spline sampling."""
from math import sin, pi
from random import Random
from pygame.math import Vector2 as V


def traverse(n, rows, seed):
    rng = Random(seed)
    # Keep launch and run-out straight, with room for the starting grid.
    path = [(1,y) for y in range(3)] + [(x,2) for x in range(2,n-1)]
    path += [(n-2,y) for y in range(3,rows)]
    occupied = set(path)
    while True:
        candidates = []
        for i in range(2,len(path)-3):
            x,y = path[i]
            u,v = path[i+1]
            for sign in (-1,1):
                dx,dy = (v-y)*sign,(x-u)*sign
                a,b = (x+dx,y+dy),(u+dx,v+dy)
                if (a not in occupied and b not in occupied and
                        all(0<=x<n and 0<=y<rows for x,y in (a,b))):
                    candidates.append((i,a,b))
        if not candidates:
            break
        i,a,b = rng.choice(candidates)
        path[i+1:i+1] = [a,b]
        occupied.update((a,b))

    points = [V(x,y)*540 + (350,350) for x,y in path]
    for i in range(3,len(points)-3):
        points[i] += V(rng.uniform(-74,74),rng.uniform(-74,74))
    for _ in range(2):
        smooth = points.copy()
        for i in range(3,len(points)-3):
            smooth[i] = points[i].lerp((points[i-1]+points[i+1])/2,rng.uniform(.10,.29))
        points = smooth
    # Two smooth shears break up grid alignments without folding the road.
    for i, p in enumerate(points):
        x,y = p
        w = (n-1)*540
        p.x += (sin((x-350)*pi/w)*285+65)*sin(y/1060 + seed)
        p.y += (sin((y-350)*pi/((rows-1)*540))*240+65)*sin(p.x/900)
        if rows != n:
            p.x += 820 + 540*sin(y/2000) + 160*sin(y/775)
            p.y += 230 + 125*sin(x/790)
        else:
            p.x = .895*x + 490 + 405*sin(y/1980)
            p.y *= 1.21
    for i in (0,2,-1,-3):
        points[i].x = points[1 if i>=0 else -2].x
    return tuple((round(p.x),round(p.y)) for p in points)
