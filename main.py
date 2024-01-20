from scripts.gui.screensaver import start_screen
from scripts.gui.main_menu import main_menu
from scripts.game.cache import Cache
import json
from scripts.gui.authorization import authorization


if __name__ == '__main__':
    cache = Cache()
    list_players = {'name': []}
    with open('player.json', 'w') as file:
        json.dump(list_players, file, ensure_ascii=True)
    if start_screen():
        if authorization():
            main_menu(cache, 'nissan_skyline_r34')
