"""Recorded engines and tyres with procedural cues. The game also runs without an audio device."""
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
                  dirt=sound(np.convolve(noise,np.ones(10)*.38,'same')))
    return sounds


def cue(name, volume=1):
    if pg.mixer.get_init():
        channel = pg.mixer.Channel(0 if name=='hit' else 1)
        channel.set_volume(volume*settings['effects']/100)
        channel.play(bank()[name])


# Sample, base pitch. Character references, not model-specific recordings.
VOICES = {
    'ford_f-150': ('muscle', .73), 'dodge_challenger': ('muscle', .91),
    'toyota_land_cruiser': ('muscle', .79), 'lamborghini_aventador': ('muscle', 1.22),
    'hyundai_creta': ('cabin', .92), 'toyota_ae86': ('cabin', 1.18),
    'mitsubishi_evo_iii': ('rev', .94), 'nissan_skyline_r34': ('rev', .83),
    'mazda_rx-7': ('rev', 1.19),
}


@lru_cache(maxsize=5)
def sample(name):
    filename, start, end = {
        'muscle': ('muscle.mp3', 8.3, 11.9), 'cabin': ('cabin.mp3', .78, 1.63),
        'rev': ('rev.mp3', .81, 1.48), 'idle': ('idle.wav', 0, 1),
        'skid': ('skid.wav', 0, 3),
    }[name]
    rate = pg.mixer.get_init()[0]
    x = pg.sndarray.array(pg.mixer.Sound('data/audio/'+filename)).astype(float)
    if x.ndim > 1:
        x = x.mean(axis=1)
    x = x[int(rate*start):int(rate*end)]
    x -= x.mean()
    # Equal power splice, leaving the last sample adjacent to the first.
    n = min(len(x)//4,rate//9)
    ramp = np.linspace(0,np.pi/2,n)
    x[:n] = x[:n]*np.sin(ramp)+x[-n:]*np.cos(ramp)
    return x[:-n] * (.23/max(1,x.std()))


class Motor:
    def __init__(self):
        self.enabled = bool(pg.mixer.get_init())
        self.last = None
        self.gear = 1
        self.voices = {}
        self.load = 0.
        if self.enabled:
            pg.mixer.set_num_channels(5)
            self.rate, _, self.channels = pg.mixer.get_init()
            self.steps = np.arange(1, self.rate // 25 + 1) / (self.rate // 25)

    def layer(self, name, pitch, gain):
        data = sample(name)
        offset, rate, level = self.voices.get(name, (0., pitch, 0.))
        rates = rate + (pitch-rate)*.55*self.steps
        pos = offset + np.cumsum(rates)
        self.voices[name] = (pos[-1]%len(data),rates[-1],gain)
        index = pos.astype(np.int32)
        frac = pos-index
        wave = data[index%len(data)]*(1-frac)+data[(index+1)%len(data)]*frac
        return wave*(level+(gain-level)*self.steps)

    def block(self, app, speed, revs):
        car = app.player
        name, pitch = VOICES[car.name]
        self.load += .38*(getattr(car,'throttle',0)-self.load)
        level = settings['engine']/100
        power = min(1.,revs*3)
        wave = self.layer('idle',pitch*(.86+.44*revs), level*(1-power)*.46)
        wave += self.layer(name,pitch*(.64+1.25*revs+.09*self.load),
                           level*power*(.35+.46*self.load+.24*revs))
        slip = min(1.,max(0.,abs(car.motion.slip_angle)-7)/30)
        grip = 1 if car.motion.surface=='asphalt' else .16
        wave += self.layer('skid',.71+speed/1700+.16*slip,
                           min(1,speed/180)*slip*grip*settings['effects']*.005)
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
        if engine.get_queue() is None:
            block = self.block(app,speed,revs)
            if engine.get_busy():
                engine.queue(block)
            else:
                engine.play(block)
        dirt = pg.mixer.Channel(3)
        volume = min(1,speed/170)*(car.motion.surface!='asphalt')*settings['effects']*.005
        if volume and not dirt.get_busy():
            dirt.play(bank()['dirt'],loops=-1)
        dirt.set_volume(volume)

    def stop(self):
        if self.enabled:
            for i in range(2,5):
                pg.mixer.Channel(i).stop()
