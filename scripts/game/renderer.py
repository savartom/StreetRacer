"""Camera-space visibility and stable painter's ordering."""
import pygame
from scripts.settings import CENTER, PLAYER_OFFSET, WINDOW_SIZE


class Renderer:
    def __init__(self):
        self.target = pygame.Surface(WINDOW_SIZE)
        self.bounds = self.target.get_rect()

    def visible(self, group, camera, origin):
        for obj in group:
            delta = obj.pos - camera.offset
            if delta.length_squared() > 900 ** 2:
                continue
            obj.screen_pos = delta.rotate_rad(camera.angle) + origin
            center = obj.screen_pos + getattr(obj, 'y_offset', (0, 0))
            radius = obj.radius
            if not (-radius <= center.x <= self.bounds.w + radius and
                    -radius <= center.y <= self.bounds.h + radius):
                continue
            obj.get_angle()
            obj.get_image()
            if obj.rect.colliderect(self.bounds):
                yield obj
            else:
                obj.image = None

    def paint(self, sprites):
        projected = []
        for obj in sprites:
            projected.append((obj.image, obj.rect))
            obj.image = None  # The LRU pool owns surface lifetimes between frames.
        self.target.blits(projected, False)

    def draw(self, app):
        origin = CENTER + (0, PLAYER_OFFSET - app.player.acceleration_offset)
        self.target.fill(app.background)
        ground = self.visible(app.tile_group, app.camera, origin)
        objects = self.visible(app.main_group, app.camera, origin)
        self.paint(ground)
        ordered = sorted(objects, key=lambda s: s.screen_pos.y)
        self.paint(ordered)
        pygame.transform.scale(self.target, app.screen.get_size(), app.screen)
        app.labels.draw()
        app.minimap.draw()
        pygame.display.flip()
