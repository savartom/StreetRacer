"""Short procedural sound bank. The game also runs without an audio device."""
from functools import lru_cache
import numpy as np
import pygame as pg

from scripts.preferences import settings


@lru_cache(maxsize=1)
def bank():
    rate, fmt, channels = pg.mixer.get_init()
    rng = np.random.default_rng(42)
    t = np.arange(rate)/rate
    phase = 2*np.pi*t
    def sound(samples):
        pcm = (np.clip(samples,-1,1)*30000).astype(np.int16)
        if channels>1:
            pcm = np.repeat(pcm[:,None],channels,axis=1)
        return pg.sndarray.make_sound(pcm)
    def note(f, decay):
        return sound((np.sin(f*phase)+.2*np.sin(f*2*phase))*np.exp(-decay*t))
    noise = rng.normal(0,.35,rate)
    sounds = dict(click=note(820,49), count=note(520,18), go=note(1040,7),
                  finish=sound(sum(np.sin(f*phase) for f in (523,659,784))*.3*np.exp(-4*t)),
                  hit=sound((noise*1.6+np.sin(phase*(116-70*t))*.55)*np.exp(-12*t)),
                  skid=sound(noise+.22*np.sin(phase*810+7*np.sin(phase*9))),
                  dirt=sound(np.convolve(noise,np.ones(10)*.38,'same')))
    for i,f in enumerate((42,60,78,100,126,150,182)):
        pulse = phase*f+.26*np.sin(phase*4)
        sounds[i] = sound((.47*np.sin(pulse)+.25*np.sin(2*pulse)+.16*np.sin(3*pulse)
                           +.08*np.sin(5*pulse)+noise*.14)*(.86+.14*np.cos(phase*7)))
    return sounds


def cue(name, volume=1):
    if pg.mixer.get_init():
        channel = pg.mixer.Channel(0 if name=='hit' else 1)
        channel.set_volume(volume*settings['effects']/100)
        channel.play(bank()[name])


class Motor:
    def __init__(self):
        self.enabled = bool(pg.mixer.get_init())
        self.last = None
        self.loops = {}
        if self.enabled:
            pg.mixer.set_num_channels(12)

    def update(self, app):
        car = app.player
        speed = car.velocity.length()
        ratio = speed/(car.spec['max_speed']*170)
        gear = min(5,int(ratio*5)+1)
        rpm = min(6., (ratio*5-gear+1)*3.3 + min(2.7,ratio*13))
        app.gear = gear
        if not self.enabled:
            return
        signal = (max(1,app.countdown-int(app.time)) if app.state=='beginning' else app.state)
        if signal != self.last:
            cue({'running':'go','ending':'finish'}.get(signal,'count'),.52)
            self.last = signal
        mix = {i:max(0,1-abs(rpm-i))*settings['engine']*.006 for i in range(7)}
        mix['skid'] = min(1,speed/120)*min(1,max(0,abs(car.motion.slip_angle)-9)/30)*settings['effects']*.004
        mix['dirt'] = min(1,speed/170)*(car.motion.surface!='asphalt')*settings['effects']*.005
        for index,(key,value) in enumerate(mix.items(),2):
            channel=pg.mixer.Channel(index)
            if value and not channel.get_busy():
                channel.play(bank()[key],loops=-1)
            channel.set_volume(value)

    def stop(self):
        if self.enabled:
            for i in range(2,11):
                pg.mixer.Channel(i).stop()
