"""Race lifecycle. Simulation runs at 120 Hz independently of presentation."""
from scripts.game.course import SPRINTS, DESCENTS
from scripts.preferences import settings, save
from scripts.game.sound import Motor
from scripts.gui.panel import panel
import math
from scripts import video
import pygame
from scripts.game.course import TrainingScene
from scripts.game.forest_pass import ForestPass

from scripts.settings import MAP_ATTRIBUTES
from scripts.game.camera import Camera
from scripts.game.effects import Effects
from scripts.game.opponents import Ghost
from scripts.game.physics import Track
from scripts.game.game_interface import GameInterface
from scripts.game.minimap import Minimap
from scripts.game.player import Player
from scripts.game.renderer import Renderer
from scripts.game.scene import Scene

HZ = 120
STEP = 1 / HZ


class App:
    def __init__(self, client, cache, name_car, fps_counter, sound, map_name='green_forest', rival=None):
        self.map_name, _, self.mode = map_name.partition(':')
        map_name = self.map_name
        self.weather = (rival.get('weather',0) if rival else
                        settings['weather'] if self.mode in ('personal','overall','solo') else 0)
        self.client = client
        if client:
            client.set_app(self)
        video.initialize()
        self.screen = video.screen
        self.effects = Effects()
        self.renderer = Renderer()
        self.renderer.projection.set(settings['camera'])
        self.notice_until = 0
        self.clock = pygame.time.Clock()
        self.cache = cache
        self.main_group = pygame.sprite.Group()
        self.tile_group = pygame.sprite.Group()
        self.collision_group = pygame.sprite.Group()
        self.camera = Camera()
        self.player = Player(self, name_car)
        self.players = {}
        self.fps_counter = fps_counter
        self.sound = sound
        self.number_of_laps = 0
        self.free = map_name == 'playground'
        self.max_number_of_laps = MAP_ATTRIBUTES.get(map_name, {}).get('number_of_laps', 3) if client else 1
        self.speed = 0
        self.gear = 1
        self.revs = 0.
        self.labels = GameInterface(self)
        self.state = 'beginning'
        self.time = self.accumulator = self.network_time = 0.0
        self.countdown = 10 if client else 3
        self.ticks = 0
        self.scene = (Scene(self, map_name) if map_name in MAP_ATTRIBUTES
                      else ForestPass(self) if map_name in DESCENTS else TrainingScene(self, self.free))
        self.minimap = Minimap(self, map_name)
        self.track = Track(self)
        self.opponent = None
        if self.mode in ('personal', 'overall', 'solo', 'guest') or (map_name in SPRINTS and self.mode != 'replay'):
            self.max_number_of_laps = 1
            self.opponent = Ghost(self,rival=rival)
        self.camera.update()
        if client:
            client.update(self.player)
        pygame.display.set_caption('Speed Racer')

    def advance(self, elapsed, keys=None):
        if keys is None:
            keys = pygame.key.get_pressed()
        # Bound catch-up after a window drag or breakpoint.
        self.accumulator += min(elapsed, 0.1)
        while self.accumulator + 1e-10 >= STEP:
            self.accumulator -= STEP
            self.ticks += 1
            self.time = self.ticks * STEP
            if self.state == 'beginning' and self.ticks >= self.countdown * HZ:
                self.state = 'running'
                self.time = self.ticks = 0
            self.player.step(STEP, keys)
            self.effects.update(self.player, self.time)
            if self.opponent and self.state == 'ending':
                self.opponent.playback()
            if self.opponent and self.state == 'running':
                self.opponent.step(self, STEP)
            if self.state == 'running' and self.number_of_laps > self.max_number_of_laps:
                if self.client:
                    self.client.finish()
                self.state = 'ending'
                self.finish_time = self.time
        self.network_time += elapsed
        if self.client and self.network_time >= 0.1:
            self.network_time %= 0.1
            self.client.update(self.player)

    def render(self):
        self.camera.update()
        self.renderer.draw(self)

    def finish_screen(self,motor):
        motor.stop()
        if self.opponent and self.opponent.frames:
            from scripts.gui.trials import results
            return results(self)
        return True

    def run(self):
        motor = Motor()
        self.clock.tick()
        try:
            while True:
                for event in video.events():
                    if event.type == pygame.QUIT:
                        raise SystemExit
                    if (not self.client and self.state == 'ending'
                            and event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN):
                        return self.finish_screen(motor)
                    if event.type == pygame.KEYDOWN and (
                            event.key == pygame.K_ESCAPE or
                            (not self.client and not self.free and event.key == pygame.K_r)):
                        if self.client:
                            return True
                        settings['camera'] = round(self.renderer.projection.value)
                        motor.stop()
                        pygame.transform.scale(pygame.display.get_surface().subsurface(video.viewport), video.SIZE, video.screen)
                        choice = panel(True)
                        if choice in ('exit','retry'):
                            return 'retry' if choice=='retry' else True
                        self.renderer.projection.set(settings['camera'])
                        self.fps_counter=settings['fps']
                        self.clock.tick()
                        break
                    if not self.client and event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                        self.player.pos = self.scene.start[0].copy()
                        self.player.velocity.update(0, 0)
                        self.player.heading = self.player.camera_angle = math.pi
                        self.player.motion.yaw = self.player.motion.slide = 0.
                    if event.type == pygame.KEYDOWN and pygame.K_1 <= event.key <= pygame.K_4:
                        projection = self.renderer.projection
                        projection.set(projection.PRESETS[event.key - pygame.K_1])
                        self.notice_until = pygame.time.get_ticks() + 1500
                dt = self.clock.tick(settings['cap']) / 1000
                keys = pygame.key.get_pressed()
                adjust = keys[pygame.K_EQUALS] - keys[pygame.K_MINUS]
                if adjust:
                    projection = self.renderer.projection
                    projection.set(projection.value + adjust * dt * 55)
                    self.notice_until = pygame.time.get_ticks() + 1500
                self.advance(dt, keys)
                motor.update(self)
                self.render()
                if not self.client and self.state == 'ending' and self.time - self.finish_time >= 4:
                    if not self.opponent or self.opponent.cursor >= len(self.opponent.best)+120:
                        return self.finish_screen(motor)
                if self.client and self.time >= 410:
                    return True
        finally:
            motor.stop()
            settings['camera']=round(self.renderer.projection.value)
            save()
            self.renderer.texture = None
            if self.client:
                self.client.exit_the_game()
