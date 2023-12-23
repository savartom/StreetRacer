from scripts.settings import *


# Базовый класс сущностей
class BaseEntity(pygame.sprite.Sprite):
    def __init__(self, app, name):
        # Приложение
        self.app = app
        # Имя спрайта
        self.name = name
        # Основная группа спрайтов
        self.group = app.main_group
        super().__init__(self.group)
        # Атрибуты
        self.attrs = ENTITY_SPRITE_ATTRIBUTES[name]
        # Словарь словарь сущностей
        entity_cache = self.app.cache.entity_sprite_cache
        # Изображения
        self.images = entity_cache[name]['images']
        # Текущее изображение
        self.image = self.images[0]
        # Размеры спрайта
        self.rect = self.image.get_rect()
        # Номера изображения для анимации
        self.frame_index = 0

    # Анимация
    def animate(self):
        # Если нужны изменить изображение
        if self.app.anim_trigger:
            # Переходим к следущему кадру
            self.frame_index = (self.frame_index + 1) % len(self.images)
            # Изменяем изображение
            self.image = self.images[self.frame_index]

    # Изменение спрайта
    def update(self):
        self.animate()
