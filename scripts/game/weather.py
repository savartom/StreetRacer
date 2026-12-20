"""Low-resolution lighting in road coordinates, composited before the HUD."""
import math
import numpy as np
import pygame as pg


class Lighting:
    def __init__(self, width):
        self.fog = pg.Surface((width,360),pg.SRCALPHA)
        self.fog_key = None
        self.haze = pg.Surface((width//4,90),pg.SRCALPHA)
        self.mask = pg.Surface((width,360))
        self.grid = pg.Surface((width//6,60))
        self.x = np.linspace(-width/2,width/2,width//6,dtype=np.float32)
        self.rows = np.linspace(0,359,60).round().astype(int)
        self.rgb = np.empty((60,width//6,3),dtype=np.uint8)

    def apply(self, target, app, projection, body=None):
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
            # Wide, short spill and a tighter pair of long-range beams.
            depth = np.maximum(0,forward-22)
            radius = 10+.205*depth
            axis = 10+.055*depth
            beam = np.exp(-((across-axis)/radius)**2)+np.exp(-((across+axis)/radius)**2)
            beam *= np.exp(-(depth/(355 if wet else 435))**2)
            spill = np.exp(-((across-11)/(17+.53*depth))**2-depth/110)
            if app.weather & 4:
                # Diffuse the near cutoff instead of projecting a bright arc on the fog.
                spill *= .26
                beam *= .75
                fade = np.clip((forward-10)/54,0,1)
                fade = fade*fade*(3-2*fade)
            else:
                fade = np.clip((forward-18)/20,0,1)
            light = (1-np.exp(-1.3*beam-1.6*spill))*fade
            for i,(base,gain) in enumerate(((15,204),(21,193),(42,156))):
                self.rgb[:,:,i] = base+light*gain
            pg.surfarray.blit_array(self.grid,self.rgb.transpose(1,0,2))
            pg.transform.smoothscale(self.grid,target.get_size(),self.mask)
            if body:
                mask,rect = body
                mask.to_surface(self.mask,dest=rect.topleft,setcolor=(108,123,155),unsetcolor=None)
                # A cooler, dimmer rear half, with reflected light near the bonnet.
                area = self.mask.subsurface(rect)
                pixels = pg.surfarray.pixels3d(area)
                u,v = np.ogrid[:rect.w,:rect.h]
                facing = -(u-rect.w/2)*s-(v-rect.h/2)*c
                shade = np.clip(.77+facing/90,.46,1.14)
                silhouette = pg.surfarray.array2d(mask.to_surface(unsetcolor=(0,0,0,0)))!=0
                pixels[silhouette] = pixels[silhouette]*shade[silhouette,None]
                del pixels,area
                if getattr(app.player,'braking',False):
                    for red in ((255,148,125),(255,38,45)):
                        lenses = pg.mask.from_threshold(target.subsurface(rect),red,(1,1,1,255))
                        lenses.to_surface(self.mask,dest=rect.topleft,setcolor='white',unsetcolor=None)
            target.blit(self.mask,(0,0),special_flags=pg.BLEND_RGB_MULT)
        elif wet:
            self.mask.fill((174,199,227))
            target.blit(self.mask,(0,0),special_flags=pg.BLEND_RGB_MULT)
        dense = bool(app.weather & 4)
        if wet or dense:
            key = (projection.value,app.weather,round(projection.grade,2))
            if key != self.fog_key:
                self.fog_key = key
                night = app.weather & 1
                color = (46,59,80) if night else (158,175,190)
                distance = -(projection.table[:360,1] if projection.grade else projection.y[:360,0])
                # Fog increases with metres ahead, including at low camera pitch.
                if dense:
                    color = (54,66,80) if night else (184,197,204)
                    # Independent longitudinal and lateral extinction. The falloff
                    # follows road depth instead of a circular screen-space mask.
                    along = distance[2::4,None]
                    side = (np.arange(self.haze.get_width())+.5)*4-target.get_width()/2
                    factor = projection.table[2:360:4,0:1] if projection.grade else (
                        1/(1+projection.k*(np.arange(2,360,4)[:,None]-265)))
                    across = np.abs(side)*factor
                    forward = (np.maximum(along-24,0)/123)**1.66
                    lateral = (across/212)**1.92
                    behind = (np.maximum(-along-32,0)/170)**1.6
                    opacity = 255*(-np.expm1(-forward-lateral-behind))
                    self.haze.fill(color)
                    pg.surfarray.pixels_alpha(self.haze)[:] = np.rint(opacity.T)
                    pg.transform.smoothscale(self.haze,target.get_size(),self.fog)
                else:
                    opacity = (1-np.exp(-(np.maximum(distance-50,0)/385)**1.55))*215
                    for row,alpha in enumerate(opacity):
                        self.fog.fill((*color,int(alpha)),(0,row,target.get_width(),1))
            target.blit(self.fog,(0,0))
        if wet:
            t = app.time + (0 if app.state == "beginning" else app.countdown)
            width = target.get_width()
            for i,(x,y,v,drift,phase) in enumerate(app.effects.rain):
                x = (x*width/600-(73+drift)*t+6*math.sin(phase+t*2))%width
                y = (y+(350+v*4)*t)%360
                if y>330 and i%3==0:
                    pg.draw.line(target,'#7c93a8',(x,y),(x+4,y))
                else:
                    pg.draw.line(target,'#a2bbcc' if i%4==0 else '#657e98',
                                 (x,y),(x-2,y+int(v/12)+3))
