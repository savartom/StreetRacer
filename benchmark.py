"""Headless cold start and 360-frame camera sweep. Run from repository root."""
import os, time, sys, statistics
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
start=time.perf_counter()
import main
import pygame
from scripts.game.application import App

class Stub:
    def get_id(self): return 0
    def set_app(self, app): self.app=app
    def update(self, player): pass
    def exit_the_game(self): pass
    def finish(self): pass
cache=main.Cache()
print('cache seconds',time.perf_counter()-start)
pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_SPACE))
assert main.start_screen()
app=App(Stub(),cache,'ford_f-150',False,100)
samples=[]
for i in range(360):
    t=time.perf_counter()
    pygame.event.pump()
    app.player.camera_angle=i*0.017453293
    if hasattr(app,'render'): app.render()
    else:
        app.update()
        app.draw()
    samples.append((time.perf_counter()-t)*1000)
print('frame ms median/p95',statistics.median(samples),sorted(samples)[341])
if sys.platform=='win32':
    import ctypes
    counters=(ctypes.c_size_t*12)()
    ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.windll.kernel32.GetCurrentProcess(),ctypes.byref(counters),ctypes.sizeof(counters))
    print('peak MiB',counters[1]/1048576)
