import pygame
import os
import sys
import socket

# Инициализируем pygame
pygame.init()


# Функция для загрузки изображений.
def load_image(name, colorkey=None):
    # fullname = os.path.join('..', '..', 'data', 'images', 'gui', name)
    fullname = os.path.join('data', 'images', 'gui', name)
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


# Функция для загрузки шрифтов.
def load_font(name):
    fullname = os.path.join('data', 'fonts', name)
    # fullname = os.path.join('..', '..', 'data', 'fonts', name)
    if not os.path.isfile(fullname):
        print(f'Файл {fullname} не найден')
        sys.exit()
    return fullname


# Функция для получения локального ip
def get_local_ip():
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    return local_ip


# Функция для возврата нужного размера шрифта.
def need_font(size):
    return pygame.font.Font(load_font('Gameplay.ttf'), size)
