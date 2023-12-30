import sys

from scripts.settings import *
from scripts.cache import Cache
from scripts.player import Player
from scripts.scene import Scene
from scripts.camera import Camera


# Класс приложения
class App:
    def __init__(self):
        # Инициализация библиотеки pygame
        pygame.init()
        # Экран
        self.screen = pygame.display.set_mode(WINDOW_SIZE * 2)
        # Поверхность окна
        self.window = pygame.Surface(WINDOW_SIZE)
        # Часы
        self.clock = pygame.time.Clock()
        # Время, прошедшее с начала запуска
        self.time = 0
        # Время, прошедшее с прошлой работы цикла
        self.delta_time = 0.01
        # Экземпляр класса кеширования
        self.cache = Cache()
        # Основная группа спрайтов
        self.main_group = pygame.sprite.LayeredUpdates()
        # Группа тайлов карты
        self.tile_group = pygame.sprite.Group()
        # Группа спрайтов для столкновений
        self.collision_group = pygame.sprite.Group()
        # Камера
        self.camera = Camera()
        # Игрок
        self.player = Player(self, 'lamborghini_aventador')
        self.background = None
        # Экземпляр класса карты
        self.scene = Scene(self, 'green_forest')

    # Завершение работы
    def terminate(self):
        pygame.quit()
        sys.exit()

    # Просмотр всех событий
    def check_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.terminate()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.terminate()

    # Получение времени, прошедшего с начала запуска
    def get_time(self):
        self.time = pygame.time.get_ticks() * 0.001

    # Изменение объектов
    def update(self):
        pygame.display.set_caption(f'{self.clock.get_fps(): .1f}')
        self.main_group.update()
        self.tile_group.update()
        self.delta_time = self.clock.tick()

    # Рисование объектов
    def draw(self):
        # Заполняем фоновым цветом
        self.window.fill(self.background)
        # Рисуем тайлы
        self.tile_group.draw(self.window)
        # Рисуем объекты
        self.main_group.draw(self.window)
        # Увеличиваем поверхность
        large_window = pygame.transform.scale(self.window, (WINDOW_SIZE) * 2)
        # Переносим поверхность
        self.screen.blit(large_window, (0, 0))
        pygame.display.flip()

    # Основной цикл
    def run(self):
        while True:
            self.check_events()
            self.get_time()
            self.update()
            self.draw()
