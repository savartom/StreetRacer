import os

# Request physical pixels before the first SDL window is created.
os.environ.setdefault('SDL_WINDOWS_DPI_AWARENESS', 'permonitorv2')

from scripts.base_function import start_music
from scripts.game.cache import Cache
from scripts.gui.screensaver import start_screen
from scripts.gui.main_menu import main_menu


def main():
    start_music()
    cache = Cache()
    if start_screen():
        main_menu(cache, 'ford_f-150')


if __name__ == '__main__':
    main()
