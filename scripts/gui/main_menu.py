from scripts.game.sound import cue
from scripts.gui.garage import garage
from scripts.gui.authorization import authorization
import json

from scripts import video
import pygame

from scripts.gui.button import ButtonEllipse, Arrow
from scripts.game.application import App
from scripts.gui.platform_car import Platform
from scripts.gui.panel import panel
from scripts.preferences import settings
from scripts.gui.background import BackgroundMain, BackgroundLobby
from scripts.settings import *
from scripts.base_function import *
from scripts.multiplayer.client import Client
from math import ceil


# Инициализируем pygame и создаём экран.
pygame.init()
clock = pygame.time.Clock()
size = width, height = WINDOW_SIZE * 2
video.initialize()
screen = video.screen
pygame.display.set_icon(load_image('logo.png'))

# Переменная, отвечающая за то, показывать ли фпс или нет.
FPS_COUNTER = False

# Уровень звука
SOUND = 100

pygame.time.set_timer(DIAGONAl_MOVE_EVENT, 50)


# Функция для запуска игры.
def play(client, cache, name_car, map_name='green_forest'):
    global FPS_COUNTER, SOUND
    # Создаем объект класса Арр и запускаем игровой цикл.
    while True:
        if map_name.partition(':')[0] in ('haruna','iroha','winter'):
            screen.fill('#111b2c')
            label = need_font(30).render('Подготовка трассы...',True,'#86eedb')
            screen.blit(label,label.get_rect(center=screen.get_rect().center))
            video.present()
        app = App(client, cache, name_car, settings['fps'], settings['music'], map_name)
        if app.run() != 'retry':
            break
        del app
    # После завершения игры возвращаемся в главное меню.


# Функция для запуска окна настроеек.
def options(cache, name_car):
    panel()


