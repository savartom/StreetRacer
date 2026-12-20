from scripts.game.sound import cue, ambience
from scripts.gui.garage import garage
import pygame
from scripts import video
from scripts.game.application import App
from scripts.gui.panel import panel
from scripts.preferences import settings
from scripts.base_function import need_font

clock = pygame.time.Clock()
screen = video.screen


def play(cache, name_car, map_name, rival=None):
    while True:
        if map_name.partition(':')[0].removesuffix('_up') in ('haruna','iroha','winter'):
            screen.fill('#111b2c')
            label = need_font(30).render('Подготовка трассы...',True,'#86eedb')
            screen.blit(label,label.get_rect(center=screen.get_rect().center))
            video.present()
        app = App(cache, name_car, settings['fps'], map_name, rival)
        result=app.run()
        if result != 'retry':
            return result
        del app


def main_menu(cache, name_car):
    from scripts.gui.overlook import Overlook
    backdrop = Overlook(cache)
    font = need_font(31)
    title = need_font(55)
    buttons = [pygame.Rect(85,242+i*90,465,70) for i in range(4)]
    selection = 0
    while True:
        ambience(0)
        screen.fill('#111b2c')
        backdrop.draw(screen,settings['weather'])
        for i in range(16):
            screen.fill('#86eedb',(86+i*24,72,12,10))
        screen.blit(title.render('STREET RACER', True, 'white'),(80,108))
        for i,(rect,label) in enumerate(zip(buttons,('В гараж','Повторы','Настройки','Выход'))):
            active = i==selection
            screen.fill('#ffd36e' if active else '#1c2a42',rect)
            screen.blit(font.render(label,True,'#111b2c' if active else 'white'),(rect.x+24,rect.y+18))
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
            if selection==0:
                name_car=garage(cache,name_car,play)
            elif selection==1:
                from scripts.gui.trials import library
                library(cache,play)
            elif selection==2:
                panel()
            elif selection==3:
                raise SystemExit
            break
        clock.tick(60)
        video.present()
