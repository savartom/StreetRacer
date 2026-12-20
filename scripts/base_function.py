"""Shared resources used by menus and race overlays."""
from functools import lru_cache
from pathlib import Path

import pygame


def start_music():
    from scripts.game.music import mix
    mix.start()


def load_image(name):
    return pygame.image.load(Path('data/images/gui') / name).convert_alpha()


def load_font(name):
    local = Path('data/local/fonts') / name
    return str(local if local.is_file() else Path('data/fonts/PixelifySans[wght].ttf'))


@lru_cache(maxsize=32)
def need_font(size):
    path = load_font('Minecraft Rus NEW.otf')
    if path.endswith('PixelifySans[wght].ttf'):
        size = round(size*1.08)
    return pygame.font.Font(path, size)
