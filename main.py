from scripts.gui.screensaver import start_screen
from scripts.gui.main_menu import main_menu
from scripts.game.cache import Cache


if __name__ == '__main__':
    cache = Cache()
    if start_screen():
        main_menu(cache, 'lamborghini_aventador')
