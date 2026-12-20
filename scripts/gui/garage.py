from scripts import video
import pygame as pg
from scripts.game.paint import PAINTS
from scripts.preferences import settings, save
from scripts.game.sound import cue
from scripts.settings import CARS_ATTRIBUTES
from scripts.base_function import need_font
from scripts.game.dynamics import PROFILES, SPEED_UNIT
from scripts.game.course import ROUTES, SPRINTS
from functools import lru_cache
from scripts.game.opponents import SAVE, records, stamp
from scripts.gui.platform_car import Platform

TRACKS = {'pass':'Серпантин', 'winter':'Снежный перевал', 'haruna':'Перевал Харуна',
          'playground':'Полигон'}
MODES = {'personal':'Тень машины', 'overall':'Тень лидера'}
GOLD = '#ffd36e'
ICE = '#86eedb'


@lru_cache(maxsize=None)
def distance(route):
    course = ROUTES[route]
    pts = list(course.samples())
    if not course.sprint:
        pts.append(pts[0])
    else:
        # Count from the starting line to the finish, excluding grid and runoff.
        pts = pts[pts.index(pg.Vector2(course.points[1])):pts.index(pg.Vector2(course.points[-2]))+1]
    return sum(a.distance_to(b) for a,b in zip(pts,pts[1:]))/16000


def performance(name):
    spec = CARS_ATTRIBUTES[name]
    top = spec['max_speed'] * SPEED_UNIT * 3.6 / 16
    accel = (spec['gas']-spec['slowdown'])*1000*SPEED_UNIT/16
    decel = (max(spec['brake'],.0025)+spec['slowdown'])*1000*SPEED_UNIT/16
    return round(top), 100/3.6/accel, (100/3.6)**2/(2*decel)


def route_image(cache, route):
    course = ROUTES[route]
    img = pg.Surface((216,216))
    img.fill('#18283c')
    if route == 'haruna':
        # Read the long road in four successive strips, left to right.
        height = course.size/4
        scale = 188/height
        pts = list(course.samples())
        for column in range(4):
            strip = img.subsurface((column*54,24,54,188))
            img.blit(need_font(16).render(str(column+1),True,ICE),(column*54+21,3))
            offset = pg.Vector2((54-course.span*scale)/2,-column*188)
            pg.draw.lines(strip,'#e8ede7',False,[p*scale+offset for p in pts],2)
            if column in (0,3):
                gate = course.points[1 if column==0 else -2]
                pg.draw.circle(strip,ICE if column==0 else '#f57850',pg.Vector2(gate)*scale+offset,5)
        return img
    offset = course.map_offset(216)
    pts = [p*216/course.size+offset for p in course.samples()]
    pg.draw.lines(img, '#e8ede7', not course.sprint, pts, 2 if course.span else 4)
    if route=='playground':
        pg.draw.circle(img,GOLD,(89,99),30,2)
    if course.sprint:
        pg.draw.circle(img,'#f57850',pg.Vector2(course.points[-2])*216/course.size+course.map_offset(216),6)
    pg.draw.circle(img,ICE,pg.Vector2(course.points[int(course.sprint)])*216/course.size+course.map_offset(216),6)
    return img


