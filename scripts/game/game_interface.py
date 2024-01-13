from scripts.settings import *
from math import ceil


# Класс, содержащий весь внутриигровой интерфейс
class GameInterface:
    def __init__(self, app):
        # Приложение
        self.app = app
        # Количество кругов
        self.laps = {'pos': vec2(10, 10), 'font': need_font(50), 'offset': vec2(3)}
        # Время с начала гонки
        self.time = {'pos': vec2(10, 70), 'font': need_font(30), 'offset': vec2(2)}
        # Скорость
        self.speed = {'pos': vec2(920, 670), 'font': need_font(50), 'offset': vec2(3)}
        # Сообщение по центру
        self.message = {'pos': vec2(600, 360), 'font': need_font(200), 'offset': vec2(10)}

    # Размещение элемента
    def blit(self, font, text, pos, offset, centre=False):
        text_render = font.render(text, True, pygame.Color(0, 0, 0))
        pos = vec2(pos) -vec2(text_render.get_size()) // 2 if centre else vec2(pos)
        self.app.screen.blit(text_render, pos + offset)
        text_render = font.render(text, True, pygame.Color(255, 255, 255))
        self.app.screen.blit(text_render, pos)

    # Отрисовка всех элиментов
    def draw(self):
        # Количество кругов
        self.blit(self.laps['font'], f'Круг {self.app.number_of_laps}/3',
                  self.laps['pos'], self.laps['offset'])

        # Время с начала гонки
        if self.app.state == 'running':
            self.blit(self.time['font'], f'{self.app.time:.2f} c',
                      self.time['pos'], self.time['offset'])

        # Скорость
        s, d, e = self.app.speed // 100, self.app.speed % 100 // 10, self.app.speed % 10
        self.blit(self.speed['font'], f'{s}{d}{e} км/ч',
                  self.speed['pos'], self.speed['offset'])

        # Сообщение по центру
        if self.app.state == 'beginning':
            self.blit(self.message['font'], f'{max(1, ceil(10 - self.app.time))}',
                      self.message['pos'], self.message['offset'], True)
        elif self.app.time < 1:
            self.blit(self.message['font'], 'ПОЕХАЛИ',
                      self.message['pos'], self.message['offset'], True)
