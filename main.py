from scripts.base_function import start_music
from scripts.game.cache import Cache
from scripts.gui.screensaver import start_screen
from scripts.gui.main_menu import main_menu
from scripts.gui.authorization import authorization


def main():
    start_music()
    cache = Cache()
    if start_screen() and authorization():
        main_menu(cache, 'ford_f-150')


if __name__ == '__main__':
    main()