def garage(cache, selected, play):
    screen = video.screen
    clock = pg.time.Clock()
    fonts = {n: need_font(n) for n in (18, 20, 21, 24, 30, 38)}
    def text(s, x, y, size=21, color='white', center=False):
        img = fonts[size].render(s, True, color)
        screen.blit(img, img.get_rect(center=(x,y)) if center else (x,y))

    path = SAVE / 'route.txt'
    route, _, mode = path.read_text().partition(':') if path.exists() else ('pass','','personal')
    if route == 'ghost':
        mode = 'overall'
    if route in ('meadow','amber'):
        route = 'haruna'
    route = route if route in TRACKS else 'pass'
    mode = mode if mode in MODES else 'personal'
    table = records(route)
    maps = {key: route_image(cache,key) for key in TRACKS}
    preview = pg.Surface((300,300))
    model = Platform(preview, cache, selected)
    focus = 0
    rows = [pg.Rect(55, 152+i*106, 525, 92) for i in range(3)]
    start = pg.Rect(55, 524, 525, 76)
    while True:
        screen.fill('#111b2c')
        for x in range(0,1200,36):
            for y in range(2):
                if (x//36+y)%2:
                    screen.fill('#25354c',(x, y*36,36,36))
        text('STREET RACER',55,86,38)
        text('ЗАЕЗД',423,96,24,ICE)
        free = route == 'playground'
        labels = (TRACKS[route], 'Свободно' if free else MODES[mode], selected.replace('_',' ').upper())
        for i, rect in enumerate(rows):
            pg.draw.rect(screen,'#26405a' if focus==i else '#1c2a42',rect)
            if i==focus:
                screen.fill(ICE, (rect.x,rect.y,6,rect.h))
            text(('ТРАССА','РЕЖИМ','АВТО')[i],rect.centerx,rect.y+20,18,ICE,True)
            text(labels[i],rect.centerx,rect.y+58,24,'white',True)
            if not (free and i==1):
                for x,s in [(rect.x+30,'<'),(rect.right-30,'>')]:
                    text(s,x,rect.centery,30,GOLD,True)
        detail = 'Свободная езда' if free else (
            'Спринт   /   без контакта' if route in SPRINTS else '1 круг   /   без контакта')
        text(detail,55,478,21,ICE)
        pg.draw.rect(screen,GOLD,start)
        text('СТАРТ    ENTER',*start.center,30,'#182437',True)
        model.run()
        screen.blit(maps[route],(632,118))
        length = 'Без маршрута' if free else f'{distance(route):.2f} км'.replace('.',',')
        text(length,740,357,21,GOLD,True)
        screen.blit(pg.transform.scale(preview,(244,244)),(898,99))
        text(PROFILES[selected].drive,920,357,20,GOLD,True)
        text('C  /  '+PAINTS[settings['paint']],1055,357,18,ICE,True)
        top, sprint, stop = performance(selected)
        if route == 'haruna':
            from scripts.game.descent import stats
            sprint,stop = stats(selected)
        screen.fill('#1c2a42',(627,382,540,76))
        for x,label,value in [(717,'Максимум',f'{top} км/ч'),(897,'0-100 км/ч',f'{sprint:.2f} с'),
                              (1077,'100-0 км/ч',f'{stop:.1f} м')]:
            text(label,x,403,18,ICE,True)
            text(value.replace('.',','),x,435,21,'white',True)
        text('РЕКОРДЫ ТРАССЫ',635,477,20,ICE)
        if not table:
            text('Нет записей' if not free else 'Свободная езда',635,519,21)
        for i,(name,frames) in enumerate(table.items()):
            y=509+i*23
            color=GOLD if i==0 else ICE if name==selected else 'white'
            text(f'{i+1}   '+name.replace('_',' ').upper(),635,y,18,color)
            text(stamp(frames),1050,y,18,color)
        text('Tab   поле       A / D   выбор       Esc   меню',55,663,18)
        video.present()
        for event in video.events():
            if event.type==pg.QUIT:
                raise SystemExit
            key = event.key if event.type==pg.KEYDOWN else None
            if event.type==pg.MOUSEBUTTONDOWN and event.button==1:
                if start.collidepoint(event.pos):
                    key=pg.K_RETURN
                for i,r in enumerate(rows):
                    if r.collidepoint(event.pos):
                        focus=i
                        key=pg.K_LEFT if event.pos[0]<r.centerx else pg.K_RIGHT
            if key == pg.K_c or (event.type==pg.MOUSEBUTTONDOWN and pg.Rect(961,341,209,34).collidepoint(event.pos)):
                settings['paint']=(settings['paint']+1)%len(PAINTS)
                save()
                cue('click',.3)
            if key==pg.K_ESCAPE:
                return selected
            if key in (pg.K_TAB,pg.K_UP,pg.K_DOWN):
                focus=(focus+(-1 if key==pg.K_UP else 1))%3
            if key in (pg.K_RETURN,pg.K_SPACE):
                SAVE.mkdir(parents=True,exist_ok=True)
                path.write_text(route+':'+mode)
                play(None,cache,selected,route if free else route+':'+mode)
                return selected
            if key in (pg.K_LEFT,pg.K_RIGHT,pg.K_a,pg.K_d):
                cue("click",.25)
                step=-1 if key in (pg.K_a,pg.K_LEFT) else 1
                def cycle(options, value):
                    names=list(options)
                    return names[(names.index(value)+step)%len(names)]
                if focus==0:
                    route=cycle(TRACKS,route)
                    table=records(route)
                elif focus==1 and not free:
                    mode=cycle(MODES,mode)
                elif focus==2:
                    selected=cycle(CARS_ATTRIBUTES,selected)
                    model=Platform(preview,cache,selected)
        clock.tick(60)
