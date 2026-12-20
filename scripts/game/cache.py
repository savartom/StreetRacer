"""On-demand sprite stacking with a shared byte budget for all orientations."""
from collections import OrderedDict
from functools import partial

import pygame
import pytmx

from scripts.settings import MAP_ATTRIBUTES, STACKED_SPRITE_ATTRIBUTES, CARS_ATTRIBUTES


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


def stack(layers, zoom, angle):
    # The original renderer flipped the finished stack on both axes.
    rotated = [pygame.transform.rotate(layer, angle + 180) for layer in layers]
    width, height = rotated[0].get_size()
    surface = keyed((width, height + len(layers)))
    for i, layer in enumerate(rotated):
        y = len(layers) - i - 1
        for offset in range(2):
            surface.blit(layer, (0, y + offset))
    return surface if zoom == 1 else pygame.transform.scale_by(surface, zoom)


# Common plan scale, about 16 world pixels per metre. Apply before rotation
# so the visual silhouette and the collision mask use the same dimensions.
BODY_SIZE = {
    'honda_civic_eg6': (14,32),
    'toyota_ae86': (13,34), 'mazda_rx-7': (14,34), 'mitsubishi_evo_iii': (14,35),
    'ford_f-150': (16,43), 'toyota_land_cruiser': (16,39), 'hyundai_creta': (14,34),
    'dodge_challenger': (15,40), 'nissan_skyline_r34': (14,37),
    'lamborghini_aventador': (17,38),
}


# Inclusive source layer and rear-row ranges of each red lens.
LENSES = {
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
        sheet = pygame.image.load(attrs['path']).convert_alpha()
        height = sheet.get_height() // attrs['number_layers']
        layers, lit = [], []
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
                sw,sh = layer.get_size()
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
                        sy = (2*y+1)*sh//(2*h)
                        color = layer.get_at((sx,sy))
                        centered.set_at((x,y),color)
                        r,g,b,_ = color
                        if (low <= len(layers) <= high and near <= sy <= far
                                and r > 100 and g < 110 and r > 1.8*g and r > 1.6*b):
                            color = (255,148,125) if r >= 230 else (255,38,45)
                        lamps.set_at((x,y),color)
                layer = centered
                lit.append(lamps)
            layers.append(layer)
        footprint = pygame.transform.flip(layers[attrs['mask_layer']], True, True)
        footprint = pygame.transform.scale_by(footprint, scale)
        self.stacked_sprite_cache[name] = {
            'rotated_sprites': Views(self.pool, partial(stack, layers, scale if name in CARS_ATTRIBUTES else 1),
                                     2 if name not in CARS_ATTRIBUTES else 1),
            'footprint': footprint,
        }

        if lit:
            self.stacked_sprite_cache[name]['braking'] = Views(self.pool, partial(stack,lit,scale))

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
