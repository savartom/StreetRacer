import pygame
from scripts.base_function import get_host_port

# Обновление клиента
CLIENT_UPDATE = pygame.USEREVENT + 1
# Конец старта
END_BEGINNING = pygame.USEREVENT + 2
# Конец заезда
END_GAME = pygame.USEREVENT + 3

# Короткое название для двумерного вектора
vec2 = pygame.math.Vector2

# Адрес сервера
HOST, PORT = get_host_port()
# Максимальное кол-во подключений
MAX_PLAYERS = 8

# Размеры экрана
WINDOW_SIZE = WINDOW_WIDTH, WINDOW_HEIGHT = vec2(600, 360)
# Центра экрана
CENTER = CENTER_WIDTH, CENTER_HEIGHT = WINDOW_SIZE // 2
# Смещение игрока на экране
PLAYER_OFFSET = CENTER_HEIGHT // 2 + 15

# Размер тайла на карте
TILE_SIZE = 219

# Событие: Движениe по диагонали
DIAGONAl_MOVE_EVENT = pygame.USEREVENT + 4

# Событие: Начало игры
WAITING = pygame.USEREVENT + 5

# Цвет фона
BG_COLOR = '#729809'
# Количество углов обзора
NUMBER_ANGLES = 360

CARS_ATTRIBUTES = {
    'subaru_impreza_gc8': dict(max_speed=3.73, reverse_speed=1.5, gas=.00184, brake=.00275,
                                slowdown=.00018, step_rotation_angle=.00238),
    'nissan_gt-r_r32': dict(max_speed=3.81, reverse_speed=1.5, gas=.00180, brake=.00264,
                            slowdown=.00019, step_rotation_angle=.00216),
    'honda_s2000': dict(max_speed=3.70, reverse_speed=1.4, gas=.00169, brake=.00274,
                        slowdown=.00016, step_rotation_angle=.00252),
    'honda_civic_eg6': dict(max_speed=3.54, reverse_speed=1.4, gas=.00172, brake=.00265,
                            slowdown=.00016, step_rotation_angle=.0026),
    'mazda_rx-7': dict(max_speed=3.72, reverse_speed=1.5, gas=.00175, brake=.0027, slowdown=.00018, step_rotation_angle=.00245),
    'mitsubishi_evo_iii': dict(max_speed=3.65, reverse_speed=1.6, gas=.0018, brake=.0028, slowdown=.00019, step_rotation_angle=.00235),
    'toyota_ae86': dict(max_speed=3.52, reverse_speed=1.4, gas=.00175,
                        brake=.0026, slowdown=.00016, camera_rotation_angle=.001,
                        step_rotation_angle=.00265),
    'ford_f-150': {
        'max_speed': 3.32,
        'reverse_speed': 1.2,
        'gas': 0.00149,
        'brake': 0.002,
        'slowdown': 0.0002,
        'camera_rotation_angle': 0.001,
        'step_rotation_angle': 0.003,
    },
    'toyota_land_cruiser': {
        'max_speed': 3.41,
        'reverse_speed': 1.4,
        'gas': 0.00157,
        'brake': 0.002,
        'slowdown': 0.0002,
        'camera_rotation_angle': 0.001,
        'step_rotation_angle': 0.0026,
    },
    'hyundai_creta': {
        'max_speed': 3.44,
        'reverse_speed': 1.5,
        'gas': 0.00160,
        'brake': 0.002,
        'slowdown': 0.0002,
        'camera_rotation_angle': 0.001,
        'step_rotation_angle': 0.0024,
    },
    'dodge_challenger': {
        'max_speed': 3.55,
        'reverse_speed': 1.8,
        'gas': 0.00165,
        'brake': 0.002,
        'slowdown': 0.0002,
        'camera_rotation_angle': 0.001,
        'step_rotation_angle': 0.0022,
    },
    'nissan_skyline_r34': {
        'max_speed': 3.6,
        'reverse_speed': 1.6,
        'gas': 0.0016,
        'brake': 0.002,
        'slowdown': 0.0002,
        'camera_rotation_angle': 0.001,
        'step_rotation_angle': 0.0018,
    },
    'lamborghini_aventador': {
        'max_speed': 4,
        'reverse_speed': 2,
        'gas': 0.002,
        'brake': 0.004,
        'slowdown': 0.0002,
        'camera_rotation_angle': 0.001,
        'step_rotation_angle': 0.0016,
    },
}

