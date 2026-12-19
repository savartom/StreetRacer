import pygame as pg
from scripts.settings import CARS_ATTRIBUTES
from scripts.base_function import need_font
from scripts.game.dynamics import PROFILES
from scripts.game.opponents import SAVE, records, stamp
from scripts.gui.platform_car import Platform

TRACKS = {'pass': 'Серпантин', 'green_forest': 'Green Forest', 'circuit': 'Кольцо', 'playground': 'Полигон'}
MODES = {'personal': 'Тень машины', 'overall': 'Тень лидера', 'race': 'Три круга'}
GOLD = '#ffd36e'
ICE = '#86eedb'


def garage(cache, selected, play):
    screen = pg.display.get_surface()
    clock = pg.time.Clock()
    fonts = {n: need_font(n) for n in (18, 21, 24, 30, 38)}
    def text(s, x, y, size=21, color='white', center=False):
        img = fonts[size].render(s, True, color)
        screen.blit(img, img.get_rect(center=(x,y)) if center else (x,y))

    path = SAVE / 'route.txt'
    route, _, mode = path.read_text().partition(':') if path.exists() else ('pass','','personal')
    if route == 'ghost':
        mode = 'overall'
    route = route if route in TRACKS else 'circuit'
    mode = mode if mode in MODES else 'personal'
    table = records(route)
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
        text('Без лимита' if free else '3 круга' if mode=='race' else '1 круг   /   без контакта',55,478,21,ICE)
        pg.draw.rect(screen,GOLD,start)
        text('СТАРТ    ENTER',*start.center,30,'#182437',True)
        model.run()
        screen.blit(preview,(748,34))
        text(PROFILES[selected].drive,898,355,24,GOLD,True)
        text('РЕКОРДЫ ТРАССЫ',665,403,21,ICE)
        if not table:
            text('Нет записей' if not free else 'Свободная езда',665,458,21)
        for i,(name,frames) in enumerate(table.items()):
            y=442+i*29
            color=GOLD if i==0 else ICE if name==selected else 'white'
            text(f'{i+1}   '+name.replace('_',' ').upper(),665,y,18,color)
            text(stamp(frames),1010,y,18,color)
        text('Tab   поле       A / D   выбор       Esc   меню',55,663,18)
        pg.display.flip()
        for event in pg.event.get():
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
