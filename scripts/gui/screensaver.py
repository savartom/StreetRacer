import pygame

from scripts import video
from scripts.base_function import load_image, need_font
from scripts.gui.overlook import Overlook

pygame.init()
video.initialize()
screen = video.screen
width, height = video.SIZE
pygame.display.set_caption('Street Racer')
pygame.display.set_icon(load_image('logo.png'))
FPS = 18


def draw_text(text, coord_y, size_font):
    # Получаем нужный шрифт нужного размера.
    font = need_font(size_font)
    # Рендерим наш текст.
    draw_line = font.render(text, True, '#ffdc82' if size_font>40 else '#f7fbff')
    outline = font.render(text, True, '#10192c')
    # Размещаем наш текст по указанным координатам.
    line_rect = draw_line.get_rect()
    line_rect.top = coord_y * height
    line_rect.x = width // 2 - draw_line.get_width() // 2
    for dx,dy in ((-3,0),(3,0),(0,-3),(0,3),(-2,-2),(2,-2),(-2,3),(2,3),(2,5)):
        screen.blit(outline,line_rect.move(dx,dy))
    screen.blit(draw_line, line_rect)


# Функция старта загрузочного экрана.
def start_screen():
    clock = pygame.time.Clock()
    name = 'Speed Racer'
    label = 'Чтобы начать, нажмите любую кнопку.'
    panorama = Overlook(None, width=600)
    while True:
        # Обработка событий
        for event in video.events():
            if event.type == pygame.QUIT:
                raise SystemExit
            if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                return True
        panorama.draw(screen, 0)
        draw_text(name, 1/6, 90)
        draw_text(label, .84, 34)
        video.present()
        clock.tick(FPS)
