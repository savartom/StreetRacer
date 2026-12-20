import json
from pathlib import Path
import pygame as pg

PATH = Path('data/local/preferences.json')
settings = dict(music=40,engine=55,effects=65,camera=70,fps=False,cap=120,detail=True,
                car='ford_f-150',weather=0,paint=0,driver='Игрок',brake=pg.K_SPACE,fullscreen=False)
try:
    saved=json.loads(PATH.read_text())
    settings.update({k:v for k,v in saved.items() if k in settings and type(v)==type(settings[k])})
except (OSError,ValueError,AttributeError):
    pass


WEATHER = ('День','Ночь','Дождь','Ночной дождь','Туман','Ночной туман')
settings['weather'] %= len(WEATHER)


def save():
    PATH.parent.mkdir(parents=True,exist_ok=True)
    PATH.write_text(json.dumps(settings))


def volume():
    if pg.mixer.get_init():
        # SDL_mixer quantizes gain in steps of 1/128.
        level = max(0, min(settings['music'], 100)) / 100
        gain = (level + 9 * level**2) / 10
        pg.mixer.music.set_volume(max(1/128, gain) if level else 0)
