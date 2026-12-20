"""Layered pixel panorama for the main menu."""
from math import sin
import random
import pygame as pg


class Overlook:
    def __init__(self):
        self.frame = pg.Surface((320,360))
        self.output = pg.Surface((640,720))
        self.scene = pg.Surface((320,204))
        self.ridges = []
        rng = random.Random(86)
        self.rain = [(rng.random()*320,rng.random()*320,rng.uniform(100,270),
                      rng.uniform(12,48),rng.random()*6.28) for _ in range(155)]
        for k in range(3):
            ridge = pg.Surface((640,204),pg.SRCALPHA)
            for x in range(640):
                t = x*6.283185/640
                y = int(100+34*k+20*sin(3*t+k)+10*sin(7*t)+5*sin(13*t)+rng.randrange(3))
                color = ('#685679','#424565','#232e4a')[k]
                ridge.fill(color,(x,y,1,204-y))
                if k==2 and x%5==0:
                    h = rng.randrange(6,23)
                    pg.draw.polygon(ridge,color,[(x-5,y+4),(x,y-h),(x+5,y+4)])
            self.ridges.append(ridge)

    def draw(self, screen, weather):
        t = pg.time.get_ticks()*.001
        sky = self.scene
        night = weather & 1
        top,base = ('#111a35','#60629e') if night else ('#45487f','#ffac76')
        for y in range(0,204,4):
            sky.fill(pg.Color(top).lerp(base,min(1,y/124)),(0,y,320,4))
        pg.draw.circle(sky,'#d0edff' if night else '#ffe090',(217,76),29)
        for k,layer in enumerate(self.ridges):
            offset = int(t*(2+3*k))%640
            sky.blit(layer,(-offset,0))
            sky.blit(layer,(640-offset,0))
        if night or weather & 2:
            sky.fill((128,158,198) if night else (170,192,218),special_flags=pg.BLEND_RGB_MULT)
        if weather & 4:
            sky.fill((49,57,65) if night else (98,106,114),special_flags=pg.BLEND_RGB_ADD)
        frame = self.frame
        frame.fill('#18253b')
        frame.blit(sky,(0,0))
        for y,color in [(201,'#8596ae'),(204,'#313e59'),(207,'#667792')]:
            frame.fill(color,(0,y,320,3))
        for x in range(-48,350,48):
            frame.fill('#ffc27e',(x-int(t*14)%48,202,9,3))
        # Road markings scroll past the mountain overlook.
        for x in range(-96, 352, 96):
            frame.fill('#61718a',(x-int(t*46)%96,274,53,4))
        frame.fill('#424f66',(0,339,320,5))
        if weather & 2:
            for x,y,speed,wind,phase in self.rain:
                x = (x-t*wind+7*sin(t*1.7+phase))%320
                y = (y+t*speed)%370-8
                pg.draw.line(frame,'#9bafbf' if speed>205 else '#657692',
                             (x,y),(x-wind/24,y+speed/40))
        pg.transform.scale(frame,self.output.get_size(),self.output)
        screen.blit(self.output,(560,0))
