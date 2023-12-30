from scripts.screensaver import start_screen
from scripts.main_menu import main_menu
from scripts.cache import Cache


if __name__ == '__main__':
    cache = Cache()
    if start_screen():
        main_menu(cache, 'ford_f')
