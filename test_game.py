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
        return App(self.cache, name, False)

    def test_overlook_scroll_at_left_edge(self):
        from scripts.gui.overlook import Overlook
        for width in (320, 600):
            scene = Overlook(None, width)
            screen = pg.Surface((1200, 720))
            for ms in range(0, 3500, 20):
                with patch.object(pg.time, 'get_ticks', return_value=ms):
                    scene.draw(screen, 0)
                for speed, period, length, y, color in (
                        (46, 96, 53, 274, '#61718a'), (14, 48, 9, 202, '#ffc27e')):
                    phase = int(ms * .001 * speed)
                    actual = [x for x in range(width)
                              if scene.frame.get_at((x, y)) == pg.Color(color)]
                    expected = [x for x in range(width) if (x + phase) % period < length]
                    self.assertEqual(actual, expected, (width, ms, y))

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

    def test_voxel_wheelbases(self):
        from scripts.game.dimensions import FLEET
        from scripts.settings import STACKED_SPRITE_ATTRIBUTES
        self.assertEqual(set(FLEET), set(CARS_ATTRIBUTES))
        for name, spec in FLEET.items():
            with self.subTest(car=name):
                rear, front = spec.axles
                self.assertLessEqual(abs((front - rear) * 125 - spec.base), 62.5)
                attrs = STACKED_SPRITE_ATTRIBUTES[name]
                if spec.source:
                    height = pg.image.load(attrs['path']).get_height() // attrs['number_layers']
                    rows = spec.rows(height)
                    self.assertEqual(len(rows), spec.size[1])
                    self.assertEqual(rows, sorted(rows))
                    for axle, source in zip((rear, front), spec.source):
                        self.assertLessEqual(abs(rows[axle] - source), 0.5)
                model = self.cache.stacked_sprite_cache[name]
                self.assertEqual(model['footprint'].get_height(), spec.size[1] * attrs['scale'])
                for angle in (0, 40, 90, 180):
                    self.assertEqual(model['rotated_sprites'][angle].get_size(),
                                     model['braking'][angle].get_size())

    def test_selected_rival(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from scripts.gui import garage as g
        from scripts.game import exchange
        frames = [[100,100,180,False]] * 121
        with TemporaryDirectory() as folder, patch.object(g,'SAVE',Path(folder)), \
                patch.object(exchange,'INBOX',Path(folder)), patch.dict(g.settings,weather=0), \
                patch.object(g,'records',return_value={'mazda_rx-7':frames}):
            exchange.store(exchange.run('pass','honda_s2000',frames,'Alex'),Path(folder))
            exchange.store(exchange.run('pass','toyota_ae86',frames,'Rain',2),Path(folder))
            self.assertEqual(len(g.rivals('pass',0,{})),1)
            for event, expected in [(pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=(680,512)), 'mazda_rx-7'),
                                    (pg.event.Event(pg.KEYDOWN,key=pg.K_g), 'honda_s2000')]:
                events = [[event],[pg.event.Event(pg.KEYDOWN,key=pg.K_RETURN)]]
                with patch.object(g.video,'events',side_effect=events), patch.object(g,'cue'), patch('scripts.gui.main_menu.play') as play:
                    play.return_value = None
                    g.garage(self.cache,'toyota_ae86',play)
                    cache,car,route,data = play.call_args.args
                    self.assertEqual((car,route,data['car']),('toyota_ae86','pass:guest',expected))
                    app = App(cache, car, False,route,data)
                    self.assertEqual(app.opponent.car.name,expected)

    def test_menu_traffic(self):
        from scripts.gui.overlook import Overlook
        scene = Overlook(self.cache)
        scene.rng.seed(45)
        for weather in range(6):
            start = scene.next_pass
            previous = scene.last_car
            scene.draw_traffic(start - .1, weather)
            self.assertIsNone(scene.traffic)
            scene.draw_traffic(start, weather)
            self.assertNotEqual(scene.last_car, previous)
            image, direction, speed, _ = scene.traffic
            self.assertEqual(image.get_at((0, 0)).a, 0)
            scene.draw_traffic(start + (180 + image.get_width()/2)/speed, weather)
            scene.draw_traffic(start + 5, weather)
            self.assertIsNone(scene.traffic)

    def test_combined_arrow_controls(self):
        def drive(up, right, down, left):
            app = self.race('toyota_ae86')
            app.state = 'running'
            states = []
            for duration, controls in [(50,up), (16,up+right), (16,down+left), (55,down)]:
                keys = defaultdict(int,dict.fromkeys(controls,True))
                for _ in range(duration):
                    app.advance(1/120,keys)
                states.append((app.player.pos.copy(),app.player.velocity.copy(),app.player.heading))
            return states
        letters = [(pg.K_w,), (pg.K_d,), (pg.K_s,), (pg.K_a,)]
        arrows = [(pg.K_UP,), (pg.K_RIGHT,), (pg.K_DOWN,), (pg.K_LEFT,)]
        expected = drive(*letters)
        self.assertNotEqual(expected[0][2], expected[1][2])
        self.assertEqual(expected,drive(*arrows))
        self.assertEqual(expected,drive(letters[0],arrows[1],arrows[2],letters[3]))
        self.assertEqual(expected,drive(*(a+b for a,b in zip(letters,arrows))))

    def test_voxel_walls(self):
        from scripts.game.cache import stack, keyed
        layer = keyed((6,6))
        layer.fill('yellow')
        layer.fill('red',(0,0,6,1))
        image = stack([layer],1,0,body_height=3)
        for y in range(5,8):
            self.assertEqual(image.get_at((3,y)), pg.Color('red'))

    def test_packed_collision_masks(self):
        from scripts.game.surface_masks import colour_masks, draw_double
        for width in (63, 128, 135, 2880, 2912):
            surface = pg.Surface((width, 521), depth=32)
            pg.draw.line(surface, 'red', (0,0), (width-1,520), 3)
            pg.draw.line(surface, 'blue', (0,520), (width-1,0), 2)
            for color, mask in zip(('red','blue'), colour_masks(surface,'red','blue')):
                ref = pg.mask.from_threshold(surface,pg.Color(color),(1,1,1,255))
                self.assertEqual(ref.count(),mask.count())
                self.assertEqual(ref.count(),ref.overlap_area(mask,(0,0)))
                walls = pg.Mask((width*2+9,1050))
                draw_double(walls,mask,pg.Vector2(5,3))
                expected = ref.scale((width*2,1042))
                self.assertEqual(expected.count(),walls.count())
                self.assertEqual(expected.count(),walls.overlap_area(expected,(5,3)))
            self.assertFalse(surface.get_locked())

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
        from pathlib import Path
        import tempfile
        with tempfile.TemporaryDirectory() as folder, patch('scripts.gui.garage.SAVE', Path(folder)), patch('scripts.preferences.PATH', Path(folder)/'prefs.json'), patch.object(pg.event, 'get', events), patch('socket.socket', side_effect=AssertionError):
            with self.assertRaises(SystemExit):
                main.main()
        self.assertEqual(list(steps), [])

    def test_pause_settings(self):
        from scripts.preferences import settings
        app = self.race()
        app.state = 'running'
        class Clock:
            def tick(self, *args):
                return 0
        app.clock = Clock()
        sequence = [pg.K_ESCAPE, pg.K_DOWN, pg.K_RETURN, pg.K_DOWN,
                    pg.K_DOWN, pg.K_DOWN, pg.K_RIGHT, pg.K_ESCAPE, pg.K_ESCAPE]
        events = [[pg.event.Event(pg.KEYDOWN,key=k)] for k in sequence]
        events.append([pg.event.Event(pg.QUIT)])
        with patch.dict(settings, camera=70), patch.object(pg.event,'get',side_effect=events), \
                patch('scripts.gui.panel.save'), patch('scripts.game.application.save'):
            app.renderer.projection.set(70)
            with self.assertRaises(SystemExit):
                app.run()
            self.assertEqual(app.time,0)
            self.assertEqual(app.renderer.projection.value,75)

    def test_display_recovery(self):
        from scripts import video
        with patch.dict(video.settings, fullscreen=True), patch('scripts.video.save') as save:
            with patch.object(pg.display,'set_mode',side_effect=[pg.error('mode'),pg.display.get_surface()]):
                video.set_mode(True)
            self.assertFalse(video.settings['fullscreen'])
            save.assert_called_once()
        with patch.object(video,'viewport',pg.Rect(0,96,1280,768)):
            self.assertEqual(video.logical((640,480)),(600,360))
            self.assertLess(video.logical((640,80))[1],0)

    def test_monitor_aspect(self):
        from scripts import video
        from scripts.game.renderer import Projection
        for size in [(1280,960),(1920,1200),(1920,1080),(3440,1440)]:
            with patch.object(pg.display,'get_surface') as surface:
                surface.return_value.get_size.return_value = size
                w = video.world_width()
            self.assertLessEqual(abs(w-360*size[0]/size[1]),1)
            p = Projection(100,w)
            self.assertEqual(p.origin.x,w/2)
            self.assertEqual(p.x.shape,(386,w))

    def test_quiet_music(self):
        from scripts.preferences import settings,volume
        with patch.dict(settings), patch.object(pg.mixer.music,'set_volume') as gain:
            for percent,expected in [(0,0),(5,1/128),(100,1)]:
                settings['music']=percent
                volume()
                gain.assert_called_with(expected)

    def test_vehicle_audio_profiles(self):
        from scripts.game.sound import Motor, VOICES
        self.assertEqual(set(VOICES),set(CARS_ATTRIBUTES))
        self.assertEqual(len(set(VOICES.values())),len(CARS_ATTRIBUTES))
        app = self.race()
        motor = Motor()
        try:
            for name in VOICES:
                app.player.name = name
                block = motor.block(app,330,.7)
                self.assertGreater(block.get_length(),0)
        finally:
            motor.stop()

    def test_fog_visibility_and_dry_grip(self):
        from scripts.game.weather import Lighting
        app = App(self.cache, 'toyota_ae86', False,'pass')
        app.renderer.projection.set(100)
        engine = Lighting(app.renderer.projection.width)
        app.weather = 4
        engine.apply(app.renderer.target,app,app.renderer.projection)
        self.assertGreater(engine.fog.get_at((10,20)).a,245)
        for tilt in (0,70,100):
            app.renderer.projection.set(tilt)
            engine.apply(app.renderer.target,app,app.renderer.projection)
            mid = engine.fog.get_width()//2
            self.assertLess(engine.fog.get_at((mid,265)).a,5)
            for x in (10,2*mid-10):
                self.assertGreater(engine.fog.get_at((x,265)).a,110)
                self.assertGreater(engine.fog.get_at((x,340)).a,70)
            self.assertGreater(engine.fog.get_at((mid,60)).a,210)

    def test_engine_shift(self):
        from scripts.game.sound import Motor
        motor = Motor()
        app = self.race()
        try:
            for ratio,gear in [(.21,2),(.199,2),(.15,1)]:
                app.player.velocity.y = ratio*app.player.spec['max_speed']*170
                motor.update(app)
                self.assertEqual(app.gear,gear)
                self.assertTrue(0 <= app.revs <= 1)
        finally:
            motor.stop()

    def test_mountain_distances(self):
        from scripts.gui.garage import distance, TRACKS, MODES
        from scripts.game.course import ROUTES
        self.assertEqual(set(TRACKS),{'iroha','pass','winter','haruna'})
        self.assertEqual(set(MODES),{'personal','overall','solo'})
        self.assertTrue(8 < distance('haruna') < 9)
        width,height = ROUTES['haruna'].dimensions
        self.assertGreater(height,10*width)
        for x,y in ROUTES['haruna'].samples():
            self.assertTrue(140 < x < width-140 and 140 < y < height-140)

    def test_lamp_layers(self):
        from scripts.game.paint import tint
        for name in CARS_ATTRIBUTES:
            model = self.cache.stacked_sprite_cache[name]
            for paint in (0,2):
                off,on = [model[k][0] for k in ('rotated_sprites','braking')]
                if paint:
                    off,on = tint(off,name,paint),tint(on,name,paint)
                w,h = on.get_size()
                changed = [(x,y) for x in range(w) for y in range(h)
                           if off.get_at((x,y)) != on.get_at((x,y))]
                self.assertTrue(any(x<w/2 for x,y in changed),name)
                self.assertTrue(any(x>w/2 for x,y in changed),name)
                self.assertTrue(all(y>=h-24 for x,y in changed),name)
                self.assertEqual(pg.mask.from_surface(off).count(),pg.mask.from_surface(on).count())

    def test_trail_release(self):
        from scripts.game.brake_trail import lenses
        for name in CARS_ATTRIBUTES:
            model = self.cache.stacked_sprite_cache[name]
            self.assertEqual(len(lenses(model['rotated_sprites'],model['braking'])),2,name)
        app = App(self.cache, 'toyota_ae86', False,'pass')
        app.weather = 3
        car = app.player
        car.braking = True
        for i in range(10):
            app.time = i/120
            car.pos.y += 3
            car.camera_angle += .01
            app.render()
        trail = app.renderer.trail
        self.assertEqual(len(trail.samples),10)
        self.assertTrue(trail.layer.get_bounding_rect().height>10)
        car.braking = False
        app.time += .04
        app.render()
        self.assertTrue(trail.samples)
        app.time += .14
        app.render()
        self.assertFalse(trail.samples)

    def test_grade_maps(self):
        from scripts.game.route_map import path, grade_color
        from scripts.game.course import DESCENTS, ROUTES
        from scripts.game.descent import Descent
        for route in DESCENTS:
            pts,colors,cuts = path(route)
            self.assertEqual(len(cuts),3)
            course = ROUTES[route]
            hill = Descent.for_route(route,list(course.samples()),course)
            for i in cuts:
                hill.locate(pts[i])
                expected = grade_color(hill.grade)
                self.assertLess(max(abs(a-b) for a,b in zip(expected,colors[i])),3)

    def test_last_car(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        import json
        from scripts import preferences, video
        from scripts.gui import garage
        keys = [pg.K_TAB,pg.K_TAB,pg.K_RIGHT,pg.K_ESCAPE]
        events = [[pg.event.Event(pg.KEYDOWN,key=k)] for k in keys]
        with TemporaryDirectory() as d, patch.dict(preferences.settings), \
                patch.object(preferences,'PATH',Path(d)/'preferences.json'), \
                patch.object(garage,'SAVE',Path(d)),patch.object(video,'events',side_effect=events):
            selected = garage.garage(self.cache,'ford_f-150',None)
            self.assertNotEqual(selected,'ford_f-150')
            saved = json.loads(preferences.PATH.read_text())
            self.assertEqual(saved['car'],selected)
            with patch.object(main,'start_music'),patch.object(main,'start_screen',return_value=True), \
                    patch.object(main,'Cache',return_value=self.cache),patch.object(main,'main_menu') as menu:
                main.main()
                menu.assert_called_once_with(self.cache,selected)

    def test_symmetric_rears(self):
        for name in CARS_ATTRIBUTES:
            for view in ('rotated_sprites','braking'):
                image = self.cache.stacked_sprite_cache[name][view][0]
                w,h = image.get_size()
                for y in range(h-18,h):
                    for x in range(w//2):
                        self.assertEqual(image.get_at((x,y)),image.get_at((w-1-x,y)),name)

    def test_conditions(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from scripts.game import exchange
        from scripts.game.opponents import Ghost, records
        app = App(self.cache, 'toyota_ae86', False,'pass')
        app.number_of_laps=2
        with TemporaryDirectory() as d:
            folder=Path(d)
            for w in range(6):
                app.weather=w
                ghost=Ghost(app,folder)
                self.assertFalse(ghost.personal)
                ghost.step(app,1/120)
                self.assertEqual(records('pass',folder,w)[app.player.name],ghost.frames)
                data=exchange.run('pass',app.player.name,ghost.frames,weather=w)
                if not w:
                    data.pop('weather')
                self.assertEqual(exchange.load(exchange.store(data,folder))['weather'],w)
                app.render()
            self.assertEqual(len(list(folder.glob('*.json'))),6)
            data['weather']=1
            with self.assertRaises(ValueError):
                exchange.load(exchange.store(data,folder))

    def test_wet_braking(self):
        app = App(self.cache, 'toyota_ae86', False,'pass')
        c = app.player
        speed = []
        for app.weather in range(6):
            c.velocity.update(0,400)
            c.motion.integrate(c,1/120,-1,0,False)
            speed.append(c.velocity.length())
        self.assertEqual(speed[0],speed[1])
        self.assertLess(speed[0],speed[2])
        self.assertEqual(speed[2],speed[3])
        self.assertEqual(speed[:2],speed[4:])

    def test_iroha(self):
        from scripts.gui.garage import distance
        self.assertTrue(8 < distance('iroha') < 9)
        app = App(self.cache, 'honda_civic_eg6', False,'iroha')
        car = app.player
        self.assertEqual(car.motion.profile.drive,'FWD')
        self.assertEqual(app.track.walls.count(),4*app.scene.rails.count())
        for pt in app.scene.course.samples():
            old,car.pos = car.pos,pt
            self.assertFalse(app.track.contact(pt,app.track.shape(car)))
            car.check_lap(old)
        self.assertEqual(app.number_of_laps,2)
        hill=app.scene.descent
        hill.locate(car.finish_line)
        self.assertAlmostEqual(hill.elevation,690,places=1)
        app.render()

    def test_haruna_finish(self):
        app = App(self.cache, 'toyota_ae86', False,'haruna')
        car = app.player
        hill = app.scene.descent
        self.assertEqual(app.track.walls.count(),4*app.scene.rails.count())
        for knot,height in ((1,1200),(-2,650)):
            hill.locate(pg.Vector2(app.scene.course.points[knot]))
            self.assertAlmostEqual(hill.elevation,height,places=1)
        for pt in app.scene.course.samples():
            old, car.pos = car.pos, pt
            self.assertFalse(app.track.contact(pt,app.track.shape(car)))
            car.check_lap(old)
        self.assertEqual(app.number_of_laps,2)
        app.render()
        self.assertLess(app.minimap.offset.y,-1500)

    def test_return_routes_and_reverse_gear(self):
        from scripts.game.course import REVERSE, ROUTES
        from scripts.game.descent import Descent
        from scripts.game.exchange import run, load, store
        from tempfile import TemporaryDirectory
        from pathlib import Path
        import gc
        for base,route in REVERSE.items():
            app=App(self.cache, 'toyota_ae86', False,route+':solo')
            app.state='running'
            car=app.player
            origin=car.pos.copy()
            self.assertFalse(app.track.contact(origin,app.track.shape(car)))
            for _ in range(60):
                car.step(1/120,defaultdict(int,{pg.K_s:True}))
            self.assertLess(car.pos.y,origin.y-5)
            if hasattr(app.scene,'descent'):
                hill=app.scene.descent
                original=ROUTES[base]
                down=Descent.for_route(base,list(original.samples()),original)
                for t in (0,.26,.45,.78,1):
                    grade,elevation=hill.profile(t*hill.length)
                    other,height=down.profile((1-t)*down.length)
                    self.assertAlmostEqual(grade,-other)
                    self.assertAlmostEqual(elevation,height)
            for pt in app.scene.course.samples():
                old,car.pos=car.pos,pt
                car.check_lap(old)
            self.assertEqual(app.number_of_laps,2)
            car.pos=car.finish_line.copy()
            app.render()
            with TemporaryDirectory() as d:
                data=run(route,car.name,[[*origin,180,False]],weather=3)
                self.assertEqual(load(store(data,Path(d))),data)
            del app,car
            gc.collect()

    def test_solo_shares_records(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from scripts.game.opponents import Ghost
        app=App(self.cache, 'toyota_ae86', False,'pass:solo')
        with TemporaryDirectory() as d:
            folder=Path(d)
            app.number_of_laps=2
            Ghost(app,folder).step(app,1/120)
            solo=Ghost(app,folder)
            self.assertIsNone(solo.car)
            self.assertTrue(solo.personal)
            app.mode='overall'
            self.assertEqual(Ghost(app,folder).best,solo.personal)

    def test_distant_ghost_trail(self):
        from scripts.game.stacked_sprite import StackedSprite
        app=App(self.cache, 'toyota_ae86', False,'pass:personal')
        rival=StackedSprite(app,'mazda_rx-7',(0,0))
        rival.ghost=rival.braking=True
        rival.rot=180
        app.opponent.car=rival
        app.renderer.projection.set(100)
        for i in range(12):
            app.time=i/120
            rival.pos=app.player.pos+(0,400+i*4)
            app.render()
        self.assertGreater(app.renderer.ghost_trail.layer.get_bounding_rect().height,3)

    def test_music_sources(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from scripts.game.music import Mix
        with TemporaryDirectory() as tmp:
            local = Path(tmp)
            (local/'invalid.mp3').write_bytes(b'broken')
            mix = Mix(local)
            mix.start()
            self.assertFalse(mix.personal)
            self.assertEqual(len(mix.songs),10)
            (local/'tyres.wav').write_bytes(Path('data/audio/skid.wav').read_bytes())
            mix.switch()
            self.assertTrue(mix.personal)
            self.assertEqual(mix.current[0].suffix,'.wav')
            mix.switch()
            self.assertFalse(mix.personal)
            self.assertEqual(mix.current[0].suffix,'.ogg')
            pg.mixer.music.unload()
        empty = Mix(local,local)
        empty.start()
        self.assertIsNone(empty.current)

    def test_shuffle_and_impact_debounce(self):
        from scripts.game.music import Mix
        from scripts.game.effects import Effects
        mix=Mix()
        mix._select(False)
        self.assertEqual(len(mix.songs),10)
        played=[]
        with patch.object(pg.mixer.music,'load'),patch.object(pg.mixer.music,'play'):
            for _ in range(len(mix.songs)+1):
                mix.next()
                played.append(mix.current)
        self.assertEqual(len(set(played[:-1])),len(mix.songs))
        self.assertNotEqual(played[-1],played[-2])
        effects=Effects()
        with patch('scripts.game.sound.cue') as cue:
            for t in (0,.05,.1,.15,.6):
                effects.impact(pg.Vector2(),pg.Vector2(1,0),t)
            self.assertEqual(cue.call_count,2)

    def test_mountain_tuning(self):
        from scripts.game.descent import TUNE, stats
        self.assertEqual(set(TUNE),set(CARS_ATTRIBUTES))
        for name in TUNE:
            sprint,stop = stats(name)
            self.assertTrue(4<sprint<8)
            self.assertTrue(25<stop<45)

    def test_ghost_keeps_driving_after_player_finish(self):
        from scripts.game.opponents import Ghost
        import tempfile
        from pathlib import Path
        app = self.race()
        with tempfile.TemporaryDirectory() as folder:
            seed = Ghost(app,Path(folder))
            for i in range(24):
                app.player.pos.y += 1
                app.number_of_laps = 2 if i==23 else 1
                seed.step(app,1/120)
            app.opponent = Ghost(app,Path(folder))
            app.state = 'ending'
            app.finish_time = 0
            app.advance(.1)
            self.assertEqual(list(app.opponent.car.pos),seed.frames[11][:2])
            self.assertTrue(app.opponent.playing)
            app.advance(.1)
            self.assertFalse(app.opponent.playing)
            self.assertEqual(app.opponent.frames,[])

    def test_sprint(self):
        from scripts.game.course import WINTER, PASS
        def length(course):
            line = list(course.samples())
            return sum(a.distance_to(b) for a,b in zip(line,line[1:]))
        self.assertTrue(WINTER.sprint)
        self.assertTrue(2 < length(WINTER)/length(PASS) < 3)
        self.assertGreater(pg.Vector2(WINTER.points[1]).distance_to(WINTER.points[-2]),5000)

    def test_finish_brakes_under_throttle(self):
        app = self.race()
        app.state = 'ending'
        app.finish_time = 0
        app.player.velocity.update(0,400)
        keys = defaultdict(int, {pg.K_w: 1})
        app.advance(.1,keys)
        self.assertTrue(0 < app.player.velocity.length() < 200)
        for _ in range(5):
            app.advance(.1,keys)
        self.assertEqual(app.speed,0)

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
        app = App(self.cache, 'ford_f-150', False, 'circuit')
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
        app = App(self.cache, 'hyundai_creta', False, 'playground')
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
            app = App(self.cache, name, False, 'playground')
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

    def test_downhill_overspeed_and_coast(self):
        from types import SimpleNamespace
        from scripts.game.dynamics import SPEED_UNIT
        app = self.race('toyota_ae86')
        app.state = 'running'
        hill = SimpleNamespace(grade=.1,tangent=pg.Vector2(0,1),locate=lambda pos: None)
        app.scene.descent = hill
        car = app.player
        top = car.spec['max_speed']*SPEED_UNIT
        car.heading = 3.141592653589793
        car.velocity.update(0,top)
        with patch.object(app.track,'can_turn',return_value=True):
            for _ in range(360):
                car.motion.integrate(car,1/120,1,0,False)
            fast = car.velocity.length()
            self.assertGreater(fast,top)
            hill.grade=0
            car.motion.integrate(car,1/120,1,0,False)
            self.assertTrue(top<car.velocity.length()<fast)

    def test_portable_ghost(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from scripts.game import exchange
        from scripts.game.opponents import Ghost
        app = App(self.cache, 'toyota_ae86', False,'pass')
        with TemporaryDirectory() as d:
            folder=Path(d)
            frames=[[480,1100,180,True],[480,1102,180,False]]
            data=exchange.run('pass','toyota_ae86',frames,'Илья')
            path=exchange.store(data,folder)
            self.assertEqual(exchange.load(path),data)
            ghost=Ghost(app,folder,exchange.load(path))
            ghost.playback()
            self.assertTrue(ghost.car.braking)
            self.assertFalse(ghost.personal)
            self.assertFalse(list(folder.glob('*.json')))
            data['layout']='old'
            with self.assertRaises(ValueError):
                exchange.load(exchange.store(data,folder))

    def test_sector_reconstruction(self):
        from scripts.game.opponents import Ghost
        from tempfile import TemporaryDirectory
        from pathlib import Path
        app=App(self.cache, 'toyota_ae86', False,'pass')
        with TemporaryDirectory() as d:
            ghost=Ghost(app,Path(d))
            for point in ghost.gates:
                app.player.pos.update(point)
                ghost.step(app,1/120)
            app.number_of_laps=2
            ghost.step(app,1/120)
            ref=Ghost(app,Path(d))
            self.assertEqual(ref.sectors(True),ghost.sectors())
            self.assertEqual(len(ref.sectors(True)),4)
            self.assertEqual(sum(ref.sectors(True)),len(ghost.frames)-1)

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
            self.assertNotIn('Рекорд', replay.record)
            self.assertEqual(Ghost(app, Path(directory)).best, first.frames)

    def test_best_per_car_and_leader(self):
        import tempfile
        from pathlib import Path
        from scripts.game.opponents import Ghost, records
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            for name, count in [('toyota_ae86', 5), ('ford_f-150', 7)]:
                app = self.race(name)
                run = Ghost(app, folder)
                for i in range(count):
                    app.number_of_laps = 2 if i == count-1 else 1
                    run.step(app, 1/120)
            self.assertEqual(len(records('green_forest',folder)),2)
            self.assertEqual(records('pass',folder),{})
            self.assertEqual(Ghost(app,folder).car.name, 'ford_f-150')
            app.mode = 'overall'
            app.opponent = Ghost(app, folder)
            self.assertEqual(app.opponent.car.name, 'toyota_ae86')
            app.render()

    def test_wall_escape(self):
        app = App(self.cache, 'toyota_ae86', False,'playground')
        car = app.player
        car.pos.update(600,4110)
        car.velocity.update(0,480)
        app.state = 'running'
        for i in range(120):
            app.advance(1/120, defaultdict(int,{pg.K_w:1}))
        self.assertLess(car.velocity.length(),25)
        start = car.pos.y
        for i in range(120):
            app.advance(1/120, defaultdict(int,{pg.K_s:1,pg.K_a:i>40}))
        self.assertLess(car.pos.y,start-55)
        self.assertIsNone(app.track.contact(car.pos,app.track.shape(car)))

    def test_pass_clearance(self):
        app = App(self.cache, 'toyota_ae86', False,'pass')
        shape = app.track.shape(app.player)
        for pos in app.scene.course.samples():
            self.assertIsNone(app.track.contact(pos,shape))
