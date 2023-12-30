import pygame
import sys
import os
from scripts.button import Button
from scripts.application import App
from scripts.arrows import Arrow
from scripts.settings import CARS_ATTRIBUTES
from scripts.demo_application import DemoApp


pygame.init()
size = width, height = 800, 600
screen = pygame.display.set_mode(size)
FPS = 100
start_fon = pygame.sprite.Group()


def load_image(name, colorkey=None):
    fullname = os.path.join('data', 'images', name)
    if not os.path.isfile(fullname):
        print(f'Файл с изображением {fullname} не найден')
        sys.exit()
    image = pygame.image.load(fullname)
    if colorkey is not None:
        image = image.convert()
        if colorkey == -1:
            colorkey = image.get_it((0, 0))
        image.set_colorkey(colorkey)
    else:
        image = image.convert_alpha()

    return image


def load_font(name):
    fullname = os.path.join('data', 'fonts', name)
    if not os.path.isfile(fullname):
        print(f'Файл {fullname} не найден')
        sys.exit()

    return fullname


def play(cache, name_car):
    app = App(cache, name_car)
    while not app.run():
        ...
    main_menu(cache, name_car)


def options():
    pass


def need_font(size):
    return pygame.font.Font(load_font('Gameplay.ttf'), size)


def main_menu(cache, name_car):
    size = width, height = 800, 600
    pygame.display.set_mode(size)
    LEFT = pygame.transform.scale(load_image('LEFT.png'), (70, 70))
    RIGHT = pygame.transform.scale(load_image('RIGHT.png'), (70, 70))
    LEFT_HOVER = pygame.transform.scale(load_image('LEFT_HOVER.png'), (70, 70))
    RIGHT_HOVER = pygame.transform.scale(load_image('RIGHT_HOVER.png'), (70, 70))
    BACKGROUND = pygame.transform.scale(load_image('BACKGROUND_MENU.png'), (width, height))
    NAME_CARS = list(CARS_ATTRIBUTES.keys())
    CURRENT_CAR = NAME_CARS.index(name_car)
    DEMONSTRATION_SURFACE = pygame.Surface((200, 200))
    coor_x = width - 1.5 * LEFT.get_width() - DEMONSTRATION_SURFACE.get_width() // 2
    coor_y = height // 2
    d_height = DEMONSTRATION_SURFACE.get_height()
    d_width = DEMONSTRATION_SURFACE.get_width()
    DEMONSTRATION_RECT = DEMONSTRATION_SURFACE.get_rect(center=(coor_x, coor_y))
    demo_app = DemoApp(DEMONSTRATION_SURFACE, cache, NAME_CARS[CURRENT_CAR])
    while True:
        screen.blit(BACKGROUND, (0, 0))

        MENU_LABEL = need_font(38).render("Speed Racer", True, pygame.Color('#ffff66'))
        CAR_LABEl = need_font(26).render("Ваш автомобиль", True,
                                         pygame.Color('#ffffff'))
        CAR_RECT = CAR_LABEl.get_rect(center=(coor_x,
                                              coor_y - d_height // 2 - CAR_LABEl.get_height() // 2))
        MENU_RECT = MENU_LABEL.get_rect(center=(MENU_LABEL.get_width() // 2 + 10,
                                                height // 2))
        PLAY_BUTTON = Button(None,
                             (MENU_LABEL.get_width() // 2, height // 2 + MENU_RECT.h + 20),
                             'Играть',
                             need_font(33),
                             pygame.Color('#e6e6fa'),
                             pygame.Color('white'))
        OPTIONS_BUTTON = Button(None,
                                (MENU_LABEL.get_width() // 2,
                                 height // 2 + 2 * MENU_LABEL.get_height() + 40),
                                'Настройки',
                                need_font(33),
                                pygame.Color('#e6e6fa'),
                                pygame.Color('white'))
        QUIT_BUTTON = Button(None,
                             (MENU_LABEL.get_width() // 2,
                              height // 2 + 3 * MENU_LABEL.get_height() +
                              OPTIONS_BUTTON.rect.h + 20),
                             'Выход',
                             need_font(33),
                             pygame.Color('#e6e6fa'),
                             pygame.Color('white'))
        LEFT_BUTTON = Arrow((width - 2 * LEFT.get_width() - d_width, height // 2),
                            LEFT, LEFT_HOVER)
        RIGHT_BUTTON = Arrow((width - LEFT.get_width(), height // 2),
                             RIGHT, RIGHT_HOVER)
        arrows = [LEFT_BUTTON, RIGHT_BUTTON]
        buttons = [PLAY_BUTTON, QUIT_BUTTON, OPTIONS_BUTTON]
        screen.blit(MENU_LABEL, MENU_RECT)
        screen.blit(DEMONSTRATION_SURFACE, DEMONSTRATION_RECT)
        screen.blit(CAR_LABEl, CAR_RECT)
        # demo_app.run()
        for button in buttons:
            button.hover()
            button.update(screen)
        for button in arrows:
            button.hover()
            button.update(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if PLAY_BUTTON.click():
                    play(cache, NAME_CARS[CURRENT_CAR])
                    return
                if OPTIONS_BUTTON.click():
                    options()
                if LEFT_BUTTON.click():
                    CURRENT_CAR = (CURRENT_CAR - 1) % len(NAME_CARS)
                    demo_app = DemoApp(DEMONSTRATION_SURFACE, cache, NAME_CARS[CURRENT_CAR])
                if RIGHT_BUTTON.click():
                    CURRENT_CAR = (CURRENT_CAR + 1) % len(NAME_CARS)
                    demo_app = DemoApp(DEMONSTRATION_SURFACE, cache, NAME_CARS[CURRENT_CAR])
                if QUIT_BUTTON.click():
                    pygame.quit()
                    sys.exit()

        pygame.display.flip()
