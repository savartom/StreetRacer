"""Inverse sample the road plane, then project stacked sprites from their feet."""
import math
from scripts.preferences import settings

import numpy as np
from scripts import video
import pygame

from scripts.settings import TILE_SIZE, WINDOW_SIZE, CARS_ATTRIBUTES
from scripts.game.decor import decorate
from scripts.game.paint import finish
from scripts.game.weather import Lighting
from scripts.game.brake_trail import BrakeTrail
from scripts.game.accelerator import road, scenery


class Projection:
    PRESETS = (0, 35, 70, 100)

    def __init__(self, value=70, width=600):
        self.grade = 0.
        self.width = width
        self.depths = np.linspace(220,-4500,1100)
        self.row_offsets = np.arange(386)-265
        self.set(value)

    def set(self, value):
        value = max(0, min(100, value))
        if getattr(self, 'value', None) == value:
            return
        self.value = value
        fraction = self.value / 100
        self.pitch = 1 - .24 * fraction
        self.k = .79 * fraction / 265
        self.origin = pygame.Vector2(self.width/2, 265)
        # Invert y = pitch*d / (1 - pitch*k*d), once per adjustment.
        rows = np.arange(386, dtype=np.float32)[:, None] - self.origin.y
        inv = 1 / (1 + self.k * rows)
        self.x = (np.arange(self.width, dtype=np.float32) - self.origin.x) * inv
        self.y = rows * inv / self.pitch

    def profile(self, app):
        slope = getattr(app.scene,'descent',None)
        if not slope:
            self.grade = 0.
            return
        forward = pygame.Vector2(0,-1).rotate_rad(-app.camera.angle)
        self.grade = slope.grade*slope.tangent.dot(forward)*self.value/100
        # The profile flattens in the distance to keep the horizon in view.
        d = self.depths
        z = self.grade*d/(1+np.abs(d)/1500)
        q = 1-self.k*(d*self.pitch+.87*z)
        rows = (d*self.pitch-.65*z)/q
        depth = np.interp(self.row_offsets,rows[::-1],d[::-1])
        self.table = np.column_stack((np.interp(self.row_offsets,rows[::-1],q[::-1]),depth))

    def project(self, delta):
        depth = delta.y * self.pitch
        if self.grade:
            z = self.grade*delta.y/(1+abs(delta.y)/1500)
            scale = 1/(1-(depth+.87*z)*self.k)
            return self.origin + (delta.x*scale,(depth-.65*z)*scale),scale
        scale = 1 / (1 - depth * self.k)
        return self.origin + (delta.x * scale, depth * scale), scale

    def sample(self, texture, camera, target, texel=1):
        c, s = math.cos(camera.angle), math.sin(camera.angle)
        c, s = c/texel, s/texel
        cx, cy = camera.offset.x/texel, camera.offset.y/texel
        if (road and texture.dtype == np.uint32 and texture.flags.c_contiguous
                and target.get_size() == (self.width,360) and target.get_pitch() == self.width*4
                and target.get_bytesize() == 4):
            road(texture.ctypes.data, texture.shape[1], texture.shape[0], target._pixels_address,
                 c, s, cx, cy, self.k, self.pitch, self.width, self.table.ctypes.data if self.grade else None)
            return
        u,v = self.x,self.y
        if self.grade:
            u = (np.arange(self.width)-self.width/2)*self.table[:,0:1]
            v = self.table[:,1:2]
        x = (u*c+v*s+cx).astype(np.int32)
        y = (v*c-u*s+cy).astype(np.int32)
        h, w = texture.shape
        np.clip(x, 0, w - 1, out=x)
        np.clip(y, 0, h - 1, out=y)
        pixels = pygame.surfarray.pixels2d(target)
        plane = texture[y, x]
        pixels.T[:] = plane[:360]
        # Include the unseen road under the lower edge so rail tops fade out last.
        rows, cols = np.nonzero((plane == 0xaeb8bf) | (plane == 0xaeb8be))
        if rows.size:
            rise = np.maximum(2, (12 * (1 + self.k * (rows-265))).astype(int))
            top = rows-rise
            stripe = plane[rows,cols] == 0xaeb8be
            # Same world-space flecks as the native renderer.
            grain = ((x[rows,cols]//3*37 + y[rows,cols]//3*17) % 23)
            wear = np.where(grain<3,0x151515,np.where(grain==8,0x242424,0))
            for level in range(1, int(rise.max())+1):
                dest = rows-level
                keep = (dest >= 0) & (dest < 360) & (rise >= level)
                pixels[cols[keep],dest[keep]] = np.where(stripe[keep],0xb73d35,0xc3bba4)-wear[keep] if level>3 else 0x343448
            keep = (top>=0) & (top<360)
            pixels[cols[keep],top[keep]] = np.where(stripe[keep],0xe4523c,0xffefcf)-wear[keep]


def forest_ground(app):
    ground = pygame.Surface((app.scene.width * TILE_SIZE, app.scene.height * TILE_SIZE))
    ground.fill(app.background)
    for tile in app.tile_group:
        image = tile.rotated_sprites[0]
        ground.blit(image, image.get_rect(center=tile.pos))
    for obj in app.main_group:
        if obj.name.isdigit():
            base = obj.cache[obj.name]['footprint']
            mask = pygame.mask.from_surface(base)
            mask.to_surface(ground, setcolor='#aeb8bf', unsetcolor=None,
                            dest=base.get_rect(center=obj.pos).topleft)
    return ground


def extend_approaches(ground, scene):
    # The sampler clamps beyond the image. Carry the road cross section
    # right through the edge, without extending the race or its collision masks.
    if not scene.course.sprint:
        return
    factor = getattr(scene,'texel',1)
    h = ground.get_height()
    for gate,edge,sign in ((scene.course.points[0],0,1),(scene.course.points[-1],h-1,-1)):
        x,y = gate[0]//factor,gate[1]//factor
        sample = y+sign*(159//factor)
        radius = 120//factor
        strip = ground.subsurface((x-radius,sample,2*radius,1)).copy()
        # Clear the rounded cap of the rail without repeating texture specks.
        asphalt = '#404b60' if scene.map_name.startswith('iroha') else (
            '#667e96' if scene.map_name.startswith('winter') else '#535862')
        half = scene.course.width//(2*factor)-4
        strip.fill(asphalt,(radius-half,0,2*half,1))
        top = min(edge,sample)
        ground.blit(pygame.transform.scale(strip,(strip.get_width(),abs(edge-sample)+1)),(x-radius,top))
        for row in range(top+15,max(sample,edge)-30,55):
            ground.fill('#ded8bb',(x-1,row,2,22))


def paint_rails(ground,scene):
    # Mark both edges by travelled length once. Only recolour actual rail pixels.
    factor = getattr(scene,'texel',1)
    line = list(scene.course.samples())
    if not scene.course.sprint:
        line.append(line[0])
    pixels = pygame.surfarray.pixels2d(ground)
    from random import Random
    rng = Random(430)
    length = 0.
    for a,b in zip(line,line[1:]):
        step = b-a
        length += step.length()
        if rng.random()<.54:
            side = rng.choice((-1,1))
            normal = step.normalize().rotate(90)*side
            for radius in (rng.uniform(95,102),rng.uniform(127,147)):
                q = (a+normal*radius)/factor
                x,y = int(q.x),int(q.y)
                if not (0<=x<ground.get_width()-5 and 0<=y<ground.get_height()-3):
                    continue
                color = ground.unmap_rgb(int(pixels[x,y]))
                if tuple(color[:3]) in ((185,164,122),(117,100,71),(148,169,188),(140,144,155),
                                         (184,157,101),(175,198,222)):
                    shift = rng.choice((-23,-14,18,24))
                    shade = tuple(channel+shift for channel in color[:3])
                    pixels[x:x+rng.randint(1,4),y:y+2] = ground.map_rgb(shade)
        if int(length/96)%2 == 0:
            continue
        normal = step.normalize().rotate(90)*(scene.course.width/2+22.5)
        for side in (-1,1):
            x,y = (a+normal*side)/factor
            radius = round(rng.choice((10,11,11,13))/factor)
            patch = pixels[int(x)-radius:int(x)+radius+1,int(y)-radius:int(y)+radius+1]
            patch[patch==0xaeb8bf] = 0xaeb8be



class Renderer:
    def __init__(self):
        self.target = pygame.Surface(WINDOW_SIZE)
        self.projection = Projection()
        self.texture = None
        self.shadow_key = None
        self.trail = BrakeTrail()
        self.ghost_trail = BrakeTrail()

    def nearby(self, app):
        if not hasattr(app.scene, 'course'):
            yield from app.main_group
            return
        if not hasattr(self, 'cells'):
            self.cells = {}
            for obj in app.main_group:
                if obj.name not in CARS_ATTRIBUTES:
                    key = int(obj.pos.x//512), int(obj.pos.y//512)
                    self.cells.setdefault(key, []).append(obj)
        yield app.player
        if app.opponent and app.opponent.car and app.opponent.car.alive():
            yield app.opponent.car
        p = self.projection
        # Transform the four frustum corners once, not every tree on the mountain.
        extent = 1/(1-265*p.k)
        half = p.width/2
        corners = [app.camera.offset + pygame.Vector2(x,y).rotate_rad(-app.camera.angle)
                   for x,y in ((-half,200),(half,200),(-half*extent,-265*extent/p.pitch),
                               (half*extent,-265*extent/p.pitch))]
        xs,ys = zip(*corners)
        for x in range(int((min(xs)-240)//512),int((max(xs)+240)//512)+1):
            for y in range(int((min(ys)-240)//512),int((max(ys)+240)//512)+1):
                yield from self.cells.get((x,y),())

    def visible(self, app):
        camera = app.camera
        p = self.projection
        extent = 1/(1-265*p.k)
        cosine, sine = math.cos(camera.angle), math.sin(camera.angle)
        offset_x, offset_y = camera.offset
        far_x = p.width/2*extent+220
        angle = math.degrees(camera.angle)
        detail = settings['detail']
        for obj in self.nearby(app):
            if obj.name.isdigit():
                continue
            dx, dy = obj.pos.x-offset_x, obj.pos.y-offset_y
            y = dx*sine + dy*cosine
            if y < -2000 or y > 340:
                continue
            if not detail and y < -800 and obj.name not in CARS_ATTRIBUTES:
                continue
            x = dx*cosine - dy*sine
            if abs(x)>far_x:
                continue
            delta = pygame.Vector2(x,y)
            point, scale = p.project(delta)
            r = obj.radius * scale
            if point.x < -r or point.x > p.width + r or point.y < -r or point.y > 360 + r:
                continue
            tree = obj.name not in CARS_ATTRIBUTES
            if tree:
                # Reject surfaces above/below the frustum before rotating layers.
                half = (obj.cache[obj.name]['footprint'].get_width()*.75 + abs(obj.y_offset.y))*scale
                if abs(point.y + obj.y_offset.y*scale - 180) > 180+half:
                    continue
            obj.screen_pos = point
            obj.angle = round(obj.rot - angle) % 360
            views = obj.cache[obj.name]['braking'] if not tree and getattr(obj,'braking',False) else obj.rotated_sprites
            image = views[obj.angle]
            if obj is app.player:
                image = finish(image,obj.name)
            height = scale if tree else scale * p.pitch
            zoom = obj.attrs['scale'] if tree else 1
            if tree:
                w,h = image.get_size()
                center = point + obj.y_offset * height
                if (abs(center.x-p.width/2) > p.width/2+w*scale*zoom/2+1 or
                        abs(center.y-180) > 180+h*height*zoom/2+1):
                    continue
                if scenery and image.get_pitch()==w*4 and image.get_bytesize()==4:
                    rect = pygame.Rect(0,0,int(w*scale*zoom),int(h*height*zoom))
                    rect.center = center
                    yield delta.y,image,rect,True,False,obj
                    continue
            if scale != 1 or height != 1 or zoom != 1:
                image = pygame.transform.scale_by(image, (scale*zoom, height*zoom))
            rect = image.get_rect(center=point + obj.y_offset * height)
            if getattr(obj, 'ghost', False):
                tint = pygame.Surface(image.get_size(), pygame.SRCALPHA)
                tint.blit(image,(0,0))
                tint.fill((0,100,150,0),special_flags=pygame.BLEND_RGBA_ADD)
                tint.set_alpha(136)
                image = tint
            yield delta.y, image, rect, tree, getattr(obj, "ghost", False), obj

    def draw(self, app):
        width = video.world_width()
        if self.projection.width != width:
            self.projection = Projection(self.projection.value,width)
            self.target = pygame.Surface((width,360))
        if self.texture is None:
            ground = getattr(app.scene, 'ground', None) or forest_ground(app)
            # Keep decoration out of the rail material used by the projection.
            if not hasattr(app.scene,"texel"):
                decorate(app, ground)
            if hasattr(app.scene, 'rails'):
                app.scene.rails.to_surface(ground,setcolor='#aeb8bf',unsetcolor=None)
                if not app.scene.free:
                    paint_rails(ground,app.scene)
                    extend_approaches(ground,app.scene)
            self.texture = pygame.surfarray.pixels2d(ground).T
        self.projection.profile(app)
        self.projection.sample(self.texture, app.camera, self.target, getattr(app.scene,"texel",1))
        app.effects.draw(app, self)
        car = self.projection.origin
        body = None
        fade_area = pygame.Rect(car.x - 42, car.y - 48, 84, 96)
        for _, image, rect, tree, ghost, obj in sorted(self.visible(app), key=lambda item: item[0]):
            faded = tree and rect.colliderect(fade_area)
            if tree and scenery and self.target.get_pitch()==width*4 and image.get_bytesize()==4:
                scenery(image._pixels_address,*image.get_size(),self.target._pixels_address,
                        width,rect.x,rect.y,rect.w,rect.h,int(faded))
                continue
            if faded:
                image = image.copy()
                image.set_alpha(75)
            if ghost:
                # The trail belongs behind the ghost and can be occluded by the player.
                self.ghost_trail.draw(app,self.projection,self.target,obj)
            if not tree and not ghost:
                key = (obj.name,obj.angle,image.get_size(),getattr(obj,'braking',False))
                if key != self.shadow_key:
                    self.car_mask = pygame.mask.from_surface(image)
                    self.shadow = self.car_mask.to_surface(setcolor='#171926', unsetcolor=None)
                    self.shadow.set_alpha(90)
                    self.shadow_key = key
                if obj is app.player:
                    body = self.car_mask,rect
                self.target.blit(self.shadow, rect.move(4, 6))
            self.target.blit(image, rect)
        if app.weather:
            if not hasattr(self,'lighting') or self.lighting.mask.get_width()!=width:
                self.lighting = Lighting(width)
            self.lighting.apply(self.target,app,self.projection,body)
        self.trail.draw(app,self.projection,self.target,app.player)
        if pygame.display.get_surface().get_size() == video.SIZE:
            # At 1:1 HUD scale draw directly into the display, avoiding a full-frame copy.
            canvas = app.screen
            app.screen = pygame.display.get_surface()
            try:
                pygame.transform.scale(self.target,video.SIZE,app.screen)
                app.labels.draw()
                app.minimap.draw()
                pygame.display.flip()
            finally:
                app.screen = canvas
            return
        # Keep the HUD at the same aspect ratio on every monitor.
        app.screen.fill((1,2,3))
        app.screen.set_colorkey((1,2,3))
        app.labels.draw()
        app.minimap.draw()
        video.present(self.target)
        app.screen.set_colorkey(None)
