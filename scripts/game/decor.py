"""Seeded scenery shared by the Tiled forest and procedural circuits."""
from random import Random
import pygame as pg
from scripts.settings import TILE_SIZE
from scripts.game.stacked_sprite import StackedSprite


def decorate(app, ground):
    rng = Random(app.map_name)
    w, h = ground.get_size()
    scene = app.scene
    generated = hasattr(scene, 'course')
    grass = ground.map_rgb(pg.Color('#668837' if generated else app.background))
    def field(x, y):
        return 0 <= x < w and 0 <= y < h and ground.get_at_mapped((x,y)) == grass

    def place(kind, x, y, angle=0):
        obj = StackedSprite(app, kind, pg.Vector2(x,y)/TILE_SIZE, angle)
        app.collision_group.remove(obj)

    if generated:
        for x in range(60, w-60, 113):
            for y in range(60, h-60, 113):
                u,v = x+rng.randrange(-27,28), y+rng.randrange(-27,28)
                if not all(field(u+i,v+j) for i,j in [(0,0),(-45,0),(45,0),(0,-45),(0,45)]):
                    continue
                if scene.free:
                    if min(u,v,w-u,h-v)<155:
                        place('pine',u,v,rng.randrange(360))
                    continue
                sx,sy = scene.course.points[int(scene.course.sprint)]
                if abs(u-sx)<430 and sy-280<v<sy+675:
                    continue
                kind = rng.choice(('pine','pine','pine','rock','birch','oak','maple'))
                if app.map_name == 'city':
                    if (x+y)%3:
                        place(rng.choice(('tower','hotel')),u,v,0)
                elif app.map_name.startswith('winter'):
                    place('frost' if kind!='rock' else 'rock',u,v,rng.randrange(360))
                else:
                    place(kind,u,v,rng.randrange(360))
        for x,y in scene.cones:
            place('cone',x,y)
        if not scene.free:
            line=list(scene.course.samples())
            origin=pg.Vector2(scene.course.points[int(scene.course.sprint)])
            approach = line[:120]
            # Follow the local road normal, and reject sites near other bends.
            reserved = []
            for side in (-1,1):
                for kind,dy,extra,radius in [('tent',-125,200,84),('flag',65,111,46),
                                              ('tire',285,88,25),('tire',350,88,25),
                                              ('tire',415,88,25),('flag',550,111,46)]:
                    index=min(range(1,len(approach)-1),key=lambda j: abs(approach[j].y-origin.y-dy))
                    normal=(line[index+1]-line[index-1]).normalize().rotate(-90)
                    base = line[index] if dy>=0 else origin+(0,dy)
                    for shift in range(0,121,20):
                        pos=base+normal*side*(scene.course.width/2+extra+shift)
                        if (not field(int(pos.x),int(pos.y)) or
                            any(pos.distance_to(p)<scene.course.width/2+34+radius for p in line) or
                            any(pos.distance_to(p)<r+radius for p,r in reserved)):
                            continue
                        reserved.append((pos,radius))
                        place(kind,pos.x,pos.y,90 if kind!='flag' else (0 if side<0 else 180))
                        break
            for i in (range(1,len(line)-2) if scene.course.sprint else range(len(line))):
                pt=line[i]
                normal=(line[(i+1)%len(line)]-line[i-1]).normalize().rotate(90)
                for sign in (-1,1):
                    edge=pt+normal*sign*(scene.course.width/2-5)
                    next_pt = line[(i+1)%len(line)]
                    n2 = (line[(i+2)%len(line)]-pt).normalize().rotate(90)
                    end = next_pt+n2*sign*(scene.course.width/2-5)
                    a,b = normal*6,n2*6
                    pg.draw.polygon(ground, '#f2e7ca' if (i//4)%2 else '#dc5340',
                                    (edge-a,edge+a,end+b,end-b))
    else:
        for x in (68,370):
            for y in (2980,3180):
                place('flag',x,y)
    if app.map_name.startswith('winter'):
        flecks = ('#b9d1e4','#eaf7ff','#aac7d9')
        road = ('#758da4','#587189')
        for j in range(w*h//630):
            if j%50000 == 0:
                pg.event.pump()
            x,y = rng.randrange(w),rng.randrange(h)
            if field(x,y):
                col=rng.choice(flecks)
                ground.fill(col,(x,y,rng.randrange(4,17),3))
                ground.fill(col,(x+4,y-3,5,3))
                if app.map_name.startswith('winter') and not rng.randrange(7):
                    pg.draw.lines(ground,'#7794a1',False,[(x,y-6),(x+6,y),(x+8,y-9)],2)
        for i in range(1,len(line)-1):
            pt = line[i]
            side = (line[i+1]-line[i-1]).normalize().rotate(90)
            for _ in range(3):
                delta = rng.choice((-1,1))*rng.choice((16,56))+rng.uniform(-13,13)
                q = pt+side*delta
                if ground.get_at((int(q.x),int(q.y)))[:3]==(80,84,97):
                    ground.fill(rng.choice(road),(q.x,q.y,rng.randrange(2,7),3))
            if app.map_name.startswith('winter') and rng.random()<.23:
                q = pt+side*rng.choice((-1,1))*rng.uniform(68,76)
                pg.draw.circle(ground,'#aec7db',q,rng.randrange(2,6))
    if app.map_name in ('winter','winter_up','city'):
        winter = app.map_name.startswith('winter')
        palette = {
            '#668837': '#cfdfed' if winter else '#282640',
            '#b89d65': '#afc6de' if winter else '#687196',
            '#505461': '#667e96' if winter else '#38394e',
            '#dc5340': '#4ba1bd' if winter else '#bd4b93',
            '#fff0d3': '#f7ffff' if winter else '#ffd45c',
        }
        pixels = pg.PixelArray(ground)
        for old,new in palette.items():
            pixels.replace(pg.Color(old),pg.Color(new))
        pixels.close()
        pg.draw.rect(ground,palette['#668837'],ground.get_rect(),2)
        return
    # Tiny clusters of meadow flowers, grasses and flecks of aggregate.
    for _ in range(26000):
        x,y=rng.randrange(w),rng.randrange(h)
        if field(x,y):
            c=rng.choice(('#709449','#799d42','#527d43','#81a740'))
            ground.fill(c,(x,y,rng.randrange(5,20),4))
            ground.fill(c,(x+4,y-4,5,4))
            if rng.randrange(9)==0:
                ground.fill(rng.choice(('#ffca49','#fff1c6','#fc8965')),(x+4,y-7,4,4))
        elif generated and scene.asphalt.get_at((x,y)) and ground.get_at((x,y))[:3]==(80,84,97):
            ground.fill(rng.choice(('#585b67','#484c5a')),(x,y,5,3))
    if not generated:
        for x in (-65, w+65):
            for y in range(0,h,115):
                place(rng.choice(('pine','oak','birch')),x,y,rng.randrange(360))
    for obj in app.main_group:
        if obj.name in ('oak','maple','pine','birch','tent'):
            x,y=obj.pos
            # Shadows stay fixed to the terrain while the camera turns.
            if not field(int(x),int(y)):
                continue
            for i in range(6):
                if field(int(x)+i*7+30,int(y)+i*6):
                    pg.draw.ellipse(ground,'#385a40',(x-30+i*7,y-24+i*6,59,48))
    pg.draw.rect(ground,pg.Color('#668837' if generated else app.background),ground.get_rect(),2)
