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

    def test_projection_roundtrip(self):
        from scripts.game.renderer import Projection
        p = Projection()
        depths = []
        for value in p.PRESETS:
            p.set(value)
            depths.append(-p.y[0, 0])
            for x, y in ((0, 0), (300, 265), (470, 340)):
                point, scale = p.project(pg.Vector2(float(p.x[y, x]), float(p.y[y, 0])))
                self.assertLess(point.distance_to((x, y)), .001)
                self.assertGreater(scale, 0)
        self.assertEqual(depths, sorted(depths))
        self.assertGreater(depths[-1], 5 * depths[0])

    def test_generated_lap(self):
        app = App(None, self.cache, 'ford_f-150', False, 100, 'circuit')
        car = app.player
        route = list(app.scene.course.samples())
        self.assertEqual(len(app.scene.start), 8)
        for pos in app.scene.start:
            self.assertIsNone(app.track.contact(pos, app.track.shape(car)))
        for pt in route + route[:2]:
            old, car.pos = car.pos, pt
            self.assertIsNone(app.track.contact(pt, app.track.shape(car)), str(pt))
            car.check_lap(old)
        self.assertEqual(app.number_of_laps, 2)
        self.assertTrue(app.scene.rails.count())
        app.render()

    def test_training(self):
        app = App(None, self.cache, 'hyundai_creta', False, 100, 'playground')
        self.assertEqual(app.scene.surface((1500, 3000)), 'dirt')
        self.assertEqual(app.scene.surface((200, 3000)), 'grass')
        self.assertEqual(app.scene.surface((1730, 1920)), 'asphalt')
        self.assertTrue(app.track.contact(pg.Vector2(app.scene.cones[0]), app.track.shape(app.player)))
        app.state = 'running'
        for _ in range(20):
            app.advance(.1, defaultdict(int, {pg.K_w: 1}))
        self.assertEqual(app.number_of_laps, 0)
        app.render()

    def test_handbrake_release_and_drive_profiles(self):
        angles = []
        for name in ('dodge_challenger', 'nissan_skyline_r34'):
            app = App(None, self.cache, name, False, 100, 'playground')
            car = app.player
            car.pos.update(1730, 1800)
            car.velocity.update(0, 320)
            app.state = 'running'
            keys = defaultdict(int, {pg.K_d: 1, pg.K_SPACE: 1})
            for i in range(90):
                keys[pg.K_SPACE] = int(i < 12)
                keys[pg.K_d] = int(i < 60)
                app.advance(1 / 120, keys)
                if i == 35:
                    self.assertGreater(abs(car.motion.slip_angle), 10)
                    self.assertGreater(car.velocity.length(), 260)
            angles.append(abs(car.motion.slip_angle))
        self.assertGreater(angles[0], angles[1] + 10)

    def test_skyline_can_drive_the_circuit(self):
        # Follow a look-ahead point with keyboard inputs, never set car position.
        app = App(None, self.cache, 'nissan_skyline_r34', False, 100, 'circuit')
        app.state = 'running'
        car = app.player
        route = list(app.scene.course.samples())
        index = 0
        for _ in range(120 * 100):
            while route[index % len(route)].distance_to(car.pos) < 155:
                index += 1
            aim = route[index % len(route)] - car.pos
            forward = pg.Vector2(0, -1).rotate_rad(car.heading)
            error = (forward.angle_to(aim) + 180) % 360 - 180
            speed = car.velocity.length()
            target = 225 if abs(error) > 12 else 315
            keys = defaultdict(int, {
                pg.K_w: speed < target, pg.K_s: speed > target + 30,
                pg.K_d: error > 2, pg.K_a: error < -2,
            })
            app.advance(1 / 120, keys)
            if app.number_of_laps == 2:
                break
        self.assertEqual(app.number_of_laps, 2)

    def test_duel(self):
        app = App(None, self.cache, 'toyota_ae86', False, 100, 'duel')
        for _ in range(600):
            app.advance(.1)
            if app.opponent.finished:
                break
        self.assertIsNotNone(app.opponent.finished)
        self.assertEqual(app.number_of_laps, 0)

    def test_ghost_record(self):
        import tempfile
        from pathlib import Path
        from scripts.game.opponents import Ghost
        app = self.race('toyota_ae86')
        with tempfile.TemporaryDirectory() as directory:
            first = Ghost(app, Path(directory))
            first.step(app, 1/120)
            app.number_of_laps = 2
            first.step(app, 1/120)
            replay = Ghost(app, Path(directory))
            self.assertEqual(replay.best, first.frames)
            app.number_of_laps = 0
            for _ in range(3):
                replay.step(app, 1/120)
                app.render()
            app.number_of_laps = 2
            replay.step(app, 1/120)
            self.assertFalse(replay.record)
            self.assertEqual(Ghost(app, Path(directory)).best, first.frames)
