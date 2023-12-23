from scripts.settings import *


# Класс кеширования изображений
class Cache:
    def __init__(self):
        # Словарь изображений для объектов
        self.stacked_sprite_cache = {}
        # Словарь изображений для сущностей
        self.entity_sprite_cache = {}
        # Шаг в градусах между повёрнутыми изображениями
        self.viewing_angle = 360 // NUMBER_ANGLES
        # Толщина обводки
        self.outline_thickness = 5
        # Получение изображений для объектов
        self.get_stacked_sprite_cache()
        # Получение изображений для сущностей
        self.get_entity_sprite_cache()

    # Получение изображений для сущностей
    def get_entity_sprite_cache(self):
        for sprite_name in ENTITY_SPRITE_ATTRIBUTES:
            # Создаём новый словарь словарей
            self.entity_sprite_cache[sprite_name] = {
                'images': None,
            }
            # Атрибуты объекта
            attrs = ENTITY_SPRITE_ATTRIBUTES[sprite_name]
            # Слои анимации
            images = self.get_layer_array(attrs)
            self.entity_sprite_cache[sprite_name]['images'] = images

    # Получение изображений для объектов
    def get_stacked_sprite_cache(self):
        for object_name in STACKED_SPRITE_ATTRIBUTES:
            # Создаём новый словарь словарей
            self.stacked_sprite_cache[object_name] = {
                'rotated_sprites': {},
            }
            # Атрибуты объекта
            attrs = STACKED_SPRITE_ATTRIBUTES[object_name]
            # Слои 3D модели
            layer_array = self.get_layer_array(attrs)
            # Получение повёрнутых изобажений
            self.run_prerender(object_name, layer_array, attrs)

    # Получение слоёв 3D модели
    def get_layer_array(self, attrs):
        # Исходное изображение
        sprite_sheet = pygame.image.load(attrs['path']).convert_alpha()
        # Изменяем размер изображения
        sprite_sheet = pygame.transform.scale(sprite_sheet,
                                              vec2(sprite_sheet.get_size()) * attrs['scale'])
        # Ширина слоя
        sheet_width = sprite_sheet.get_width()
        # Высота слоя
        sheet_height = sprite_sheet.get_height()
        # Высота изображения
        sprite_height = sheet_height // attrs['number_layers']
        # Правильная высота слоя
        sheet_height = sprite_height * attrs['number_layers']
        # Список слоёв
        layer_array = []
        # Перебираем каждый слой
        for y in range(0, sheet_height, sprite_height):
            # Вырезаем изображение
            sprite = sprite_sheet.subsurface((0, y, sheet_width, sprite_height))
            # Добавляем изображение
            layer_array.append(sprite)
        # Возвращаем в обратном порядке (слои идут снизу вверх)
        return layer_array[::-1]

    # Получение повёрнутых изобажений
    def run_prerender(self, object_name, layer_array, attrs):
        outline = attrs.get('outline', True)
        # Перебираем углы
        for angle in range(NUMBER_ANGLES):
            # Создаём повехность для изображение
            surface = pygame.Surface(layer_array[0].get_size())
            # Поворачиваем поверхность
            surface = pygame.transform.rotate(surface, angle * self.viewing_angle)
            # Создаём поверхность, на который поместятся все изображения
            sprite_surface = pygame.Surface([surface.get_width(), surface.get_height()
                                             + attrs['number_layers'] * attrs['scale']])
            # Оптимизация: заполняем ненужным цветом
            sprite_surface.fill(pygame.Color('khaki'))
            # Делаем этот цвет прозрачным
            sprite_surface.set_colorkey(pygame.Color('khaki'))
            # Перебираем все слои
            for i, layer in enumerate(layer_array):
                # Поворачиваем слой
                layer = pygame.transform.rotate(layer, angle * self.viewing_angle)
                # Размещаем несколько раз для придания большой объёмности
                for j in range(attrs['scale'] + 1):
                    sprite_surface.blit(layer, (0, i * attrs['scale'] + j))
            if outline:
                outline_coordinates = pygame.mask.from_surface(sprite_surface).outline()
                pygame.draw.polygon(sprite_surface, 'black',
                                    outline_coordinates, self.outline_thickness)
            # Отражаем изображение
            image = pygame.transform.flip(sprite_surface, True, True)
            # Добавляем в словарь словарей класса
            self.stacked_sprite_cache[object_name]['rotated_sprites'][angle] = image
