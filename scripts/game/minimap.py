import pytmx
from scripts.settings import *


# Класс миникарты
class Minimap:
    def __init__(self, app, map_name, pos=vec2(10, 450)):
        # Приложение
        self.app = app
        self.offset = vec2()
        # Тайлы миникарты
        if hasattr(app.scene, 'ground'):
            self.pos = pos + (0, 45)
            course = app.scene.course
            if hasattr(app.scene,'descent'):
                self.tile_size = 210*TILE_SIZE/8100
                k = self.tile_size/TILE_SIZE
                self.offset = vec2((210-course.span*k)/2,0)
                self.strip = pygame.Surface((210,round(course.size*k)+210))
                self.strip.fill('#18283c')
                pygame.draw.lines(self.strip,'#f6edd1',False,
                                  [p*k+self.offset for p in course.samples()],4)
                pygame.draw.circle(self.strip,'#ff815e',vec2(course.points[-2])*k+self.offset,5)
                self.minimap = self.strip.subsurface((0,0,210,210))
                return
            self.offset = course.map_offset(210)
            self.minimap = pygame.Surface((210,210))
            self.minimap.fill('#18283c')
            pygame.draw.lines(self.minimap, '#f6edd1', not course.sprint,
                              [p*210/course.size+self.offset for p in course.samples()],
                              max(2,round(course.width*210/course.size)))
            if course.sprint:
                pygame.draw.circle(self.minimap,'#ff815e',vec2(course.points[-2])*210/course.size+self.offset,4)
            for x,y in app.scene.cones:
                pygame.draw.circle(self.minimap, '#ff7628', (x/20, y/20), 2)
            self.tile_size = 210 * TILE_SIZE / app.scene.course.size
            return
        self.tiles = self.app.cache.map_cache[map_name]['minimap']
        # Позиция миникарты
        self.pos = pos
        # Карта
        self.map = pytmx.load_pygame(f'data/maps/{map_name}/road.tmx')
        # Высота
        self.height = self.map.height
        # Ширина
        self.width = self.map.width
        # Размер тайла миникарты
        self.tile_size = int(55 * MAP_ATTRIBUTES[map_name]['minimap_scale'])
        # Миникарта
        self.minimap = pygame.Surface(vec2(self.width, self.height) * self.tile_size)
        # Инициализация миникарты
        self.init_minimap()

    # Инициализация миникарты
    def init_minimap(self):
        # Заполняем цветом
        self.minimap.fill('#18283c')
        # Делаем его прозрачным
        self.minimap.set_colorkey(pygame.Color('khaki'))
        # Просматриваем все тайлы
        for i in range(self.height):
            for j in range(self.width):
                # Получаем id тайла
                tile_id = self.map.tiledgidmap[self.map.get_tile_gid(j, i, 0)]
                # Вычисляем позицию тайла
                pos = vec2(j, i) * self.tile_size
                # Получаем изображение
                image = self.tiles[tile_id]
                # Переносим изображение
                self.minimap.blit(image, pos)

    # Рисование миникарты на экран
    def draw(self):
        if hasattr(self,'strip'):
            top = max(0,round(self.app.player.pos.y*self.tile_size/TILE_SIZE)-60)
            self.offset.y = -top
            self.minimap = self.strip.subsurface((0,top,210,210))
        pygame.draw.rect(self.app.screen,'#86eedb',self.minimap.get_rect(topleft=self.pos).inflate(4,4),2)
        self.app.screen.blit(self.minimap, self.pos)

        ghost = getattr(self.app.opponent, 'car', None)
        if ghost and ghost.alive():
            pt = self.pos + ghost.pos * self.tile_size / TILE_SIZE + self.offset
            if not hasattr(self.app.scene, 'ground'):
                pt += (7, 7)
            if hasattr(self,'strip'):
                pt.y = max(self.pos.y+10,min(pt.y,self.pos.y+200))
            pygame.draw.circle(self.app.screen, '#102232', pt, 10)
            pygame.draw.circle(self.app.screen, '#56ffff', pt, 8, 4)
        for player in self.app.players.values():
            pos = player.pos * self.tile_size / TILE_SIZE + self.offset
            pos = pos + (vec2(-5) if hasattr(self.app.scene, "ground") else vec2(2.5)) + self.pos
            color = STACKED_SPRITE_ATTRIBUTES[player.name]['color']
            pygame.draw.ellipse(self.app.screen, pygame.Color(color), (*pos, 10, 10), 0)

        pos = self.app.player.pos * self.tile_size / TILE_SIZE + self.offset
        pos = pos + (vec2(-5) if hasattr(self.app.scene, "ground") else vec2(2.5)) + self.pos
        color = STACKED_SPRITE_ATTRIBUTES[self.app.player.name]['color']
        pygame.draw.ellipse(self.app.screen, pygame.Color(color), (*pos, 10, 10), 0)
        pygame.draw.ellipse(self.app.screen, pygame.Color('black'), (*pos, 10, 10), 2)
