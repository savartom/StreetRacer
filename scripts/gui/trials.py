"""Race results, local film library and playback without physics or record writes."""
from functools import lru_cache
from pathlib import Path
from math import radians
import pygame as pg
from scripts import video
from scripts.base_function import need_font
from scripts.gui.garage import ROUTE_LABELS as TRACKS, distance, sector_map
from scripts.preferences import settings, save, WEATHER
from scripts.game.opponents import stamp
from scripts.game import exchange as ex
from scripts.game.effects import Effects

MINT='#86eedb'
GOLD='#ffd36e'
NAVY='#111b2c'
PANEL='#1c2a42'
screen=video.screen
font=lru_cache(None)(need_font)


def text(value,x,y,size=21,color='white',center=False):
    image=font(size).render(value,True,color)
    screen.blit(image,image.get_rect(center=(x,y)) if center else (x,y))


def button(rect,title,active):
    screen.fill(GOLD if active else PANEL,rect)
    text(title,*rect.center,21,NAVY if active else 'white',True)


def elapsed(ticks):
    return stamp(range(ticks+1))


def replay(app,frames):
    from scripts.game.sound import ambience
    ambience(app.weather)
    try:
        _playback(app,frames)
    finally:
        ambience(0)


def _playback(app,frames):
    app.notice_until=0
    app.state='replay'
    app.effects=Effects()
    if app.opponent and app.opponent.car:
        app.opponent.car.kill()
    car=app.player
    clock=pg.time.Clock()
    cursor=angle=0
    duration=stamp(frames)
    speed=1.
    paused=False
    while True:
        dt=min(.1,clock.tick(120)/1000)
        for e in video.events():
            if e.type==pg.QUIT:
                raise SystemExit
            if e.type!=pg.KEYDOWN:
                continue
            if e.key==pg.K_ESCAPE:
                return
            if e.key==pg.K_SPACE:
                if cursor>=len(frames)-1:
                    cursor=0
                paused=not paused
            if e.key in (pg.K_LEFT,pg.K_RIGHT):
                cursor+=600 if e.key==pg.K_RIGHT else -600
            if e.key in (pg.K_UP,pg.K_DOWN,pg.K_w,pg.K_s):
                speed=max(.25,min(4.,speed*(2 if e.key in (pg.K_UP,pg.K_w) else .5)))
            if e.key==pg.K_HOME:
                angle=cursor=0
        keys=pg.key.get_pressed()
        angle+=dt*2*(keys[pg.K_d]-keys[pg.K_a])
        cursor=max(0,min(len(frames)-1,cursor+(0 if paused else dt*120*speed)))
        if cursor>=len(frames)-1:
            paused=True
        i=int(cursor)
        f=frames[i]
        car.pos.update(*f[:2])
        car.rot=f[2]
        car.braking=len(f)>3 and f[3]
        car.camera_angle=radians(car.rot)+angle
        if hasattr(app.scene,'descent'):
            app.scene.descent.locate(car.pos)
        app.time=i/120
        state='Пауза' if paused else f'x{speed:g}'
        app.replay_label=f'{elapsed(i)} / {duration}   {state}    Пробел    < > 5с    W S темп    A D камера    Esc'
        app.render()


def export(data,driver):
    try:
        ex.store(dict(data,driver=driver.strip() or 'Игрок'),ex.OUT)
        return 'Сохранено в data/local/exports'
    except OSError:
        return 'Не удалось сохранить файл'


def results(app):
    ghost=app.opponent
    frames=ghost.frames
    data=ex.run(app.map_name,app.player.name,frames,weather=app.weather)
    times=ghost.sectors()
    ref=ghost.sectors(True)
    rows=[pg.Rect(54+i*276,576,260,62) for i in range(4)]
    choice=0
    note=''
    clock=pg.time.Clock()
    while True:
        screen.fill(NAVY)
        screen.blit(sector_map(app.map_name),(602,24))
        text('ФИНИШ',56,44,40,GOLD)
        text(WEATHER[app.weather],320,57,22,MINT)
        text(TRACKS[app.map_name]+'   /   '+app.player.name.upper().replace('_',' '),56,109,18,MINT)
        text(stamp(frames),55,163,66)
        text(ghost.record if 'Рекорд' in ghost.record else 'Результат заезда',56,256,23,MINT)
        old=ghost.personal
        if old:
            text('Личный  '+stamp(old)+f'    {(len(frames)-len(old))/120:+.2f} с',56,306)
        for j,(key,value) in enumerate([('Максимум',f'{ghost.peak} км/ч'),
                ('Средняя',f'{distance(app.map_name)*3600*120/max(1,len(frames)-1):.1f} км/ч'),
                ('Сильные удары',str(app.effects.hits)),('Занос',f'{ghost.drift_ticks/120:.1f} с')]):
            text(key,56,380+44*j,22,MINT)
            text(value,338,380+44*j,22)
        for x,title in [(618,'СЕКТОР'),(765,'ВРЕМЯ'),(955,'К ТЕНИ')]:
            text(title,x,179,21,MINT)
        for j,t in enumerate(times):
            y=234+61*j
            screen.fill(PANEL,(602,y-12,540,53))
            text(str(j+1),628,y,21,GOLD)
            text(elapsed(t),765,y)
            if ref:
                diff=(t-ref[j])/120
                text(f'{diff:+.2f} с',955,y,21,MINT if diff<=0 else '#ff806b')
        if ghost.best:
            text(f'К тени за весь заезд   {(len(frames)-len(ghost.best))/120:+.2f} с',615,496,21,GOLD)
        for j,title in enumerate(('Заново','Повтор','Экспорт','Гараж')):
            button(rows[j],title,j==choice)
        text(note or 'Влево/вправо  выбор     Enter  открыть     Esc  гараж',55,662,19,MINT)
        video.present()
        clock.tick(60)
        for e in video.events():
            if e.type==pg.QUIT:
                raise SystemExit
            key=e.key if e.type==pg.KEYDOWN else None
            if e.type==pg.MOUSEBUTTONDOWN and e.button==1:
                for j,r in enumerate(rows):
                    if r.collidepoint(e.pos):
                        choice,key=j,pg.K_RETURN
            if key==pg.K_ESCAPE:
                return 'garage'
            if key in (pg.K_LEFT,pg.K_RIGHT):
                choice=(choice+(1 if key==pg.K_RIGHT else -1))%4
            if key==pg.K_RETURN:
                if choice==0:
                    return 'retry'
                if choice==1:
                    hits=app.effects.hits
                    replay(app,frames)
                    app.effects.hits=hits
                if choice==2:
                    note=export(data,settings['driver'])
                if choice==3:
                    return 'garage'


