"""Stable logical canvas, including while Windows changes display modes."""
import pygame as pg

from scripts.preferences import settings, save
from scripts.settings import WINDOW_SIZE

SIZE = tuple(int(v * 2) for v in WINDOW_SIZE)
screen = pg.Surface(SIZE, depth=32)
viewport = screen.get_rect()


def set_mode(full):
    global viewport
    try:
        display = pg.display.set_mode((0, 0) if full else SIZE, pg.FULLSCREEN if full else 0)
        if full and not display.get_flags() & pg.FULLSCREEN:
            raise pg.error("Fullscreen unavailable")
    except pg.error:
        if not full:
            raise
        display = pg.display.set_mode(SIZE)
        full = False
        settings['fullscreen'] = False
        save()
    settings['fullscreen'] = full
    viewport = screen.get_rect().fit(display.get_rect())
    display.fill('black')


def initialize():
    if pg.display.get_surface() is None:
        set_mode(settings['fullscreen'])


def present():
    display = pg.display.get_surface()
    if viewport.size == SIZE:
        display.blit(screen, viewport)
    else:
        pg.transform.scale(screen, viewport.size, display.subsurface(viewport))
    pg.display.flip()


def logical(pos):
    return tuple((pos[i] - viewport[i]) * SIZE[i] // viewport.size[i] for i in range(2))


def mouse_pos():
    return logical(pg.mouse.get_pos())


def events():
    batch = pg.event.get()
    for event in batch:
        if event.type in (pg.MOUSEBUTTONDOWN, pg.MOUSEBUTTONUP, pg.MOUSEMOTION):
            event.pos = logical(event.pos)
    return batch
