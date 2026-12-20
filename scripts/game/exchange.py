"""Portable time trials. Imported runs never enter the personal standings."""
import json
from pathlib import Path
from uuid import uuid4
from scripts.game.course import ROUTES
from scripts.game.opponents import SAVE, replay_key, valid
from scripts.settings import CARS_ATTRIBUTES
from scripts.preferences import WEATHER

TRACKS = ('pass','winter','haruna','iroha','winter_up','haruna_up','iroha_up')
OUT = SAVE/'exports'
INBOX = SAVE/'guests'


def run(track, car, frames, driver='Игрок', weather=0):
    return dict(version=1, track=track, weather=weather, layout=replay_key(track,weather), driver=driver,
                car=car, frames=frames)


def load(path, local=None):
    if path.stat().st_size>24_000_000:
        raise ValueError
    data=json.loads(path.read_text(encoding='utf8'))
    if not isinstance(data,dict):
        raise ValueError
    car,frames=data.get('car'),data.get('frames')
    if not isinstance(car,str) or car not in CARS_ATTRIBUTES or not valid(frames):
        raise ValueError
    weather=data.get('weather',0)
    if type(weather)!=int or not 0<=weather<len(WEATHER):
        raise ValueError
    if local:
        return run(local,car,frames,weather=weather)
    track=data.get('track')
    driver=data.get('driver')
    if (track not in TRACKS or data.get('version')!=1 or data.get('layout')!=replay_key(track,weather)
            or not isinstance(driver,str) or not driver.isprintable() or not 1<=len(driver)<=14):
        raise ValueError
    w,h=ROUTES[track].dimensions
    if any(not (0<=f[0]<w and 0<=f[1]<h and 0<=f[2]<=360) for f in frames):
        raise ValueError
    return run(track,car,frames,driver,weather)


def store(data,folder):
    folder.mkdir(parents=True,exist_ok=True)
    path=folder/f"{data['track']}-{data['car']}-{uuid4().hex[:8]}.srghost"
    path.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    return path


def catalog():
    rows=[]
    for track in TRACKS:
        for weather in range(len(WEATHER)):
            for path in SAVE.glob(replay_key(track,weather)+'-*.json'):
                rows.append((path,track))
    rows.extend((path,None) for path in INBOX.glob('*.srghost'))
    for path,local in rows:
        try:
            data=load(path,local)
            yield (data['track'],len(data['frames']),data['car'],data['driver'],path,local,data['weather'])
        except (ValueError,OSError,RecursionError):
            continue