def lobby(client, cache, name_car):
    global SOUND, FPS_COUNTER
    # Устанавливаем таймер до начала игры.
    start_time = pygame.time.get_ticks() * 0.001
    # Задний фон.
    BACKGROUND = BackgroundLobby(90, [pygame.Color('#262B44'), pygame.Color('#181425')])
    # Получаем список машин и узнаем индекс текущей машинки.
    NAME_CARS = list(CARS_ATTRIBUTES.keys())
    CURRENT_CAR = NAME_CARS.index(name_car)
    # Загружаем нужные картинки для кнопок.
    LEFT = pygame.transform.scale(load_image('left.png'), (int(175 / 800 * WINDOW_WIDTH),
                                                           int(175 / 600 * WINDOW_HEIGHT)))
    RIGHT = pygame.transform.scale(load_image('right.png'), (int(175 / 800 * WINDOW_WIDTH),
                                                             int(175 / 600 * WINDOW_HEIGHT)))
    LEFT_HOVER = pygame.transform.scale(load_image('left_hover.png'),
                                        (int(175 / 800 * WINDOW_WIDTH),
                                         int(175 / 600 * WINDOW_HEIGHT)))
    RIGHT_HOVER = pygame.transform.scale(load_image('right_hover.png'),
                                         (int(175 / 800 * WINDOW_WIDTH),
                                          int(175 / 600 * WINDOW_HEIGHT)))
    # Создаем платформу для отображения выбранной машинки.
    DEMONSTRATION_SURFACE = pygame.Surface((300, 300))
    coor_x = width - 1.5 * LEFT.get_width() - DEMONSTRATION_SURFACE.get_width() // 2
    coor_y = height // 2
    d_height = DEMONSTRATION_SURFACE.get_height()
    d_width = DEMONSTRATION_SURFACE.get_width()
    DEMONSTRATION_RECT = DEMONSTRATION_SURFACE.get_rect(center=(coor_x, coor_y))
    demo_app = Platform(DEMONSTRATION_SURFACE, cache, NAME_CARS[CURRENT_CAR])
    # Создаем надписи.
    CAR_LABEl = need_font(40).render("Ваш автомобиль", True,
                                     pygame.Color('#ffffff'))
    CAR_RECT = CAR_LABEl.get_rect(center=(coor_x,
                                          coor_y - d_height // 2 - CAR_LABEl.get_height() // 2))
    LEFT_BUTTON = Arrow((width - 2 * LEFT.get_width() - d_width, height // 2),
                        LEFT, LEFT_HOVER)
    RIGHT_BUTTON = Arrow((width - LEFT.get_width(), height // 2),
                         RIGHT, RIGHT_HOVER)
    # Объединяем кнопки в соответствующие группы для дальнейшей работы над ними.
    arrows = [LEFT_BUTTON, RIGHT_BUTTON]
    with open(PROFILE if os.path.exists(PROFILE) else 'data/files/settings.json', 'r', encoding='utf-8') as file:
        name = json.load(file)['name'][0]
    client.update_name(name)
    # Вот сюда список игроков!!!
    players = list(map(lambda el: el['name'], client.players))
    time = client.options['time']
    message = ''
    if client.options['state'] == 'waiting' and time < 10 ** 9:
        message = f'начало через {time} секунд'
    # Для вычисления нужных размеров полей никнеймов игроков.
    EX_LABEL = need_font(33).render('W' * 20, True, pygame.Color('white'))
    while True:
        pygame.display.set_caption(f'Speed Racer')
        # Размещаем объекты на экране.
        BACKGROUND.draw(screen)
        screen.blit(DEMONSTRATION_SURFACE, DEMONSTRATION_RECT)
        screen.blit(CAR_LABEl, CAR_RECT)
        step_y = 40
        # Выводим список игроков.
        for el in players:
            LABEL_NAME = need_font(30).render(el, True, pygame.Color('white'))
            BG_LABEL = pygame.Surface((EX_LABEL.get_width(), EX_LABEL.get_height() + 20))
            BG_LABEL.fill('black')
            pygame.draw.rect(BG_LABEL, 'white', (0, 0, BG_LABEL.get_width(),
                                                 BG_LABEL.get_height()), 5)
            screen.blit(BG_LABEL, (60, step_y - 10))
            screen.blit(LABEL_NAME, (80, step_y))
            step_y += LABEL_NAME.get_height() + 40
        # Выводим сообщение сколько осталось до начала игры.
        message = ''
        if client.options['state'] == 'waiting' and time < 10 ** 9:
            message = f'начало через {time} секунд'
        MESSAGE = need_font(26).render(message, True, pygame.Color('#ffffff'))
        MESSAGE_RECT = MESSAGE.get_rect(center=(50 + MESSAGE.get_width() // 2, 650))
        screen.blit(MESSAGE, MESSAGE_RECT)
        # Запускаем цикл платформы для вращения демоверсии машинки.
        demo_app.run()
        # Обработка действий над кнопками.
        for button in arrows:
            button.hover()
            button.update(screen)
        # Просмотр событий.
        for event in video.events():
            if event.type == pygame.QUIT:
                client.exit_the_game()
                raise SystemExit
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    client.exit_the_game()
                    return NAME_CARS[CURRENT_CAR]
            # Движение заднего фона по диагонали.
            if event.type == DIAGONAl_MOVE_EVENT:
                BACKGROUND.update()
            if event.type == CLIENT_UPDATE:
                client.get_id()
                client.get_options()
                client.get_players()
                players = list(map(lambda el: el['name'], client.players))
            # Меняем текущую машинку в зависимости от нажатой клавиши или
            # кнопки на экране.
            if event.type == pygame.MOUSEBUTTONDOWN and event.button in [1, 3]:
                if LEFT_BUTTON.click():
                    CURRENT_CAR = (CURRENT_CAR - 1) % len(NAME_CARS)
                    demo_app = Platform(DEMONSTRATION_SURFACE, cache, NAME_CARS[CURRENT_CAR])
                if RIGHT_BUTTON.click():
                    CURRENT_CAR = (CURRENT_CAR + 1) % len(NAME_CARS)
                    demo_app = Platform(DEMONSTRATION_SURFACE, cache, NAME_CARS[CURRENT_CAR])
            if event.type == pygame.KEYDOWN:
                keys = pygame.key.get_pressed()
                if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                    CURRENT_CAR = (CURRENT_CAR - 1) % len(NAME_CARS)
                    demo_app = Platform(DEMONSTRATION_SURFACE, cache, NAME_CARS[CURRENT_CAR])
                if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                    CURRENT_CAR = (CURRENT_CAR + 1) % len(NAME_CARS)
                    demo_app = Platform(DEMONSTRATION_SURFACE, cache, NAME_CARS[CURRENT_CAR])
            if client.options['state'] == 'running':
                # Запускаем игру.
                play(client, cache, NAME_CARS[CURRENT_CAR])
                return NAME_CARS[CURRENT_CAR]
        time = client.options['time']
        clock.tick(60)
        video.present()


# Главное меню.
def main_menu(cache, name_car):
    global SOUND, FPS_COUNTER
    font = need_font(31)
    title = need_font(71)
    sub = need_font(20)
    buttons = [pygame.Rect(85,242+i*90,465,70) for i in range(4)]
    preview = pygame.Surface((300,300))
    model = Platform(preview, cache, name_car)
    selection = 0
    error = None
    while True:
        screen.fill('#111b2c')
        for row in range(13):
            for col in range(12):
                if (row+col)%2:
                    screen.fill('#233550',(560+col*72-row*16, row*72,72,72))
        for i in range(16):
            screen.fill('#86eedb',(86+i*24,72,12,10))
        screen.blit(title.render('STREET RACER', True, 'white'),(80,108))
        model.run()
        screen.blit(pygame.transform.scale(preview,(420,420)),(648,144))
        car=sub.render(name_car.replace('_',' ').upper(),True,'#86eedb')
        screen.blit(car,car.get_rect(center=(862,604)))
        for i,(rect,label) in enumerate(zip(buttons,('Одиночная','По сети','Настройки','Выход'))):
            active = i==selection
            screen.fill('#ffd36e' if active else '#1c2a42',rect)
            screen.blit(font.render(label,True,'#111b2c' if active else 'white'),(rect.x+24,rect.y+18))
        if error:
            screen.blit(error,(85,640))
        for event in video.events():
            if event.type==pygame.QUIT:
                raise SystemExit
            key=event.key if event.type==pygame.KEYDOWN else None
            if event.type in (pygame.MOUSEBUTTONDOWN,pygame.MOUSEMOTION):
                hovered=next((i for i,r in enumerate(buttons) if r.collidepoint(event.pos)),None)
                if hovered is None:
                    continue
                selection=hovered
                if event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
                    key=pygame.K_RETURN
            if key in (pygame.K_UP,pygame.K_DOWN):
                selection=(selection+(1 if key==pygame.K_DOWN else -1))%4
            if key != pygame.K_RETURN:
                continue
            cue('click',.3)
            error=None
            if selection==0:
                name_car=garage(cache,name_car,play)
                model=Platform(preview,cache,name_car)
            elif selection==1:
                if authorization():
                    try:
                        client = Client(None, (HOST, PORT))
                        pygame.time.set_timer(CLIENT_UPDATE, 100)
                        name_car = lobby(client, cache, name_car)
                    except (OSError, ValueError):
                        error = need_font(28).render('Нет связи с сервером', True, 'white')
                    finally:
                        pygame.time.set_timer(CLIENT_UPDATE, 0)
            elif selection==2:
                options(cache, name_car)
            elif selection==3:
                raise SystemExit
            break
        clock.tick(60)
        video.present()