def library(cache,play):
    from scripts.game.application import App
    from scripts.game.sound import ambience
    ambience(0)
    items=sorted(ex.catalog())
    index=0
    note=''
    driver=settings['driver']
    editing=False
    clock=pg.time.Clock()
    while True:
        screen.fill(NAVY)
        text('ПОВТОРЫ',55,38,39,GOLD)
        text('Имя для экспорта   '+driver+('|' if editing else '   F2'),595,52,19,MINT)
        text('Перетащите файл .srghost сюда для импорта',55,107,21)
        offset=index//8*8
        if not items:
            text('Завершите заезд или импортируйте тень',600,330,24,MINT,True)
        for j,(track,n,car,name,path,local,weather) in enumerate(items[offset:offset+8]):
            y=158+j*50
            active=index==offset+j
            screen.fill(GOLD if active else PANEL,(55,y,1090,45))
            for x,value in [(70,TRACKS[track]),(289,WEATHER[weather]),(475,car.upper().replace('_',' ')),
                            (795,'Мой' if local else name),(992,elapsed(n-1))]:
                text(value,x,y+12,18,NAVY if active else 'white')
        text(note or f'{index+1 if items else 0} / {len(items)}    Экспорт в data/local/exports',55,574,18,MINT)
        text('Вверх/вниз  выбор    Enter  повтор    G  гонка с тенью    E  экспорт    Esc  назад',55,641,19)
        video.present()
        clock.tick(60)
        for e in video.events():
            if e.type==pg.QUIT:
                raise SystemExit
            if e.type==pg.DROPFILE:
                try:
                    path=Path(e.file)
                    if path.suffix.lower()!='.srghost':
                        raise ValueError
                    dest=ex.store(ex.load(path),ex.INBOX)
                    items=sorted(ex.catalog())
                    index=next(i for i,row in enumerate(items) if row[4]==dest)
                    note='Тень добавлена'
                except (ValueError,OSError,RecursionError,StopIteration):
                    note='Неверный файл или версия трассы'
                continue
            if e.type==pg.MOUSEBUTTONDOWN and 55<=e.pos[0]<1145 and 158<=e.pos[1]<558:
                j=offset+(e.pos[1]-158)//50
                if j<len(items):
                    index=j
            if e.type!=pg.KEYDOWN:
                continue
            k=e.key
            if editing:
                if k in (pg.K_RETURN,pg.K_ESCAPE):
                    if k==pg.K_RETURN:
                        settings['driver']=driver.strip() or 'Игрок'
                        save()
                    driver=settings['driver']
                    editing=False
                elif k==pg.K_BACKSPACE:
                    driver=driver[:-1]
                elif e.unicode.isalnum() or e.unicode in ' _-':
                    driver=(driver+e.unicode)[:12]
                continue
            if k==pg.K_F2:
                editing=True
                driver=''
                continue
            if k==pg.K_ESCAPE:
                return
            if not items:
                continue
            if k in (pg.K_UP,pg.K_DOWN):
                index=(index+(1 if k==pg.K_DOWN else -1))%len(items)
                note=''
            if k not in (pg.K_RETURN,pg.K_e,pg.K_g):
                continue
            track,_,car,_,path,local,_=items[index]
            try:
                data=ex.load(path,local)
            except (OSError,ValueError,RecursionError):
                note='Невозможно прочитать запись'
                continue
            if k==pg.K_e:
                note=export(data,driver if local else data['driver'])
            elif k==pg.K_g:
                play(None,cache,settings.get('car') or car,track+':guest',data)
                items=sorted(ex.catalog())
                index=max(0,min(index,len(items)-1))
            else:
                app=App(None,cache,car,False,0,track+':replay',data)
                app.opponent=None
                replay(app,data['frames'])
                app.renderer.texture=None
                del app
