import pygame
import sys
import os
from scripts.button import Button


pygame.init()
size = width, height = 800, 600
screen = pygame.display.set_mode(size)
FPS = 60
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


BACKGROUND = pygame.transform.scale(load_image('BACKGROUND_MENU.png'), (width, height))


def load_font(name):
    fullname = os.path.join('data', 'fonts', name)
    if not os.path.isfile(fullname):
        print(f'Файл {fullname} не найден')
        sys.exit()

    return fullname


def play():
    pass


def options():
    pass


def need_font(size):
    return pygame.font.Font(load_font('Gameplay.ttf'), size)


def main_menu():
    font = pygame.font.Font(load_font('Gameplay.ttf'), 33)
    while True:
        screen.blit(BACKGROUND, (0, 0))

        MENU_LABEL = need_font(38).render("Speed Racer", True, pygame.Color('#ffff66'))
        MENU_RECT = MENU_LABEL.get_rect(center=(MENU_LABEL.get_width() // 2 + 10,
                                                height // 2))

        PLAY_BUTTON = Button(MENU_LABEL.get_size(),
                             None,
                             (MENU_LABEL.get_width() // 2, height // 2 + MENU_RECT.h + 20),
                             'Играть',
                             need_font(33),
                             pygame.Color('#e6e6fa'),
                             pygame.Color('white'))
        OPTIONS_BUTTON = Button(MENU_LABEL.get_size(),
                                None,
                                (MENU_LABEL.get_width() // 2,
                                 height // 2 + 2 * MENU_LABEL.get_height() + 40),
                                'Настройки',
                                need_font(33),
                                pygame.Color('#e6e6fa'),
                                pygame.Color('white'))
        QUIT_BUTTON = Button(MENU_LABEL.get_size(),
                             None,
                             (MENU_LABEL.get_width() // 2,
                              height // 2 + 3 * MENU_LABEL.get_height() +
                              OPTIONS_BUTTON.rect.h + 20),
                             'Выход',
                             need_font(33),
                             pygame.Color('#e6e6fa'),
                             pygame.Color('white'))

        screen.blit(MENU_LABEL, MENU_RECT)

        for button in [PLAY_BUTTON, OPTIONS_BUTTON, QUIT_BUTTON]:
            button.hover()
            button.update(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if PLAY_BUTTON.click():
                    play()
                if OPTIONS_BUTTON.click():
                    options()
                if QUIT_BUTTON.click():
                    pygame.quit()
                    sys.exit()

        pygame.display.update()
