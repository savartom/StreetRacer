from scripts import video
import pygame as pg
from scripts.game import exchange
from scripts.game.paint import PAINTS
from scripts.preferences import settings, save, WEATHER
from scripts.game.sound import cue, ambience
from scripts.settings import CARS_ATTRIBUTES
from scripts.base_function import need_font
from scripts.game.dynamics import PROFILES, SPEED_UNIT
from scripts.game.route_map import path as route_path, draw_route
from scripts.game.course import SPRINTS, DESCENTS, REVERSE
from functools import lru_cache
from scripts.game.opponents import SAVE, records, stamp
from scripts.gui.platform_car import Platform

TRACKS = {'pass':'Серпантин', 'winter':'Снежный перевал', 'haruna':'Перевал Харуна',
          'iroha':'Ирохадзака'}
MODES = {'personal':'Тень машины', 'overall':'Тень лидера', 'solo':'Без тени'}
ROUTE_LABELS = {**TRACKS, 'winter_up':'Снег обр.', 'haruna_up':'Харуна вверх', 'iroha_up':'Ироха вверх'}
GOLD = '#ffd36e'
ICE = '#86eedb'


@lru_cache(maxsize=None)
def distance(route):
    pts = route_path(route)[0]
    return sum(a.distance_to(b) for a,b in zip(pts,pts[1:]))/16000


def performance(name):
    spec = CARS_ATTRIBUTES[name]
    top = spec['max_speed'] * SPEED_UNIT * 3.6 / 16
    accel = (spec['gas']-spec['slowdown'])*1000*SPEED_UNIT/16
    decel = (max(spec['brake'],.0025)+spec['slowdown'])*1000*SPEED_UNIT/16
    return round(top), 100/3.6/accel, (100/3.6)**2/(2*decel)


@lru_cache(None)
def sector_map(route, height=132, width=540):
    pts = route_path(route)[0]
    if route in DESCENTS:
        pts = [pg.Vector2(p.y,-p.x) for p in pts]
    xs,ys = zip(*pts)
    scale = min((width-26)/(max(xs)-min(xs)),(height-18)/(max(ys)-min(ys)))
    center = pg.Vector2(min(xs)+max(xs),min(ys)+max(ys))/2
    pts = [(p-center)*scale+pg.Vector2(width/2,height/2) for p in pts]
    img = pg.Surface((width,height))
    img.fill('#18283c')
    draw_route(img,route,pts,3 if route in DESCENTS else 2)
    return img


