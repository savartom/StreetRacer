"""Modal controls shared by the main menu and suspended races."""
import pygame as pg
from scripts.preferences import settings, save, volume
from scripts.game.sound import cue
from scripts.base_function import need_font

ITEMS = [('music','Музыка'),('engine','Двигатель'),('effects','Эффекты'),
         ('camera','Перспектива'),('detail','Детали окружения'),('fps','Показывать FPS'),
         ('cap','Лимит FPS'),('brake','Ручник'),('fullscreen','Полный экран'),('back','Назад')]


def panel(pause=False):
    screen=pg.display.get_surface()
    backdrop=screen.copy()
    backdrop.fill((68,77,98),special_flags=pg.BLEND_RGB_MULT)
    items = [('resume','Продолжить'),('options','Настройки'),
             ('retry','Заново'),('exit','Выйти из заезда')] if pause else ITEMS
    font, title = need_font(23),need_font(37)
    y0 = 360-len(items)*26
    rows = [pg.Rect(258,y0+i*52,684,46) for i in range(len(items))]
    selected=0
    clock=pg.time.Clock()
    while True:
        screen.blit(backdrop,(0,0))
        screen.fill('#111b2c',(228,y0-79,744,len(items)*52+101))
        screen.blit(title.render('ПАУЗА' if pause else 'НАСТРОЙКИ',True,'#86eedb'),(260,y0-62))
        for i,(key,name) in enumerate(items):
            rect=rows[i]
            screen.fill('#ffd36e' if i==selected else '#1c2a42',rect)
            color='#111b2c' if i==selected else 'white'
            screen.blit(font.render(name,True,color),(rect.x+20,rect.y+11))
            if key in settings:
                v=settings[key]
                if key=='brake':
                    v=pg.key.name(v).upper()
                elif isinstance(v,bool):
                    v='Да' if v else 'Нет'
                elif key!='cap':
                    v=str(v)+'%'
                img=font.render(f'<  {v}  >',True,color)
                screen.blit(img,img.get_rect(midright=(rect.right-18,rect.centery)))
        pg.display.flip()
        clock.tick(60)
        for event in pg.event.get():
            if event.type==pg.QUIT:
                raise SystemExit
            k=event.key if event.type==pg.KEYDOWN else None
            if event.type in (pg.MOUSEMOTION,pg.MOUSEBUTTONDOWN):
                row=next((i for i,r in enumerate(rows) if r.collidepoint(event.pos)),None)
                if row is None:
                    continue
                selected=row
                if event.type==pg.MOUSEBUTTONDOWN:
                    k=pg.K_LEFT if event.pos[0]<710 and not pause and items[row][0]!='back' else pg.K_RETURN
            if k in (pg.K_UP,pg.K_DOWN):
                selected=(selected+(1 if k==pg.K_DOWN else -1))%len(items)
            key=items[selected][0]
            if k==pg.K_ESCAPE:
                key='resume' if pause else 'back'
            elif k not in (pg.K_LEFT,pg.K_RIGHT,pg.K_RETURN):
                continue
            if pause and k in (pg.K_LEFT,pg.K_RIGHT):
                continue
            cue('click',.3)
            if key=='options':
                panel()
            elif key in ('back','resume','retry','exit'):
                save()
                return key
            else:
                delta=-1 if k==pg.K_LEFT else 1
                val=settings[key]
                if key in ('cap','brake'):
                    opts=(60,90,120,144,165,240) if key=='cap' else (pg.K_SPACE,pg.K_LSHIFT,pg.K_LCTRL)
                    settings[key]=opts[(opts.index(val)+delta)%len(opts)]
                elif isinstance(val,bool):
                    settings[key]=not val
                else:
                    settings[key]=max(0,min(100,val+5*delta))
                if key=='fullscreen':
                    pg.display.set_mode((1200,720),pg.FULLSCREEN|pg.SCALED if settings[key] else 0)
                volume()
