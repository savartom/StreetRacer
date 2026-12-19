import json
from pathlib import Path
import pygame as pg

PATH = Path('data/local/preferences.json')
settings = dict(music=40,engine=55,effects=65,camera=70,fps=False,cap=120,detail=True,
                paint=0,brake=pg.K_SPACE,fullscreen=False)
try:
    saved=json.loads(PATH.read_text())
    settings.update({k:v for k,v in saved.items() if k in settings and type(v)==type(settings[k])})
except (OSError,ValueError,AttributeError):
    pass


def save():
    PATH.parent.mkdir(parents=True,exist_ok=True)
    PATH.write_text(json.dumps(settings))


def volume():
    if pg.mixer.get_init():
        pg.mixer.music.set_volume(settings['music']/100)
