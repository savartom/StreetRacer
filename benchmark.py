"""Reproducible, uncapped SDL dummy benchmark. Run from the repository root."""
import argparse
import ctypes
import gc
import math
import os
import statistics
import sys
import time
from collections import defaultdict

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
clock = time.perf_counter
ROUTES = ('pass','winter','haruna','iroha','winter_up','haruna_up','iroha_up')


def memory():
    if sys.platform != 'win32':
        return 'n/a'
    counters = (ctypes.c_size_t * 10)()
    if not ctypes.windll.psapi.GetProcessMemoryInfo(
            ctypes.c_void_p(-1), ctypes.byref(counters), ctypes.sizeof(counters)):
        return 'n/a'
    return '/'.join(str(round(counters[i]/1048576)) for i in (2,1))


def measure(cache, route, frames, full, scratch):
    import pygame as pg
    from scripts.game.application import App
    start = clock()
    app = App(cache, 'toyota_ae86', False, route+':solo')
    # Never publish a synthetic lap to the driver's standings.
    app.opponent.path = scratch / 'benchmark.json'
    app.render()
    print(f'{route} first frame {clock()-start:.3f}s',flush=True)
    app.state = 'running'
    app.ticks = 1200
    path = list(app.scene.course.samples())
    keys = defaultdict(int)
    for tilt in (70,100):
        app.renderer.projection.set(tilt)
        for weather in (range(6) if full else (0,3)):
            app.weather = weather
            samples = []
            for j in range(frames):
                # Eight stretches along the centreline, including changes of heading.
                section, step = divmod(j, max(1,frames//8))
                i = min(len(path)-2, int((section%8+.25)*len(path)/8)+step)
                car = app.player
                car.pos = path[i].copy()
                tangent = path[i+1]-path[i]
                car.heading = math.atan2(tangent.x,-tangent.y)
                car.camera_angle = -car.heading
                car.velocity = tangent.normalize()*450
                t = clock()
                pg.event.pump()
                app.advance(1/120,keys)
                app.render()
                samples.append(1000*(clock()-t))
            p95 = sorted(samples)[math.ceil(.95*frames)-1]
            print(f'{route:10} {tilt:3} {weather} {statistics.median(samples):6.2f} '
                  f'{p95:6.2f} {1000/statistics.mean(samples):6.1f} {memory()}',flush=True)
    app.renderer.texture = None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--frames',type=int,default=80)
    parser.add_argument('--full',action='store_true',help='Include reverse routes and all weather')
    parser.add_argument('--repeat',type=int,default=1)
    parser.add_argument('--routes',nargs='+',choices=ROUTES)
    parser.add_argument('--python',action='store_true',help='Disable the optional native renderer')
    args = parser.parse_args()
    if args.frames < 8 or args.repeat < 1:
        parser.error('Use at least eight frames and one pass')
    if args.python:
        os.environ['STREETRACER_PYTHON'] = '1'
    start = clock()
    from scripts.game.accelerator import road
    from scripts.preferences import settings
    settings.update(fullscreen=False,detail=True,paint=0,weather=0)
    import main as game
    cache = game.Cache()
    game.start_music()
    import pygame as pg
    print(f'canvas {pg.display.get_surface().get_size()}')
    print(f'init {clock()-start:.3f}s native={bool(road)}')
    print('route tilt weather median_ms p95_ms mean_fps working/peak_MiB')
    from tempfile import TemporaryDirectory
    from pathlib import Path
    with TemporaryDirectory() as folder:
        for _ in range(args.repeat):
            for route in args.routes or (ROUTES if args.full else ROUTES[:4]):
                measure(cache,route,args.frames,args.full,Path(folder))
                gc.collect()
                print(f'after GC {memory()} cache {cache.pool.used/1048576:.1f} MiB',flush=True)


if __name__ == '__main__':
    main()
