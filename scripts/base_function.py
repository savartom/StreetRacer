"""Shared resources used by menus and race overlays."""
from functools import lru_cache
from pathlib import Path

import pygame


def start_music():
    from scripts.game.music import mix
    mix.start()


def load_image(name):
    return pygame.image.load(Path('data/images/gui') / name).convert_alpha()


@lru_cache(maxsize=32)
def need_font(size):
    return pygame.font.Font('data/fonts/Monocraft.ttf', size)
