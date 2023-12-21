from scripts.settings import *


class Cache:
    def __init__(self):
        self.stacked_sprite_cache = {}
        self.viewing_angle = 360 // NUMBER_ANGLES
        self.get_stacked_sprite_cache()

    def get_stacked_sprite_cache(self):
        for object_name in STACKED_SPRITE_ATTRIBUTES:
            self.stacked_sprite_cache[object_name] = {
                'rotated_sprites': {},
            }
            attrs = STACKED_SPRITE_ATTRIBUTES[object_name]
            layer_array = self.get_layer_array(attrs)
            self.run_prerender(object_name, layer_array, attrs)

    def run_prerender(self, object_name, layer_array, attrs):
        for angle in range(NUMBER_ANGLES):
            surface = pygame.Surface(layer_array[0].get_size())
            surface = pygame.transform.rotate(surface, angle * self.viewing_angle)
            sprite_surface = pygame.Surface([surface.get_width(), surface.get_height()
                                             + attrs['number_layers'] * attrs['scale']])
            sprite_surface.fill(pygame.Color('khaki'))
            sprite_surface.set_colorkey(pygame.Color('khaki'))
            for i, layer in enumerate(layer_array):
                layer = pygame.transform.rotate(layer, angle * self.viewing_angle)
                for j in range(attrs['scale'] // 2):
                    sprite_surface.blit(layer, (0, i * attrs['scale'] + j * 2))

            image = pygame.transform.flip(sprite_surface, True, True)
            self.stacked_sprite_cache[object_name]['rotated_sprites'][angle] = image

    def get_layer_array(self, attrs):
        sprite_sheet = pygame.image.load(attrs['path']).convert_alpha()
        sprite_sheet = pygame.transform.scale(sprite_sheet,
                                              vec2(sprite_sheet.get_size()) * attrs['scale'])
        sheet_width = sprite_sheet.get_width()
        sheet_height = sprite_sheet.get_height()
        sprite_height = sheet_height // attrs['number_layers']
        sheet_height = sprite_height * attrs['number_layers']
        layer_array = []
        for y in range(0, sheet_height, sprite_height):
            sprite = sprite_sheet.subsurface((0, y, sheet_width, sprite_height))
            layer_array.append(sprite)
        return layer_array[::-1]