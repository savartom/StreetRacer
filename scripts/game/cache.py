"""On-demand sprite stacking with a shared byte budget for all orientations."""
from collections import OrderedDict
from functools import partial

import pygame
import pytmx
from scripts.game.dimensions import FLEET

from scripts.settings import MAP_ATTRIBUTES, STACKED_SPRITE_ATTRIBUTES


class SurfacePool:
    def __init__(self, budget=160 * 1024**2):
        self.budget = budget
        self.used = 0
        self.entries = OrderedDict()

    def get(self, key, build):
        if key in self.entries:
            self.entries.move_to_end(key)
            return self.entries[key][0]
        image = build(key[1])
        size = image.get_pitch() * image.get_height()
        while self.entries and self.used + size > self.budget:
            _, (_, freed) = self.entries.popitem(last=False)
            self.used -= freed
        if size <= self.budget:
            self.entries[key] = image, size
            self.used += size
        return image


class Views:
    def __init__(self, pool, build, step=1):
        self.pool, self.build, self.step = pool, build, step

    def __getitem__(self, angle):
        angle = round(angle / self.step) * self.step % 360
        return self.pool.get((self, angle), self.build)


def keyed(size):
    surface = pygame.Surface(size)
    surface.fill('khaki')
    surface.set_colorkey('khaki')
    return surface


def stack(layers, zoom, angle, *, preview=False, body_height=None):
    # The original renderer flipped the finished stack on both axes.
    rotated = [pygame.transform.rotate(layer, angle + 180) for layer in layers]
    width, height = rotated[0].get_size()
    if body_height is not None:
        # Keep each slice intact. Only foreshorten its depth in the rotating
        # preview, where the old full plan + full height made the wheelbase look short.
        depth = round(height*.76) if preview else height
        rise = body_height
        surface = keyed((width,depth+rise))
        bottom = rise
        for i, layer in enumerate(rotated):
            if preview:
                layer = pygame.transform.scale(layer,(width,depth))
            top = round(rise*(len(layers)-1-i)/len(layers))
            for y in range(top,bottom):
                surface.blit(layer,(0,y))
            bottom = top
        return surface
    surface = keyed((width, height + len(layers)))
    for i, layer in enumerate(rotated):
        y = len(layers) - i - 1
        for offset in range(2):
            surface.blit(layer, (0, y + offset))
    return surface if zoom == 1 else pygame.transform.scale_by(surface, zoom)


BODY_SIZE = {name:spec.size for name,spec in FLEET.items()}


def side_profile(layers, scale, rise):
    # One visible voxel per row of each slice, without looking down on the roof.
    width, length = layers[0].get_size()
    image = pygame.Surface((length,len(layers)), pygame.SRCALPHA)
    for z,layer in enumerate(layers):
        key = layer.get_colorkey()
        for y in range(length):
            for x in range(width):
                colour = layer.get_at((x,y))
                if colour != key:
                    image.set_at((y,len(layers)-1-z),colour)
                    break
    return pygame.transform.scale(image,(length*scale,rise))


def wheels(layer,name,z):
    # Five-voxel tyres, like the stock Skyline, with an inset three-voxel rim.
    if z>4:
        return
    radius = 1 if z in (0,4) else 2
    rim = {'subaru_impreza_gc8':'#e5af44','nissan_gt-r_r32':'#727987',
           'honda_civic_eg6':'#a3988d'}.get(name,'#a7afbf')
    for axle in FLEET[name].axles:
        for x in (0,layer.get_width()-1):
            width = 2 if z <= 1 else 1
            left = 0 if x == 0 else layer.get_width()-width
            layer.fill('#111520',(left,axle-radius,width,2*radius+1))
            if 1<=z<=3:
                hub = 1 if z==2 else 0
                layer.fill(rim,(x,axle-hub,1,2*hub+1))
            if z==2:
                layer.set_at((x,axle),'#252737')


# Inclusive source layer and rear-row ranges of each red lens.
LENSES = {
    'subaru_impreza_gc8': (4,6,0,1), 'nissan_gt-r_r32': (4,6,0,1), 'honda_s2000': (4,6,0,1),
    'honda_civic_eg6': (4,5,0,1), 'mazda_rx-7': (4,6,2,2),
    'mitsubishi_evo_iii': (4,6,1,1), 'toyota_ae86': (4,6,0,0),
    'ford_f-150': (5,6,1,2), 'toyota_land_cruiser': (6,7,1,3),
    'hyundai_creta': (6,6,0,1), 'dodge_challenger': (6,6,1,1),
    'nissan_skyline_r34': (5,5,1,1), 'lamborghini_aventador': (5,5,2,2),
}