# Словарь словарей объектов
STACKED_SPRITE_ATTRIBUTES = {
    **{name: dict(number_layers=12,scale=2,y_offset=0,mask_layer=4,color=color,procedural=True)
       for name,color in [('subaru_impreza_gc8','#2163e8'),('nissan_gt-r_r32','#606675'),
                          ('honda_s2000','#275090')]},
    **{name: dict(path=f'data/images/cars/{name}.png', number_layers=11, scale=2,
                  y_offset=0, mask_layer=4, color=color)
       for name,color in [('mazda_rx-7','#ffcf22'),('mitsubishi_evo_iii','#53546b')]},
    **{name: dict(path=f'data/images/objects/{name}.png', number_layers=layers,
                  scale=4,y_offset=-layers*2,mask_layer=0)
       for name,layers in [('tower',34),('hotel',34),('frost',40)]},
    **{kind: dict(path=f'data/images/objects/{kind}.png', number_layers=n,
                  scale=scale, y_offset=-n*scale//2, mask_layer=0)
       for kind,n,scale in [('pine',40,4),('tent',24,4),('rock',10,3),
                            ('flag',22,4),('tire',8,3),('cone',12,3)]},
    'sakura': dict(path='data/images/objects/sakura.png', number_layers=33,
                   scale=4,y_offset=-66,mask_layer=0),
    'honda_civic_eg6': dict(path='data/images/cars/honda_civic_eg6.png', number_layers=11,
                            scale=2,y_offset=0,mask_layer=5,color='#ef3346'),
    'toyota_ae86': dict(path='data/images/cars/toyota_ae86.png', number_layers=12,
                        scale=2, y_offset=0, mask_layer=4, color='#f7f3e5'),
    'dodge_challenger': {
        'path': 'data/images/cars/dodge_challenger.png',
        'number_layers': 10,
        'scale': 2,
        'y_offset': 0,
        'outline': False,
        'mask_layer': 5,
        'color': '#ff7501',
    },
    'nissan_skyline_r34': {
        'path': 'data/images/cars/nissan_skyline_r34.png',
        'number_layers': 10,
        'scale': 2,
        'y_offset': 0,
        'outline': False,
        'mask_layer': 5,
        'color': '#acacac',
    },
    'hyundai_creta': {
        'path': 'data/images/cars/hyundai_creta.png',
        'number_layers': 11,
        'scale': 2,
        'y_offset': 0,
        'outline': False,
        'mask_layer': 3,
        'color': '#2f89f1',
    },
    'ford_f-150': {
        'path': 'data/images/cars/ford_f-150.png',
        'number_layers': 11,
        'scale': 2,
        'y_offset': 0,
        'outline': False,
        'mask_layer': 2,
        'color': '#4e74c6',
    },
    'toyota_land_cruiser': {
        'path': 'data/images/cars/toyota_land_cruiser.png',
        'number_layers': 13,
        'scale': 2,
        'y_offset': 0,
        'outline': False,
        'mask_layer': 4,
        'color': '#dbd9f7',
    },
    'lamborghini_aventador': {
        'path': 'data/images/cars/lamborghini_aventador.png',
        'number_layers': 9,
        'scale': 2,
        'y_offset': 0,
        'outline': False,
        'mask_layer': 1,
        'color': '#5521ff',
    },
    **{kind: dict(path=f'data/images/objects/{kind}.png', number_layers=37,
                 scale=4, y_offset=-68, mask_layer=1)
       for kind in ('birch', 'oak', 'maple')},
}

MAP_ATTRIBUTES = {
    'green_forest': {
        'path': 'data/maps/green_forest',
        'scale': 4,
        'minimap_scale': 0.25,
        'number_of_laps': 3,
        'background': '#639809',
        'number_layers': 8,
        'checkpoints': [(11.5, 17), (16, 1), (8, 4), (1, 10)],
        'finish_line': [1, 13.6],
        'objects': ['birch', 'oak', 'oak', 'maple'],
        'barrier_mask_layer': -1,
        'barriers': [0, 2, 4, 6, 8, 17, 18, 20, 22, 24, 26, 35, 36, 37, 38, 39, 40, 41],
        'barriers_2x2': [0, 2, 4, 6, 18, 20, 22, 24],
        'player_position': [(0.825, 13.22), (1.175, 12.80),
                            (0.825, 12.22), (1.175, 11.80),
                            (0.825, 11.22), (1.175, 10.80),
                            (0.825, 10.22), (1.175, 9.80),],
    }
}
