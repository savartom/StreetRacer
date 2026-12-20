"""Shuffle cue ranges in the original continuous Eurobeat mix without decoding it into RAM."""
import random
from io import BytesIO
from pathlib import Path
import pygame as pg
from scripts.preferences import volume

# Approximate transitions in seconds, based on changes of tempo and local energy minima.
CUES = (2.8,158.6,284.8,396.88,511.96,634.12,779.28,935.08,1061.04,1211.32,
        1349.92,1514.64,1644.24,1778.84,1951.,2111.52,2255.,2422.48,2569.72,2695.08,2842.04,2923.52)


SOURCE = Path('data/music/background_music.mp3')


def excerpt(start, end):
    # This file is CBR MPEG-1 Layer III (80 kb/s, 32 kHz). Skip ID3 and
    # the Info frame. Feeding SDL just one range avoids a linear MP3 seek.
    frame = 360
    first = int(start/.036)
    count = int(end/.036)-first
    with SOURCE.open('rb') as stream:
        stream.seek(4096+frame*(first+1))
        data = stream.read(count*frame)
    if not data.startswith(bytes.fromhex('fffb68')):
        raise ValueError('Eurobeat cue sheet does not match the MP3')
    return BytesIO(data)


class Mix:
    def __init__(self):
        self.bag = []
        self.current = None
        self.fading = False

    def next(self):
        if not self.bag:
            self.bag = list(range(len(CUES)-1))
            random.shuffle(self.bag)
            if self.bag[-1] == self.current:
                self.bag[0],self.bag[-1] = self.bag[-1],self.bag[0]
        self.current = self.bag.pop()
        start = CUES[self.current]
        self.duration = round(1000*(CUES[self.current+1]-start))
        self.fading = False
        pg.mixer.music.load(excerpt(start,CUES[self.current+1]),'mp3')
        volume()
        pg.mixer.music.play(fade_ms=800)

    def start(self):
        if pg.mixer.get_init():
            if SOURCE.stat().st_size != 29264176:
                pg.mixer.music.load(str(SOURCE))
                volume()
                pg.mixer.music.play(loops=-1)
                return
            self.next()

    def update(self):
        if self.current is None or not pg.mixer.get_init():
            return
        if not pg.mixer.music.get_busy():
            self.next()
        elif not self.fading and pg.mixer.music.get_pos() >= self.duration-950:
            pg.mixer.music.fadeout(900)
            self.fading = True


mix = Mix()
