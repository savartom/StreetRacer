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
        self.gear = 1
        self.frequency = 32.
        self.phase = self.gain = 0.
        self.rng = np.random.default_rng()
        if self.enabled:
            pg.mixer.set_num_channels(5)
            self.rate, _, self.channels = pg.mixer.get_init()
            self.steps = np.arange(1, self.rate // 25 + 1) / (self.rate // 25)

    def engine_block(self, target, gain):
        # Integrate frequency, retaining the crank angle across queued buffers.
        hz = self.frequency + (target - self.frequency) * .45 * self.steps
        self.frequency = hz[-1]
        phase = self.phase + np.cumsum(hz) * (2*np.pi/self.rate)
        self.phase = phase[-1] % (4*np.pi)
        # Exhaust pulses with alternating strength and a little intake noise.
        pulse = phase + .11*np.sin(.5*phase)
        exhaust = (.43*np.sin(pulse) + .29*np.sin(2*pulse+.4)
                   + .16*np.sin(3*pulse+.8) + .09*np.sin(5*pulse))
        air = np.convolve(self.rng.standard_normal(len(hz)), np.ones(12)/12, 'same')
        wave = exhaust * (.83 + .17*np.sin(.5*phase)) + air*(.14 + .09*np.cos(pulse))
        wave *= self.gain + (gain-self.gain)*self.steps
        self.gain = gain
        pcm = (np.clip(wave,-1,1)*30000).astype(np.int16)
        if self.channels > 1:
            pcm = np.repeat(pcm[:,None],self.channels,axis=1)
        return pg.sndarray.make_sound(pcm)

    def update(self, app):
        car = app.player
        speed = car.velocity.length()
        ratio = min(1.,speed/(car.spec['max_speed']*170))
        # Different up/down thresholds keep a steady speed from hunting gears.
        while self.gear < 5 and ratio >= self.gear*.2:
            self.gear += 1
        while self.gear > 1 and ratio < (self.gear-1)*.2 - .04:
            self.gear -= 1
        app.gear = self.gear
        revs = ratio / (.2*self.gear)
        app.revs = revs
        if not self.enabled:
            return
        signal = (max(1,app.countdown-int(app.time)) if app.state=='beginning' else app.state)
        if signal != self.last:
            cue({'running':'go','ending':'finish'}.get(signal,'count'),.52)
            self.last = signal
        engine = pg.mixer.Channel(2)
        level = settings['engine']/100
        if not level:
            engine.stop()
            self.gain = 0.
        elif engine.get_queue() is None:
            load = min(1.,speed/100)
            gain = level * (.10 + .18*load + .13*revs)
            block = self.engine_block(32 + 132*revs, gain)
            if engine.get_busy():
                engine.queue(block)
            else:
                engine.play(block)
        mix = {}
        mix['skid'] = min(1,speed/120)*min(1,max(0,abs(car.motion.slip_angle)-9)/30)*settings['effects']*.004
        mix['dirt'] = min(1,speed/170)*(car.motion.surface!='asphalt')*settings['effects']*.005
        for index,(key,value) in enumerate(mix.items(),3):
            channel=pg.mixer.Channel(index)
            if value and not channel.get_busy():
                channel.play(bank()[key],loops=-1)
            channel.set_volume(value)

    def stop(self):
        if self.enabled:
            for i in range(2,5):
                pg.mixer.Channel(i).stop()
