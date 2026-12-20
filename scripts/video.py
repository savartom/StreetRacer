"""Stable logical canvas, including while Windows changes display modes."""
import pygame as pg
from scripts.game.accelerator import compose

from scripts.preferences import settings, save
from scripts.settings import WINDOW_SIZE

SIZE = tuple(int(v * 2) for v in WINDOW_SIZE)
screen = pg.Surface(SIZE, depth=32)
viewport = screen.get_rect()


def native_display():
    # Keep the desktop video mode and use the monitor containing the game.
    if pg.display.get_driver() != 'windows':
        return pg.display.set_mode((0,0),pg.FULLSCREEN)
    import ctypes as ct
    from ctypes import wintypes as wt
    user = ct.windll.user32
    class MonitorInfo(ct.Structure):
        _fields_ = [('size',wt.DWORD), ('bounds',wt.RECT), ('work',wt.RECT), ('flags',wt.DWORD)]
    user.MonitorFromWindow.restype = wt.HANDLE
    window = pg.display.get_wm_info().get('window',0)
    monitor = user.MonitorFromWindow(wt.HWND(window),2)
    info = MonitorInfo(ct.sizeof(MonitorInfo))
    if not user.GetMonitorInfoW(wt.HANDLE(monitor),ct.byref(info)):
        raise pg.error('Unable to query desktop bounds')
    r = info.bounds
    w,h = r.right-r.left,r.bottom-r.top
    display = pg.display.set_mode((w,h),pg.NOFRAME)
    hwnd = wt.HWND(pg.display.get_wm_info()['window'])
    if not user.SetWindowPos(hwnd,0,r.left,r.top,w,h,0x0040):
        raise pg.error('Unable to place borderless window')
    return display


def set_mode(full):
    global viewport
    try:
        display = native_display() if full else pg.display.set_mode(SIZE)
    except pg.error:
        if not full:
            raise
        display = pg.display.set_mode(SIZE)
        full = False
        settings['fullscreen'] = False
        save()
    if not full and pg.display.get_driver() == 'windows':
        from pygame._sdl2 import Window
        window = Window.from_display_module()
        if min(window.position) <= 0:
            w,h = pg.display.get_desktop_sizes()[0]
            window.position = (max(12,(w-SIZE[0])//2),max(42,(h-SIZE[1])//2))
    settings['fullscreen'] = full
    viewport = screen.get_rect().fit(display.get_rect())
    display.fill('black')


def initialize():
    if pg.display.get_surface() is None:
        set_mode(settings['fullscreen'])


def world_width():
    w,h = pg.display.get_surface().get_size()
    return 2*round(180*w/h)


def present(world=None):
    display = pg.display.get_surface()
    if (world is not None and compose and world.get_height()==360 and
            world.get_pitch()==world.get_width()*4 and display.get_pitch()==display.get_width()*4
            and display.get_bytesize()==4 and display.get_masks()==screen.get_masks()
            and display.get_rect().contains(viewport)):
        compose(world._pixels_address,world.get_width(),screen._pixels_address,
                display._pixels_address,*display.get_size(),*viewport)
        pg.display.flip()
        return
    if world is not None:
        # Project the extra columns of the world instead of stretching the car.
        pg.transform.scale(world, display.get_size(), display)
    elif viewport.size != display.get_size():
        display.fill('#111b2c')
        for y in range(0,display.get_height(),48):
            for x in range(y%96,display.get_width(),96):
                display.fill('#19283e',(x,y,48,48))
    if viewport.size == SIZE:
        display.blit(screen,viewport)
    elif world is None:
        pg.transform.scale(screen,viewport.size,display.subsurface(viewport))
    else:
        display.blit(pg.transform.scale(screen,viewport.size),viewport)
    pg.display.flip()


def logical(pos):
    return tuple((pos[i] - viewport[i]) * SIZE[i] // viewport.size[i] for i in range(2))


def mouse_pos():
    return logical(pg.mouse.get_pos())


def events():
    from scripts.game.music import mix
    mix.update()
    batch = pg.event.get()
    for event in batch:
        if event.type == pg.KEYDOWN and event.key == pg.K_F8:
            mix.next()
        elif event.type == pg.KEYDOWN and event.key == pg.K_F9:
            mix.switch()
        if event.type in (pg.MOUSEBUTTONDOWN, pg.MOUSEBUTTONUP, pg.MOUSEMOTION):
            event.pos = logical(event.pos)
    return batch