def rivals(route, weather, table):
    choices = {car: exchange.run(route, car, frames, 'Мой', weather)
               for car, frames in table.items()}
    for path in sorted(exchange.INBOX.glob('*.srghost')):
        try:
            run = exchange.load(path)
        except (ValueError, OSError, RecursionError):
            continue
        if run['track'] == route and run['weather'] == weather:
            choices[path.name] = run
    return choices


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
    route = route if route in ROUTE_LABELS else 'pass'
    def refresh(mode):
        table = records(route,weather=settings['weather'])
        choices = rivals(route,settings['weather'],table)
        if mode not in MODES and mode not in choices:
            mode = 'personal'
        return table, choices, mode

    table, choices, mode = refresh(mode)
    preview = pg.Surface((300,300))
    model = Platform(preview, cache, selected)
    focus = 0
    rows = [pg.Rect(55,145+i*76,525,68) for i in range(4)]
    rows += [pg.Rect(55,449,258,68),pg.Rect(322,449,258,68)]
    start = pg.Rect(55,542,525,76)
    while True:
        ambience(0)
        screen.fill('#111b2c')
        for x in range(0,1200,36):
            for y in range(2):
                if (x//36+y)%2:
                    screen.fill('#25354c',(x, y*36,36,36))
        text('STREET RACER',55,91,30)
        mountain = route in DESCENTS
        base = route.removesuffix('_up')
        reverse = route != base
        badge = 'РЕАЛИЗМ' if mountain else 'АРКАДА'
        accent = GOLD if mountain else ICE
        screen.fill(accent,(370,87,210,43))
        text(badge,475,109,24,'#111b2c',True)
        direction = ('Подъём' if reverse else 'Спуск') if mountain else (
            ('Обратно' if reverse else 'Вперёд') if base=='winter' else 'Один круг')
        rival = choices.get(mode)
        label = 'Тень  '+rival['car'].replace('_',' ').upper() if rival else MODES[mode]
        labels = (TRACKS[base], label, selected.replace('_',' ').upper(),direction,
                  'Ночь' if settings['weather']&1 else 'День',('Ясно','Дождь','Туман')[settings['weather']//2])
        for i, rect in enumerate(rows):
            fixed = i==3 and base=='pass'
            pg.draw.rect(screen,'#26405a' if focus==i else '#1c2a42',rect)
            if i==focus:
                screen.fill(accent,(rect.x,rect.y,6,rect.h))
            title = ('ТРАССА','РЕЖИМ','АВТО','НАПРАВЛЕНИЕ','СВЕТ','ПОГОДА')[i]
            if i==1 and rival:
                title = rival['driver']+'   '+stamp(rival['frames'])
            text(title,rect.centerx,rect.y+16,18,accent,True)
            text(labels[i],rect.centerx,rect.y+45,20 if i==1 and rival else 24,'white',True)
            if not fixed:
                for x,s in [(rect.x+24,'<'),(rect.right-24,'>')]:
                    text(s,x,rect.centery,24,GOLD,True)
        pg.draw.rect(screen,GOLD,start)
        text('СТАРТ    ENTER',*start.center,30,'#182437',True)
        model.run()

        screen.fill('#1c2a42',(627,82,540,212))
        screen.blit(pg.transform.scale(preview,(172,172)),(648,82))
        text(PROFILES[selected].drive,732,272,18,GOLD,True)
        text('C  /  '+PAINTS[settings['paint']],981,275,18,ICE,True)
        top, sprint, stop = performance(selected)
        if route in DESCENTS:
            from scripts.game.descent import stats
            sprint,stop = stats(selected)
        for i,(label,value) in enumerate([('Максимум',f'{top} км/ч'),('0-100 км/ч',f'{sprint:.2f} с'),
                                          ('100-0 км/ч',f'{stop:.1f} м')]):
            text(label,839,111+47*i,18,ICE)
            text(value.replace('.',','),1002,110+47*i,20)
        length = f'{distance(route):.2f} км'.replace('.',',')
        if route in DESCENTS:
            screen.blit(sector_map(route,94),(627,306))
            text(length,642,416,20,GOLD)
            for x,title,color in [(790,'Спуск','#74f89a'),(904,'Подъём','#ff806b'),(1037,'Сектор',GOLD)]:
                pg.draw.circle(screen,color,(x,427),4)
                text(title,x+12,417,18,color)
        else:
            screen.blit(sector_map(route,154,192),(627,303))
            text(TRACKS[base],844,341,21,ICE)
            text(length,844,386,21,GOLD)
        text('РЕКОРДЫ ТРАССЫ',635,477,20,ICE)
        if not table:
            text('Нет записей',635,519,21)
        entries = list(table.items())
        anchor = mode if mode in table else selected
        rank = list(table).index(anchor) if anchor in table else 0
        start_row = max(0,min(rank-4,len(entries)-9))
        if len(entries)>9:
            text(f'{start_row+1}–{start_row+9} / {len(entries)}',987,477,18,GOLD)
        for i,(name,frames) in enumerate(entries[start_row:start_row+9]):
            y=505+i*21
            if name==mode:
                screen.fill('#31516b',(627,y,540,21))
            color=GOLD if start_row+i==0 else ICE if name==selected else 'white'
            text(f'{start_row+i+1}   '+name.replace('_',' ').upper(),635,y,18,color)
            text(stamp(frames),1050,y,18,color)
        text('Tab   поле     A / D   выбор     V   условия',55,638,18)
        text('Esc   меню     '+('G   выбрать тень' if choices else 'Нет теней для этих условий'),55,668,18,ICE)
        video.present()
        for event in video.events():
            if event.type==pg.QUIT:
                raise SystemExit
            base = route.removesuffix('_up')
            reverse = route != base
            key = event.key if event.type==pg.KEYDOWN else None
            if event.type==pg.MOUSEBUTTONDOWN and event.button==1:
                if pg.Rect(627,505,540,21*min(len(entries),9)).collidepoint(event.pos):
                    mode = entries[start_row+(event.pos[1]-505)//21][0]
                    focus = 1
                    cue('click',.3)
                    break
                if start.collidepoint(event.pos):
                    key=pg.K_RETURN
                for i,r in enumerate(rows):
                    if r.collidepoint(event.pos):
                        focus=i
                        key=pg.K_LEFT if event.pos[0]<r.centerx else pg.K_RIGHT
            if key == pg.K_g and choices:
                keys = list(choices)
                mode = keys[(keys.index(mode)+1)%len(keys)] if mode in choices else keys[0]
                focus = 1
                cue('click',.3)
            if key == pg.K_v:
                settings['weather']=(settings['weather']+1)%len(WEATHER)
                table, choices, mode = refresh(mode)
                save()
                cue('click',.3)
            if key == pg.K_c or (event.type==pg.MOUSEBUTTONDOWN and pg.Rect(841,255,318,38).collidepoint(event.pos)):
                settings['paint']=(settings['paint']+1)%len(PAINTS)
                save()
                cue('click',.3)
            if key==pg.K_ESCAPE:
                return selected
            if key in (pg.K_TAB,pg.K_UP,pg.K_DOWN):
                focus=(focus+(-1 if key==pg.K_UP else 1))%len(rows)
                if focus==3 and base=="pass":
                    focus=2 if key==pg.K_UP else 4
            if key in (pg.K_RETURN,pg.K_SPACE):
                SAVE.mkdir(parents=True,exist_ok=True)
                path.write_text(route+':'+mode)
                args = (route+':guest',choices[mode]) if mode in choices else (route+':'+mode,)
                if play(None,cache,selected,*args)=='garage':
                    table, choices, mode = refresh(mode)
                    break
                return selected
            if key in (pg.K_LEFT,pg.K_RIGHT,pg.K_a,pg.K_d):
                cue("click",.25)
                step=-1 if key in (pg.K_a,pg.K_LEFT) else 1
                def cycle(options, value):
                    names=list(options)
                    return names[(names.index(value)+step)%len(names)]
                if focus==0:
                    route=cycle(TRACKS,base)
                    if reverse and route in REVERSE:
                        route=REVERSE[route]
                    table, choices, mode = refresh(mode)
                elif focus==1:
                    mode=cycle([*MODES,*choices],mode)
                elif focus==2:
                    selected=cycle(CARS_ATTRIBUTES,selected)
                    settings['car']=selected
                    save()
                    model=Platform(preview,cache,selected)
                elif focus==3 and base in REVERSE:
                    route=base if reverse else REVERSE[base]
                    table, choices, mode = refresh(mode)
                elif focus in (4,5):
                    if focus==4:
                        settings['weather'] ^= 1
                    else:
                        settings['weather'] = (settings['weather']+2*step)%len(WEATHER)
                    table, choices, mode = refresh(mode)
                    save()
        clock.tick(60)
