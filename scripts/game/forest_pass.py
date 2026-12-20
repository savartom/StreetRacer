"""Half-resolution terrain for long narrow roads. Physics stays in world pixels."""
from random import Random

import pygame as pg
from pygame.math import Vector2 as V

from scripts.settings import TILE_SIZE
from scripts.game.course import ROUTES, ribbon
from scripts.game.stacked_sprite import StackedSprite


class ForestPass:
    free = False
    cones = ()
    texel = 2

    def __init__(self, app):
        import gc
        gc.collect()
        self.map_name = app.map_name
        self.iroha = self.map_name.startswith('iroha')
        self.course = course = ROUTES[app.map_name]
        w, h = course.dimensions
        self.width, self.height = -(-w//TILE_SIZE), -(-h//TILE_SIZE)
        self.attr = dict(finish_width=course.width+32,
                         checkpoints=[V(p)/TILE_SIZE for p in course.points[2:-2]])
        self.start = list(course.grid())
        app.player.pos = self.start[0].copy()
        app.player.finish_line = V(course.points[-2])
        self.ground = ground = pg.Surface((w//2,h//2))
        ground.fill('#49796b' if self.iroha else '#617c43')
        from scripts.game.descent import Descent
        points = list(course.samples())
        self.descent = Descent.for_route(app.map_name,points,course)
        line = [p/2 for p in points]
        for color,width in [('#756447',144),('#303443',122),('#aeb8bf',116),
                            ('#b9a47a',103),('#ffedbf',92),('#535862',87)]:
            if self.iroha and width==144:
                color='#8c909b'
            ribbon(ground,line,color,width,False)
            pg.event.pump()
        def mask(color):
            return pg.mask.from_threshold(ground,pg.Color(color),(1,1,1,255))
        self.rails = mask('#aeb8bf')
        self.asphalt = mask('#535862')
        self.dirt = mask('#b9a47a')
        self.dress(app,line)
        for x,y in (course.points[1], course.points[-2]):
            for i in range(-5,5):
                for j in range(2):
                    ground.fill(('white','#181826')[(i+j)%2],(x//2+i*8,y//2+j*8,8,8))
        for pt in self.start:
            pg.draw.lines(ground,'white',False,[pt/2+d for d in
                          ((-13,9),(-13,-20),(13,-20),(13,9))],2)

    def dress(self,app,line):
        rng = Random(33)
        ground = self.ground
        field = ground.map_rgb(pg.Color('#49796b' if self.iroha else '#617c43'))
        if self.iroha:
            pixels = pg.PixelArray(ground)
            pixels.replace(pg.Color('#535862'),pg.Color('#404b60'))
            pixels.replace(pg.Color('#b9a47a'),pg.Color('#94a9bc'))
            pixels.close()
        grass = ('#628d77','#365d59','#ffbccd') if self.iroha else ('#81964d','#486840','#a1a557')
        aggregate = ('#4c576c','#394257') if self.iroha else ('#60656b','#494f5b')
        occupied = set()
        def place(kind,pt):
            # Nearby traverses can seed the same stand of trees several times.
            cell = int(pt.x//70), int(pt.y//70)
            if cell in occupied and kind != 'flag':
                return
            occupied.add(cell)
            obj = StackedSprite(app,kind,pt*2/TILE_SIZE,rng.randrange(360))
            app.collision_group.remove(obj)
        # Scatter along the road, leaving distant empty terrain unallocated in the sprite index.
        for i in range(1,len(line)-1):
            pt = line[i]
            side = (line[i+1]-line[i-1]).normalize().rotate(90)
            if self.iroha:
                for sign in (-1,1):
                    edge = pt+side*sign*35
                    pg.draw.line(ground,'#f3efe0',edge,edge+(line[i+1]-pt),2)
                    if i%4==0:
                        q = pt+side*sign*rng.randint(30,41)
                        ground.fill('#f4b4bb',(q.x,q.y,2,1))
            elif i%10<5:
                pg.draw.line(ground,'#e1ba76',pt,line[i+1],2)
            for sign in (-1,1):
                q = pt+side*sign*rng.randint(6,39)
                ground.fill(rng.choice(aggregate),(q.x,q.y,2,2))
                for _ in range(3):
                    q = pt+side*sign*rng.randint(76,310)
                    if ground.get_at_mapped((int(q.x),int(q.y)))==field:
                        ground.fill(rng.choice(grass),(q.x,q.y,7,2))
                if i%13==0:
                    for radius in (115,193,288,407):
                        q=pt+side*sign*(radius+rng.randint(-17,17))
                        if 30<q.x<ground.get_width()-30 and 30<q.y<ground.get_height()-30 and all(
                            ground.get_at_mapped((int(q.x)+dx,int(q.y)+dy))==field
                            for dx,dy in ((0,0),(24,0),(-24,0),(0,24),(0,-24))):
                            kinds = ('pine','pine','rock','birch','oak') if i<len(line)*.6 else (
                                'maple','pine','oak','maple','rock')
                            if self.iroha:
                                kinds = ('sakura','sakura','sakura','pine','rock','birch') if i%1100<770 else ('pine','rock','oak','sakura')
                            if all(q.distance_to(V(gate)/2)>125 for gate in (self.course.points[1],self.course.points[-2])):
                                place(rng.choice(kinds),q)
        for gate in (self.course.points[1],self.course.points[-2]):
            for sign in (-1,1):
                place('flag',V(gate)/2+(sign*99,0))

    def surface(self,pos):
        p = int(pos.x//2), int(pos.y//2)
        return 'asphalt' if self.asphalt.get_at(p) else 'dirt' if self.dirt.get_at(p) else 'grass'

    def barriers(self,walls,pad):
        # Mask.scale overflows its integer row accumulator on an 83,200 px map.
        w,h = self.rails.get_size()
        for y in range(0,h,2048):
            rows = min(h-y,2048)
            strip = pg.Mask((w,rows))
            strip.draw(self.rails,(0,-y))
            walls.draw(strip.scale((2*w,2*rows)),pad+(0,2*y))
