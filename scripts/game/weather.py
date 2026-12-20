"""Low-resolution lighting in road coordinates, composited before the HUD."""
import math
import numpy as np
import pygame as pg


class Lighting:
    def __init__(self, width):
        self.mask = pg.Surface((width,360))
        self.grid = pg.Surface((width//6,60))
        self.x = np.linspace(-width/2,width/2,width//6,dtype=np.float32)
        self.rows = np.linspace(0,359,60).round().astype(int)
        self.rgb = np.empty((60,width//6,3),dtype=np.uint8)

    def apply(self, target, app, projection):
        wet = app.weather & 2
        if app.weather & 1:
            if projection.grade:
                scale,y = projection.table[self.rows].astype(np.float32).T
                x = self.x*scale[:,None]
                y = y[:,None]
            else:
                y = projection.y[self.rows]
                x = self.x/(1+projection.k*(self.rows[:,None].astype(np.float32)-265))
            angle = math.radians(app.player.rot)-app.camera.angle
            c,s = math.cos(angle),math.sin(angle)
            forward = -s*x-c*y
            across = abs(c*x-s*y)
            # Two overlapping beams, soft edges and a dim pool around the body.
            depth = np.maximum(0,forward-22)
            spread = 13+.49*depth
            beam = np.clip(1.65-1.6*((across-11)/spread)**2,0,1)
            beam *= np.clip((forward-12)/32,0,1)*np.clip(1.43-depth/(540 if wet else 710),0,1)
            pool = np.clip(1.3-(x*x+y*y)/9500,0,1)*.68
            light = np.maximum(pool,beam)
            for i,(base,gain) in enumerate(((47,208),(60,186),(99,108))):
                self.rgb[:,:,i] = base+light*gain
            pg.surfarray.blit_array(self.grid,self.rgb.transpose(1,0,2))
            pg.transform.smoothscale(self.grid,target.get_size(),self.mask)
            target.blit(self.mask,(0,0),special_flags=pg.BLEND_RGB_MULT)
        elif wet:
            self.mask.fill((174,199,227))
            target.blit(self.mask,(0,0),special_flags=pg.BLEND_RGB_MULT)
        if wet:
            t = app.time + (0 if app.state == "beginning" else app.countdown)
            width = target.get_width()
            for i,(x,y,v,drift,phase) in enumerate(app.effects.flakes):
                x = (x*width/600-(52+drift)*t)%width
                y = (y+(260+v*3)*t)%360
                if y>330 and i%3==0:
                    pg.draw.line(target,'#7c93a8',(x,y),(x+4,y))
                else:
                    pg.draw.line(target,'#a2bbcc' if i%4==0 else '#657e98',
                                 (x,y),(x-1,y+int(v/14)+2))
