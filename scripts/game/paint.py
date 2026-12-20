"""Recolour cached body pixels while retaining glazing, tyres and light clusters."""
from functools import lru_cache
import numpy as np
import pygame
from scripts.preferences import settings

PAINTS = ('Заводской','Коралл','Лазурь','Лайм','Фиолетовый')
TONES = ((1,1,1),(255,76,45),(35,186,255),(150,242,65),(175,122,255))


@lru_cache(maxsize=256)
def tint(image, name, index):
    painted = image.copy()
    rgb = pygame.surfarray.pixels3d(painted)
    r,g,b = rgb.transpose(2,0,1).astype(float)
    if name == 'honda_civic_eg6':
        mask=(r>130)&(g<75)&(b<105)&~((r==255)&(g==38))
    elif name == 'mazda_rx-7':
        mask=(r>150)&(g>65)&(b<120)
    elif name in ('toyota_ae86','toyota_land_cruiser','nissan_skyline_r34'):
        mask=(np.maximum(r,b)-np.minimum(r,b)<42)&(g>103)
    elif name=='nissan_gt-r_r32':
        mask=(r>=55)&(b-r<33)&(b>r)&(g<180)
    elif name in ('subaru_impreza_gc8','honda_s2000'):
        mask=(b>90)&(b>g*1.35)&(b>r*1.6)
    elif name=='mitsubishi_evo_iii':
        mask=(g>30)&(b>r)&(g<130)
    elif name=='dodge_challenger':
        mask=(r>160)&(g>50)&(b<100)
    else:
        mask=(b>95)&(b>r*1.25)
    mask &= ~((r==240)&(g==230)&(b==140))
    light=np.maximum.reduce((r,g,b))[mask,None]/255
    if name=='mitsubishi_evo_iii':
        light*=1.8
    rgb[mask]=np.minimum(255,light*np.array(TONES[index]))
    return painted


def finish(image,name):
    idx=settings['paint']
    return tint(image,name,idx) if idx else image
