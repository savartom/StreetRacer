import sys
from scripts.settings import *
from scripts.stacked_sprite import StackedSprite
from scripts.cache import Cache
from scripts.player import Player


class App:
    def __init__(self):
        self.screen = pygame.display.set_mode(WINDOW_SIZE)  # Экран
        self.clock = pygame.time.Clock()  # Часы
        self.time = 0  # Время, прошедшее с начала запуска
        self.delta_time = 0.01  # Время, прошедшее с прошлой работы цикла
        self.cache = Cache()
        self.main_group = pygame.sprite.Group()
        self.player = Player(self)
        StackedSprite(self, name='grass', pos=(-CENTER_WIDTH // 2, 0))
        StackedSprite(self, name='first_car', pos=(-CENTER_WIDTH // 2, 0), rot=30)
        StackedSprite(self, name='road', pos=(CENTER_WIDTH // 2, 0))
        StackedSprite(self, name='second_car', pos=(CENTER_WIDTH // 2, 0), rot=90)

    def terminate(self):
        pygame.quit()
        sys.exit()

    def check_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.terminate()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.terminate()

    def get_time(self):
        self.time = pygame.time.get_ticks() * 0.001

    def update(self):
        pygame.display.set_caption(f'{self.clock.get_fps(): .1f}')
        self.main_group.update()
        self.delta_time = self.clock.tick()

    def draw(self):
        self.screen.fill(BG_COLOR)
        self.main_group.draw(self.screen)
        pygame.display.flip()

    def run(self):
        while True:
            self.check_events()
            self.get_time()
            self.update()
            self.draw()


if __name__ == '__main__':
    app = App()
    app.run()
