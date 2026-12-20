import os

# Request physical pixels before the first SDL window is created.
os.environ.setdefault('SDL_WINDOWS_DPI_AWARENESS', 'permonitorv2')

from scripts.base_function import start_music
from scripts.game.cache import Cache
from scripts.preferences import settings
from scripts.settings import CARS_ATTRIBUTES
from scripts.gui.screensaver import start_screen
from scripts.gui.main_menu import main_menu


def main():
    start_music()
    cache = Cache()
    if start_screen():
        car = settings['car']
        main_menu(cache, car if car in CARS_ATTRIBUTES else 'ford_f-150')


if __name__ == '__main__':
    main()
