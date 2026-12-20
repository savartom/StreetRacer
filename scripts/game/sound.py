"""Synthesized engines and recorded tyres with procedural cues. The game also runs without an audio device."""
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
                  hit=sound((np.convolve(noise,np.ones(6)/4,"same")+np.sin(phase*(116-70*t))*.62)*np.exp(-12*t)),
                  dirt=sound(np.convolve(noise,np.ones(10)*.38,'same')))
    return sounds


def cue(name, volume=1):
    if pg.mixer.get_init():
        channel = pg.mixer.Channel(0 if name=='hit' else 1)
        channel.set_volume(volume*settings['effects']/100)
        channel.play(bank()[name])


@lru_cache(maxsize=1)
def skid_sample():
    x = pg.sndarray.array(pg.mixer.Sound('data/audio/skid.wav')).astype(float)
    if x.ndim > 1:
        x = x.mean(axis=1)
    rate = pg.mixer.get_init()[0]
    x -= x.mean()
    # Equal power splice, leaving the last sample adjacent to the first.
    n = min(len(x)//4,rate//9)
    ramp = np.linspace(0,np.pi/2,n)
    x[:n] = x[:n]*np.sin(ramp)+x[-n:]*np.cos(ramp)
    return x[:-n] * (.23/max(1,x.std()))


@lru_cache(1)
def rainfall():
    # Crossfade the field recording at the loop seam.
    x = pg.sndarray.array(pg.mixer.Sound('data/audio/rain.ogg')).astype(np.float32)
    n = pg.mixer.get_init()[0]
    ramp = np.linspace(0,np.pi/2,n)
    if x.ndim==2:
        ramp = ramp[:,None]
    x[:n] = x[:n]*np.sin(ramp)+x[-n:]*np.cos(ramp)
    return pg.sndarray.make_sound(np.clip(x[:-n]*1.8,-32000,32000).astype(np.int16))


def ambience(weather):
    if not pg.mixer.get_init():
        return
    channel = pg.mixer.Channel(4)
    if weather & 2:
        if not channel.get_busy():
            channel.play(rainfall(),loops=-1,fade_ms=350)
        channel.set_volume(settings['effects']*.0032)
    elif channel.get_busy():
        channel.stop()


# Idle and high-rev pitch, half-order pulse strength and upper harmonics.
VOICES = {
    'subaru_impreza_gc8': (29,153,.31,.85),
    'nissan_gt-r_r32': (32,175,.07,1.02),
    'nissan_skyline_r34': (33,180,.08,1.08),
    'honda_s2000': (34,207,.09,1.26),
    'honda_civic_eg6': (35,192,.10,1.17),
    'toyota_ae86': (33,182,.13,1.12),
    'mazda_rx-7': (39,189,.06,1.23),
    'mitsubishi_evo_iii': (31,168,.14,.97),
    'ford_f-150': (26,122,.24,.71),
    'toyota_land_cruiser': (27,127,.19,.75),
    'hyundai_creta': (32,152,.12,.87),
    'dodge_challenger': (25,144,.29,.88),
    'lamborghini_aventador': (38,202,.08,1.16),
}


class Motor:
    def __init__(self):
        self.enabled = bool(pg.mixer.get_init())
        self.last = None
        self.gear = 1
        self.voices = {}
        self.frequency = 32.
        self.phase = self.gain = 0.
        self.rng = np.random.default_rng()
        if self.enabled:
            pg.mixer.set_num_channels(5)
            self.rate, _, self.channels = pg.mixer.get_init()
            self.steps = np.arange(1, self.rate // 25 + 1) / (self.rate // 25)

    def layer(self, name, pitch, gain):
        data = skid_sample()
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
        idle,peak,rumble,bright = VOICES[car.name]
        target = idle + (peak-idle)*revs
        gain = settings['engine']/100 * (.10 + .18*min(1.,speed/100) + .13*revs)
        # Integrate frequency, retaining the crank angle across queued buffers.
        hz = self.frequency + (target - self.frequency) * .45 * self.steps
        self.frequency = hz[-1]
        phase = self.phase + np.cumsum(hz) * (2*np.pi/self.rate)
        self.phase = phase[-1] % (4*np.pi)
        # Exhaust pulses with alternating strength and a little intake noise.
        pulse = phase + rumble*np.sin(.5*phase)
        exhaust = (.43*np.sin(pulse) + .29*np.sin(2*pulse+.4)
                   + bright*(.16*np.sin(3*pulse+.8) + .09*np.sin(5*pulse)))
        air = np.convolve(self.rng.standard_normal(len(hz)), np.ones(12)/12, 'same')
        wave = exhaust * (.83 + rumble*np.sin(.5*phase)) + air*(.14 + .09*np.cos(pulse))
        wave *= self.gain + (gain-self.gain)*self.steps
        self.gain = gain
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
        ratio = min(1.35,speed/(car.spec['max_speed']*170))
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
        ambience(getattr(app,"weather",0))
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
