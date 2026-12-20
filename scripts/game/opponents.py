"""One replay per car. Overall standings are derived from those same files."""
from scripts.game.course import SPRINTS
import json
from pathlib import Path
from scripts.game.stacked_sprite import StackedSprite
from scripts.settings import CARS_ATTRIBUTES

SAVE = Path('data/local')


def replay_key(track):
    return {'winter':'winter_v2','haruna':'haruna_downhill'}.get(track,track)


def records(track, folder=SAVE):
    table = {}
    paths = list(folder.glob(replay_key(track) + '-*.json'))
    if track == 'circuit':
        paths.append(folder / 'ring-v1.json')
    for path in paths:
        try:
            data = json.loads(path.read_text())
            name, frames = data['car'], data['frames']
            if name in CARS_ATTRIBUTES and frames and all(
                    len(f) == 3 and all(isinstance(n, (float, int)) and abs(n) < 1e6 for n in f)
                    for f in frames):
                if name not in table or len(table[name]) > len(frames):
                    table[name] = frames
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return dict(sorted(table.items(), key=lambda item: len(item[1])))


def stamp(frames):
    t = round((len(frames)-1)*100/120)
    return f'{t//6000}:{t//100%60:02}.{t%100:02}'


class Ghost:
    def __init__(self, app, folder=SAVE):
        name = app.player.name
        self.sprint = app.map_name in SPRINTS
        self.path = folder / f'{replay_key(app.map_name)}-{name}.json'
        table = records(app.map_name, folder)
        self.personal = table.get(name, [])
        self.leader = next(iter(table.values()), [])
        target = next(iter(table), name) if app.mode == 'overall' else name
        self.best = table.get(target, [])
        self.cursor = 0
        self.frames = []
        self.record = ''
        self.car = None
        if self.best:
            self.car = StackedSprite(app, target, (0, 0))
            self.car.ghost = True
            self.car.pos = app.player.pos.copy()
            self.car.rot = 180

    @property
    def playing(self):
        return self.cursor < len(self.best)

    def playback(self):
        i = self.cursor
        self.cursor += 1
        if i < len(self.best):
            x, y, self.car.rot = self.best[i]
            self.car.pos.update(x, y)
        elif self.car:
            self.car.kill()

    def step(self, app, dt):
        self.playback()
        p = app.player
        self.frames.append([round(p.pos.x, 2), round(p.pos.y, 2), round(p.rot % 360, 2)])
        if app.number_of_laps > 1:
            self.record = stamp(self.frames)
            if not self.personal or len(self.frames) < len(self.personal):
                self.path.parent.mkdir(exist_ok=True, parents=True)
                tmp = self.path.with_suffix('.tmp')
                tmp.write_text(json.dumps(dict(car=p.name, frames=self.frames)))
                tmp.replace(self.path)
                title = 'Рекорд трассы' if not self.leader or len(self.frames) < len(self.leader) else 'Рекорд авто'
                self.record = title + '  ' + self.record

    def status(self, app):
        return self.record or ('Тень  ' + stamp(self.best) if self.best else ('Запись спринта' if self.sprint else 'Запись первого круга'))
