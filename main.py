from scripts.base_function import start_music
from scripts.game.cache import Cache
from scripts.gui.screensaver import start_screen
from scripts.gui.main_menu import main_menu


def main():
    import pygame
    from scripts.preferences import settings, volume
    if settings['fullscreen']:
        pygame.display.set_mode((1200,720),pygame.FULLSCREEN|pygame.SCALED)
    start_music()
    volume()
    cache = Cache()
    if start_screen():
        main_menu(cache, 'ford_f-150')


if __name__ == '__main__':
    main()
