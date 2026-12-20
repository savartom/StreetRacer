"""Portable Windows entry point. Keep user files beside the executable."""
import os
import sys
from pathlib import Path

if getattr(sys, 'frozen', False):
    os.chdir(Path(sys.executable).parent)

if '--self-test' in sys.argv:
    os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')

import main

if '--self-test' in sys.argv:
    import pygame
    from scripts.game.application import App
    from scripts.game.accelerator import road
    main.start_music()
    app = App(main.Cache(), 'toyota_ae86', False, 'haruna:solo')
    app.render()
    if not road or not pygame.mixer.music.get_busy():
        raise RuntimeError('Native renderer or soundtrack unavailable')
    pygame.quit()
else:
    main.main()
