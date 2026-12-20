from scripts.game.course import SPRINTS, MOUNTAINS
from scripts.game.route_map import grade_color
from scripts.base_function import *
from scripts.settings import *
from math import ceil
from functools import lru_cache


@lru_cache(maxsize=64)
def label(font, text, color):
    return font.render(text, True, color)


# Класс, содержащий весь внутриигровой интерфейс
class GameInterface:
    def __init__(self, app):
        # Приложение
        self.app = app
        self.small = need_font(23)
        self.compact = need_font(18)
        # Количество кругов
        self.laps = {'pos': vec2(32, 24), 'font': need_font(30), 'offset': vec2(3)}
        # Время с начала гонки
        self.time = {'pos': vec2(32, 64), 'font': need_font(24), 'offset': vec2(2)}
        self.race_time = 0
        # Количество кадров в секунду
        self.fps = {'pos': vec2(945, 112), 'font': need_font(40), 'offset': vec2(2.5)}
        # Скорость
        self.speed = {'pos': vec2(958, 645), 'font': need_font(36), 'offset': vec2(3)}
        # Сообщение по центру
        self.message = {'pos': vec2(600, 380), 'font': need_font(180), 'offset': vec2(10)}

    # Размещение элемента
    def blit(self, font, text, pos, offset, centre=False):
        text_render = label(font, text, 'black')
        pos = vec2(pos) -vec2(text_render.get_size()) // 2 if centre else vec2(pos)
        self.app.screen.blit(text_render, pos + offset)
        text_render = label(font, text, 'white')
        self.app.screen.blit(text_render, pos)

    # Отрисовка всех элиментов
    def draw(self):
        screen = self.app.screen
        if self.app.state=='replay':
            screen.fill('#142033',(45,18,1110,52))
            self.blit(self.small,self.app.replay_label,(600,43),(1,1),True)
            return
        for rect in ((16,16,254,50 if self.app.free else 88),(930,629,254,64)):
            screen.fill('#142033',rect)
            screen.fill('#76eedc',(rect[0],rect[1],5,rect[3]))
        if self.app.opponent:
            screen.fill('#142033',(930,16,254,45))
            screen.fill('#76eedc',(1179,16,5,45))
            status = label(self.compact,self.app.opponent.status(self.app),'white')
            if status.get_width()>234:
                status = pygame.transform.smoothscale_by(status,234/status.get_width())
            screen.blit(status,status.get_rect(center=(1057,39)))
            if self.app.state=='running' and pygame.time.get_ticks()>=self.app.notice_until:
                sector,delta = self.app.opponent.split()
                screen.fill('#142033',(930,61,254,43))
                screen.fill('#76eedc',(1179,61,5,43))
                screen.blit(label(self.compact,f'Сектор {sector}/4','white'),(940,72))
                if delta is not None:
                    color = '#ff806b' if delta>0 else '#86eedb'
                    diff = label(self.compact,f'{delta:+.2f}',color)
                    screen.blit(diff,diff.get_rect(topright=(1171,72)))
        if pygame.time.get_ticks() < self.app.notice_until:
            value = self.app.renderer.projection.value
            self.blit(self.small, f'Камера {value:.0f}%', (1057, 81), (2, 2), True)
        # Количество кругов
        laps = max(1, min(self.app.number_of_laps, self.app.max_number_of_laps))
        route = self.app.map_name
        if self.app.free:
            title = 'Полигон'
        elif route in MOUNTAINS:
            title = 'Спуск'
        elif route.removesuffix('_up') in MOUNTAINS:
            title = 'Подъём'
        else:
            title = 'Спринт' if route in SPRINTS else f'Круг {laps}/{self.app.max_number_of_laps}'
        self.blit(self.laps['font'],title,self.laps['pos'],self.laps['offset'])
        # Время с начала гонки
        if self.app.state == 'running':
            self.race_time = round(self.app.time * 100)
        elif self.app.state == "ending":
            self.race_time = round(self.app.finish_time * 100)
        if not self.app.free and self.app.state != 'beginning':
            m, s, ms = self.race_time // 6000, self.race_time % 6000 // 100, self.race_time % 100
            self.blit(self.time['font'], f'{m // 10}{m % 10}:{s // 10}{s % 10}:{ms // 10}{ms % 10}',
                      self.time['pos'], self.time['offset'])

        slope = getattr(self.app.scene,'descent',None)
        if slope:
            screen.fill('#142033',(16,108,254,39))
            self.blit(self.small,f'{slope.elevation:.0f} м',(28,114),(1,1))
            percent = round(-100*slope.grade,1) or 0.
            color = grade_color(-percent/100)
            value = label(self.small,f'{percent:+.1f}%',tuple(color))
            screen.blit(value,value.get_rect(topright=(258,114)))
        motion = self.app.player.motion
        surface = {'grass': 'Трава', 'dirt': 'Грунт', 'asphalt': 'Асфальт'}[motion.surface]
        for i in range(16):
            color = '#2c405b'
            if self.app.revs > i/16:
                color = '#86eedb' if i<12 else '#ff7054'
            screen.fill(color,(936+15*i,694,13,6))
        info = motion.profile.drive + '   ' + str(self.app.gear)
        if self.app.revs>1:
            info += f'   {round(self.app.revs*100)}%'
        if self.app.free:
            info += '  ' + surface
        if abs(motion.slip_angle) > 10:
            info += f'  Занос {abs(motion.slip_angle):.0f}°'
        self.blit(self.small, info, (1170 - self.small.size(info)[0], 596), (2, 2))
        # Скорость
        s, d, e = self.app.speed // 100, self.app.speed % 100 // 10, self.app.speed % 10
        self.blit(self.speed['font'], f'{s}{d}{e} км/ч',
                  self.speed['pos'], self.speed['offset'])

        # Количество кадров в секунду
        if self.app.free and self.app.time < 8:
            self.blit(self.small, '1-4  Камера    R  На старт', (600, 680), (2, 2), True)
        if self.app.fps_counter:
            self.blit(self.fps['font'], f'{self.app.clock.get_fps(): .1f} FPS',
                      self.fps['pos'], self.fps['offset'])

        # Сообщение по центру
        message = ''
        if self.app.state == 'beginning':
            message = f'{max(1, ceil(self.app.countdown - self.app.time))}'
        elif self.app.time < 1:
            message = 'ПОЕХАЛИ'
        elif self.app.state == 'ending':
            place = {1: '1-ый', 2: '2-ой', 3: '3-ий', 4: '4-ый',
                     5: '5-ый', 6: '6-ой', 7: '7-ой', 8: '8-ой'}.get(self.app.client.place, 'ФИНИШ') if self.app.client else 'ФИНИШ'
            message = f'{place}'
            if self.app.opponent and self.app.opponent.playing:
                left = ceil((len(self.app.opponent.best)-self.app.opponent.cursor)/120)
                notice = f'Тень финиширует через {left} с    Enter  /  Пропустить'
                screen.fill('#142033',(277,647,646,42))
                self.blit(self.compact,notice,(600,668),(1,1),True)
        self.blit(self.message['font'], message,
                  self.message['pos'], self.message['offset'], True)