class Cache:
    viewing_angle = 1

    def __init__(self):
        self.pool = SurfacePool()
        self.stacked_sprite_cache = {}
        self.map_cache = {}
        for name, attrs in STACKED_SPRITE_ATTRIBUTES.items():
            self.model(name, attrs)
        for name, attrs in MAP_ATTRIBUTES.items():
            self.load_map(name, attrs)

    def model(self, name, attrs):
        scale = attrs['scale']
        if attrs.get('procedural'):
            from scripts.game.classics import build
            sheet = build(name,*BODY_SIZE[name])
        else:
            sheet = pygame.image.load(attrs['path']).convert_alpha()
        height = sheet.get_height() // attrs['number_layers']
        layers, lit = [], []
        if name in FLEET:
            rows = FLEET[name].rows(height)
        for i in reversed(range(attrs['number_layers'])):
            source = sheet.subsurface((0, i * height, sheet.get_width(), height))
            layer = keyed(source.get_size())
            layer.blit(source, (0, 0))
            if name=='frost':
                with pygame.PixelArray(layer) as px:
                    px.replace((24,52,64),(48,82,103))
                    px.replace((117,164,188),(107,148,173))
            if name=='pine':
                # Keep the sunny side readable without the yellow-green stripe.
                with pygame.PixelArray(layer) as px:
                    for tone in ((128,175,88),(117,170,86)):
                        px.replace(tone,(62,123,86))
            if name in BODY_SIZE:
                w,h = BODY_SIZE[name]
                sw = layer.get_width()
                centered = keyed((w,h))
                lamps = keyed((w,h))
                low,high,near,far = LENSES[name]
                for x in range(w):
                    # Resolve ties towards the outside on both sides.
                    edge = min(x,w-1-x)
                    sx = ((2*edge+1)*sw-1)//(2*w)
                    if x >= w/2:
                        sx = sw-1-sx
                    for y in range(h):
                        sy = rows[y]
                        color = layer.get_at((sx,sy))
                        centered.set_at((x,y),color)
                        r,g,b,_ = color
                        if (low <= len(layers) <= high and near <= sy <= far
                                and r > 100 and g < 110 and r > 1.8*g and r > 1.6*b):
                            color = (255,148,125) if r >= 230 else (255,38,45)
                        lamps.set_at((x,y),color)
                if name in ('toyota_ae86','honda_civic_eg6','mazda_rx-7','mitsubishi_evo_iii'):
                    # Shade exposed flanks and chamfer the ends of the bonnet and roof.
                    z = len(layers)
                    for y in range(3,h):
                        for x in range(w//2):
                            if centered.get_at((x,y))[:3] == (240,230,140):
                                continue
                            for edge_x in (x,w-1-x):
                                r,g,b,_ = centered.get_at((edge_x,y))
                                if name=='honda_civic_eg6' and z==4 and (r,g,b)==(153,27,51):
                                    r,g,b = 227,39,51
                                if z>=7 and y>=h-3 and x<2:
                                    shade = (240,230,140)
                                else:
                                    gain = .74 if z<=5 else .86
                                    shade = tuple(round(v*gain) for v in (r,g,b))
                                for surface in (centered,lamps):
                                    surface.set_at((edge_x,y),shade)
                            break
                if attrs.get('procedural') or name=='honda_civic_eg6':
                    for surface in (centered,lamps):
                        wheels(surface,name,len(layers))
                layer = centered
                lit.append(lamps)
            layers.append(layer)
        footprint = pygame.transform.flip(layers[attrs['mask_layer']], True, True)
        footprint = pygame.transform.scale_by(footprint, scale)
        model = self.stacked_sprite_cache[name] = {'footprint': footprint}
        if lit:
            rise = round(FLEET[name].height*scale/125)
            model['side'] = side_profile(layers,scale,rise)
            # Rotate at display resolution so narrow details survive diagonal views.
            layers = [pygame.transform.scale_by(layer,scale) for layer in layers]
            lit = [pygame.transform.scale_by(layer,scale) for layer in lit]
            for view,cuts in [('rotated_sprites',layers),('braking',lit),('preview',layers)]:
                draw = partial(stack,cuts,1,body_height=rise,preview=view=='preview')
                model[view] = Views(self.pool,draw)
        else:
            model['rotated_sprites'] = Views(self.pool,partial(stack,layers,1),2)

    def load_map(self, name, attrs):
        path = attrs['path']
        tiles = pytmx.load_pygame(f'{path}/tiles.tmx')
        mini = pytmx.load_pygame(f'{path}/minimap.tmx')
        cache = self.map_cache[name] = {'map': {}, 'minimap': {}}
        for y in range(tiles.height):
            for x in range(tiles.width):
                gid = tiles.get_tile_gid(x, y, 0)
                tile = pygame.transform.scale_by(tiles.get_tile_image(x, y, 0), attrs['scale'])
                base = keyed(tile.get_size())
                base.blit(tile, (0, 0))
                cache['map'][gid] = Views(self.pool, partial(pygame.transform.rotate, base))
                small = pygame.transform.scale_by(mini.get_tile_image(x, y, 0), attrs['minimap_scale'])
                cache['minimap'][gid] = small
                if gid - 1 in attrs['barriers']:
                    self.model(str(gid), dict(path=f'{path}/barriers/{gid - 1}.png',
                                              scale=attrs['scale'], number_layers=attrs['number_layers'],
                                              mask_layer=attrs['barrier_mask_layer']))
