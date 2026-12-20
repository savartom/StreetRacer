"""One replay per car. Overall standings are derived from those same files."""
from scripts.game.course import SPRINTS
import json
from pathlib import Path
from functools import lru_cache
from scripts.game.stacked_sprite import StackedSprite
from scripts.settings import CARS_ATTRIBUTES, TILE_SIZE, vec2

SAVE = Path('data/local')


def replay_key(track, weather=0):
    base = {'winter':'winter_v2','haruna':'haruna_downhill'}.get(track,track)
    return base + ('','_night','_rain','_storm','_fog','_nightfog')[weather]


def valid(frames):
    return isinstance(frames,list) and 0<len(frames)<=432000 and all(
        isinstance(f,list) and len(f) in (3,4) and
        all(type(n) in (float,int) and abs(n)<1e6 for n in f[:3]) and
        (len(f)==3 or type(f[3]) is bool) for f in frames)


def checkpoints(app, frames):
    # Reconstruct the same sequential gate crossings as Player.check_lap.
    gates = app.scene.attr['checkpoints']
    times = []
    i = 0
    for gate in gates:
        x,y = vec2(gate)*TILE_SIZE
        while i<len(frames):
            f = frames[i]
            i += 1
            if (f[0]-x)**2+(f[1]-y)**2 < (TILE_SIZE*.8)**2:
                times.append(i-1)
                break
        else:
            break
    return times


@lru_cache(maxsize=6)
def _read_record(path, modified, size):
    # Records are atomically replaced. Keep only a small number of recent runs.
    data = json.loads(path.read_text())
    name, frames = data['car'], data['frames']
    if name in CARS_ATTRIBUTES and valid(frames):
        return name, frames
    raise ValueError('Invalid local run')


def records(track, folder=SAVE, weather=0):
    table = {}
    paths = list(folder.glob(replay_key(track,weather) + '-*.json'))
    if track == 'circuit':
        paths.append(folder / 'ring-v1.json')
    for path in paths:
        try:
            info = path.stat()
            name, frames = _read_record(path, info.st_mtime_ns, info.st_size)
            if name not in table or len(table[name]) > len(frames):
                table[name] = frames
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return dict(sorted(table.items(), key=lambda item: len(item[1])))


def stamp(frames):
    t = round((len(frames)-1)*100/120)
    return f'{t//6000}:{t//100%60:02}.{t%100:02}'


def sector_cuts(count):
    return [round(count*k/4)-1 for k in (1,2,3)]


class Ghost:
    def __init__(self, app, folder=SAVE, rival=None):
        name = app.player.name
        self.sprint = app.map_name in SPRINTS
        self.path = folder / f'{replay_key(app.map_name,app.weather)}-{name}.json'
        table = records(app.map_name, folder,app.weather)
        self.personal = table.get(name, [])
        self.leader = next(iter(table.values()), [])
        target = next(iter(table), name) if app.mode == 'overall' else name
        self.best = [] if app.mode=='solo' else table.get(target, [])
        if rival:
            target,self.best = rival['car'],rival['frames']
        self.rival_name = rival['driver'] if rival else ''
        self.gates = [vec2(g)*TILE_SIZE for g in app.scene.attr['checkpoints']]
        self.reference = checkpoints(app,self.best) if self.best else []
        # Sparse spatial index for live comparison between successive checkpoints.
        self.trace = {}
        for tick in range(0,len(self.best),6):
            x,y = self.best[tick][:2]
            self.trace.setdefault((int(x//96),int(y//96)),[]).append(tick)
        self.delta = None
        self.crossings = []
        self.cuts = sector_cuts(len(self.gates))
        self.peak = self.drift_ticks = 0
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
            f = self.best[i]
            x,y,self.car.rot = f[:3]
            self.car.braking = len(f)>3 and f[3]
            self.car.pos.update(x, y)
        elif self.car:
            self.car.kill()

    def step(self, app, dt):
        self.playback()
        p = app.player
        gate = len(self.crossings)
        if gate<len(self.gates) and p.pos.distance_to(self.gates[gate])<TILE_SIZE*.8:
            self.crossings.append(len(self.frames))
        if self.best and len(self.frames)%12==0:
            self.update_delta(p.pos)
        self.peak = max(self.peak,app.speed)
        self.drift_ticks += int(abs(p.motion.slip_angle)>10 and app.speed>15)
        self.frames.append([round(p.pos.x,2),round(p.pos.y,2),round(p.rot%360,2),
                            bool(getattr(p,'braking',False))])
        if app.number_of_laps > 1:
            self.record = stamp(self.frames)
            if not self.personal or len(self.frames) < len(self.personal):
                self.path.parent.mkdir(exist_ok=True, parents=True)
                tmp = self.path.with_suffix('.tmp')
                tmp.write_text(json.dumps(dict(car=p.name, frames=self.frames, weather=app.weather)))
                tmp.replace(self.path)
                title = 'Рекорд трассы' if not self.leader or len(self.frames) < len(self.leader) else 'Рекорд авто'
                self.record = title + '  ' + self.record

    def sectors(self, reference=False):
        gates,frames = (self.reference,self.best) if reference else (self.crossings,self.frames)
        if not frames or any(i<0 or i>=len(gates) for i in self.cuts):
            return []
        marks = [0]+[gates[i] for i in self.cuts]+[len(frames)-1]
        return [b-a for a,b in zip(marks,marks[1:])]

    def update_delta(self,pos):
        n = len(self.crossings)
        if n>len(self.reference):
            return
        lo = self.reference[n-1] if n else 0
        hi = self.reference[n] if n<len(self.reference) else len(self.best)-1
        x,y = int(pos.x//96),int(pos.y//96)
        best = 140**2
        for i in range(x-1,x+2):
            for j in range(y-1,y+2):
                for tick in self.trace.get((i,j),()):
                    if lo<=tick<=hi:
                        a,b=self.best[tick][:2]
                        dist=(a-pos.x)**2+(b-pos.y)**2
                        if dist<best:
                            best=dist
                            self.delta=(len(self.frames)-tick)/120

    def split(self):
        sector = 1+sum(i<len(self.crossings) for i in self.cuts)
        return sector,self.delta

    def status(self, app):
        if self.rival_name and not self.record:
            return self.rival_name+'  '+stamp(self.best)
        return self.record or ('Тень  ' + stamp(self.best) if self.best else ('Запись заезда' if self.sprint else 'Запись первого круга'))
