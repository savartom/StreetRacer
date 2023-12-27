import pygame
import sys
import os

pygame.init()
size = width, height = 800, 600
screen = pygame.display.set_mode(size)
FPS = 30
start_fon = pygame.sprite.Group()


def load_image(name, colorkey=None):
    fullname = os.path.join('data', 'images', name)
    if not os.path.isfile(fullname):
        print(f'Файл с изображением {fullname} не найден')
        sys.exit()
    image = pygame.image.load(fullname)
    if colorkey is not None:
        image = image.convert()
        if colorkey == -1:
            colorkey = image.get_it((0, 0))
        image.set_colorkey(colorkey)
    else:
        image = image.convert_alpha()

    return image


def load_font(name):
    fullname = os.path.join('data', 'fonts', name)
    if not os.path.isfile(fullname):
        print(f'Файл {fullname} не найден')
        sys.exit()

    return fullname


class AnimatedSprite(pygame.sprite.Sprite):
    def __init__(self, sheet, columns, rows, x, y):
        super().__init__(start_fon)
        self.frames = []
        self.cut_sheet(sheet, columns, rows)
        self.cur_frame = 0
        self.image = self.frames[self.cur_frame]
        self.rect = self.rect.move(x, y)

    def cut_sheet(self, sheet, columns, rows):
        self.rect = pygame.Rect(0, 0, sheet.get_width() // columns,
                                sheet.get_height() // rows)
        for j in range(rows):
            for i in range(columns):
                frame_location = (self.rect.w * i, self.rect.h * j)
                self.frames.append(sheet.subsurface(pygame.Rect(
                    frame_location, self.rect.size)))

    def update(self):
        self.cur_frame = (self.cur_frame + 1) % len(self.frames)
        self.image = self.frames[self.cur_frame]


def terminate():
    pygame.quit()
    sys.exit()


def draw_text(text, coord_y, size_font):
    font = pygame.font.Font(load_font('Gameplay.ttf'), size_font)
    draw_line = font.render(text, True, pygame.Color('white'))
    line_rect = draw_line.get_rect()
    line_rect.top = coord_y
    line_rect.x = width // 2 - draw_line.get_width() // 2
    screen.blit(draw_line, line_rect)


def start_screen():
    clock = pygame.time.Clock()
    name = 'Speed Racer'
    label = 'Чтобы начать, нажмите любую кнопку.'
    coord_y_name = 250
    coord_y_label = 550
    AnimatedSprite(load_image('wallpaper.png'), 6, 8, 0, 0)
    font = pygame.font.Font(load_font('Gameplay.ttf'), 46)
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                terminate()
            if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                return True
        start_fon.update()
        start_fon.draw(screen)
        draw_text(name, coord_y_name, 46)
        draw_text(label, coord_y_label, 28)
        pygame.display.flip()
        clock.tick(FPS)
