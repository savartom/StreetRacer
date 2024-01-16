from scripts.settings import *
from scripts.game.player import Player
from scripts.game.scene import Scene
from scripts.game.camera import Camera
from scripts.multiplayer.client import Client


# Класс приложения
class App:
    def __init__(self, cache, name_car, fps_counter, sound):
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
        self.cache = cache
        # Основная группа спрайтов
        self.main_group = pygame.sprite.LayeredUpdates()
        # Группа тайлов карты
        self.tile_group = pygame.sprite.Group()
        # Группа спрайтов для столкновений
        self.collision_group = pygame.sprite.Group()
        # Камера
        self.camera = Camera()
        # Игрок
        self.player = Player(self, name_car)
        # Фон карты
        self.background = None
        # Экземпляр класса карты
        self.scene = Scene(self, 'green_forest')
        # Словарь игроков
        self.players = {}
        # Клиент
        self.client = Client(self, (HOST, PORT))
        # Переменная, отвечающая за то, показывать ли фпс или нет.
        self.fps_counter = fps_counter
        # Уровень звука
        self.sound = sound

    # Просмотр всех событий
    def check_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
        return True

    # Получение времени, прошедшего с начала запуска
    def get_time(self):
        self.time = pygame.time.get_ticks() * 0.001

    # Изменение объектов
    def update(self):
        # Показываем ФПС или нет.
        if self.fps_counter:
            pygame.display.set_caption(f'FPS: {self.clock.get_fps(): .1f}')
        else:
            pygame.display.set_caption(f'Speed Racer')
        self.client.update(self.player)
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
        while self.check_events():
            self.get_time()
            self.update()
            self.draw()
        self.client.exit_the_game()
        pygame.display.flip()
        return True
