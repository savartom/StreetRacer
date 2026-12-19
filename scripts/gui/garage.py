from scripts.game.dynamics import PROFILES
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
    routes = [('green_forest', 'Green Forest'), ('playground', 'Полигон'), ('circuit', 'Тестовое кольцо')]
    from scripts.game.opponents import SAVE
    routes.extend([('duel', 'Кольцо + бот'), ('ghost', 'Кольцо + тень')])
    selection = SAVE / 'route.txt'
    last = selection.read_text() if selection.exists() else ''
    route = next((i for i, item in enumerate(routes) if item[0] == last), 0)
    selector = pygame.Rect(300, 137, 600, 56)
    background = BackgroundLobby(90, [pygame.Color('#262B44'), pygame.Color('#181425')])
    preview = pygame.Surface((300, 300))
    title = need_font(48)
    font = need_font(26)
    buttons = [ButtonEllipse('grey', pos, label, font, '#00416a', 'white')
               for pos, label in [((240, 345), 'Назад'), ((960, 345), 'Далее'),
                                  ((600, 575), 'Старт')]]
    model = Platform(preview, cache, selected)
    hint = font.render('A/D  авто    Tab  трасса    Enter  старт    Esc  меню', True, 'white')
    while True:
        background.draw(screen)
        label = title.render(cars[index].replace('_', ' ').upper(), True, 'white')
        screen.blit(label, label.get_rect(center=(600, 77)))
        pygame.draw.rect(screen, '#00416a', selector, border_radius=8)
        text = font.render('<   ' + routes[route][1] + '   >', True, 'white')
        screen.blit(text, text.get_rect(center=selector.center))
        model.run()
        screen.blit(preview, (450, 195))
        drive = PROFILES[cars[index]].drive
        tag = font.render(drive, True, '#facc58')
        screen.blit(tag, tag.get_rect(center=(600, 497)))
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
                if selector.collidepoint(event.pos):
                    key = pygame.K_TAB if event.pos[0] >= 600 else pygame.K_UP
                for button, action in zip(buttons, (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_RETURN)):
                    if button.rect.collidepoint(event.pos):
                        key = action
            if key in (pygame.K_TAB, pygame.K_UP, pygame.K_DOWN):
                route = (route + (-1 if key == pygame.K_UP else 1)) % len(routes)
            if key == pygame.K_ESCAPE:
                return cars[index]
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                SAVE.mkdir(parents=True, exist_ok=True)
                selection.write_text(routes[route][0])
                play(None, cache, cars[index], routes[route][0])
                return cars[index]
            if key in (pygame.K_a, pygame.K_LEFT, pygame.K_d, pygame.K_RIGHT):
                direction = -1 if key in (pygame.K_a, pygame.K_LEFT) else 1
                index = (index + direction) % len(cars)
                model = Platform(preview, cache, cars[index])
        clock.tick(60)
