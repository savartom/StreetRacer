import pygame
from scripts.settings import CARS_ATTRIBUTES, DIAGONAl_MOVE_EVENT
from scripts.base_function import need_font
from scripts.gui.background import BackgroundLobby
from scripts.gui.button import ButtonEllipse
from scripts.gui.platform_car import Platform


def garage(cache, selected, play):
    screen = pygame.display.get_surface()
    clock = pygame.time.Clock()
    cars = list(CARS_ATTRIBUTES)
    index = cars.index(selected)
    background = BackgroundLobby(90, [pygame.Color('#262B44'), pygame.Color('#181425')])
    preview = pygame.Surface((300, 300))
    title = need_font(48)
    font = need_font(26)
    buttons = [ButtonEllipse('grey', pos, label, font, '#00416a', 'white')
               for pos, label in [((240, 345), 'Назад'), ((960, 345), 'Далее'),
                                  ((600, 575), 'Старт')]]
    model = Platform(preview, cache, selected)
    hint = font.render('A / D   выбор     Enter   старт     Esc   меню', True, 'white')
    while True:
        screen.blit(background.image, (-90, -360))
        label = title.render(cars[index].replace('_', ' ').upper(), True, 'white')
        screen.blit(label, label.get_rect(center=(600, 105)))
        model.run()
        screen.blit(preview, (450, 195))
        for button in buttons:
            button.hover()
            button.update(screen)
        screen.blit(hint, hint.get_rect(center=(600, 660)))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                raise SystemExit
            if event.type == DIAGONAl_MOVE_EVENT:
                background.update()
            key = event.key if event.type == pygame.KEYDOWN else None
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for button, action in zip(buttons, (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_RETURN)):
                    if button.rect.collidepoint(event.pos):
                        key = action
            if key == pygame.K_ESCAPE:
                return cars[index]
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                play(None, cache, cars[index])
                return cars[index]
            if key in (pygame.K_a, pygame.K_LEFT, pygame.K_d, pygame.K_RIGHT):
                direction = -1 if key in (pygame.K_a, pygame.K_LEFT) else 1
                index = (index + direction) % len(cars)
                model = Platform(preview, cache, cars[index])
        clock.tick(60)



