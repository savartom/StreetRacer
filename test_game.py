"""Run with python -m unittest -v test_game."""
import os
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')

from collections import defaultdict
import unittest
from unittest.mock import patch

import main
import pygame as pg
from scripts.game.application import App
from scripts.settings import CARS_ATTRIBUTES, TILE_SIZE


class GameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cache = main.Cache()

    def race(self, name='ford_f-150'):
        return App(None, self.cache, name, False, 100)

    def test_all_cars_and_countdown(self):
        for name in CARS_ATTRIBUTES:
            app = self.race(name)
            car = app.player
            self.assertFalse(app.track.contact(car.pos, app.track.shape(car)), name)
            app.render()
            for _ in range(30):
                app.advance(0.1)
            self.assertEqual(app.state, 'running')
            self.assertEqual(app.speed, 0)
        self.assertLessEqual(self.cache.pool.used, self.cache.pool.budget)

    def test_frame_independence(self):
        results = []
        for fps in (30, 60, 120):
            app = self.race()
            app.state = 'running'
            keys = defaultdict(int, {pg.K_w: 1})
            for i in range(fps * 2):
                keys[pg.K_a] = int(i >= fps * 1.8)
                app.advance(1 / fps, keys)
            results.append((app.player.pos, app.player.velocity, app.player.heading))
            self.assertEqual(app.number_of_laps, 1)
        self.assertEqual(results[0], results[1])
        self.assertEqual(results[0], results[2])

    def test_finish_and_new_session(self):
        app = self.race()
        app.state = 'running'
        app.number_of_laps = app.max_number_of_laps + 1
        app.advance(0.1)
        self.assertEqual(app.state, 'ending')
        app.render()
        new = self.race()
        self.assertEqual(new.number_of_laps, 0)
        self.assertEqual(new.state, 'beginning')

    def test_wall_slide(self):
        app = self.race()
        car = app.player
        car.velocity.update(-680, 120)
        for _ in range(30):
            old = car.pos.copy()
            app.track.move(car, 1 / 120)
            self.assertLess(car.pos.distance_to(old), 6)
            self.assertIsNone(app.track.contact(car.pos, app.track.shape(car)))
        self.assertGreater(car.velocity.x, 0)
        self.assertGreater(car.velocity.y, 0)

    def test_laps(self):
        app = self.race()
        car = app.player
        def cross():
            car.pos = car.finish_line + (0, 1)
            car.check_lap(car.finish_line - (0, 1))
        cross()
        cross()
        self.assertEqual(app.number_of_laps, 1)
        for point in app.scene.attr['checkpoints']:
            car.pos = pg.Vector2(point) * TILE_SIZE
            car.check_lap(car.pos)
        cross()
        self.assertEqual(app.number_of_laps, 2)

    def test_menu_to_race_and_back(self):
        steps = iter([pg.K_SPACE, pg.K_RETURN, pg.K_d, pg.K_RETURN, None,
                      pg.K_ESCAPE, pg.K_RETURN, pg.K_ESCAPE, pg.K_q])
        def events():
            key = next(steps)
            if key is None:
                return []
            if key == pg.K_q:
                return [pg.event.Event(pg.QUIT)]
            return [pg.event.Event(pg.KEYDOWN, key=key)]
        with patch.object(pg.event, 'get', events), patch('socket.socket', side_effect=AssertionError):
            with self.assertRaises(SystemExit):
                main.main()
        self.assertEqual(list(steps), [])
