import sys

from scripts.settings import *
from scripts.cache import Cache
from scripts.player import Player
from scripts.scene import Scene


# Класс приложения
class App:
    def __init__(self):
        # Экран
        self.screen = pygame.display.set_mode(WINDOW_SIZE)
        # Часы
        self.clock = pygame.time.Clock()
        # Время, прошедшее с начала запуска
        self.time = 0
        # Время, прошедшее с прошлой работы цикла
        self.delta_time = 0.01
        # Триггер анимации
        self.anim_trigger = False
        # Событие для анимаций
        self.anim_event = pygame.USEREVENT + 1
        pygame.time.set_timer(self.anim_event, 100)
        # Экземпляр класса кеширования
        self.cache = Cache()
        # Основная группа спрайтов
        self.main_group = pygame.sprite.LayeredUpdates()
        # Игрок
        self.player = Player(self)
        # Экземпляр класса карты
        self.scene = Scene(self)

    # Завершение работы
    def terminate(self):
        pygame.quit()
        sys.exit()

    # Просмотр всех событий
    def check_events(self):
        self.anim_trigger = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.terminate()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.terminate()
            if event.type == self.anim_event:
                self.anim_trigger = True

    # Получение времени, прошедшего с начала запуска
    def get_time(self):
        self.time = pygame.time.get_ticks() * 0.001

    # Изменение объектов
    def update(self):
        pygame.display.set_caption(f'{self.clock.get_fps(): .1f}')
        self.main_group.update()
        self.delta_time = self.clock.tick()

    # Рисование объектов
    def draw(self):
        self.screen.fill(BG_COLOR)
        self.main_group.draw(self.screen)
        pygame.display.flip()

    # Основной цикл
    def run(self):
        while True:
            self.check_events()
            self.get_time()
            self.update()
            self.draw()


if __name__ == '__main__':
    app = App()
    app.run()
