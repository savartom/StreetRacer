"""Offline music playback with an optional personal soundtrack."""
import hashlib
import random
from io import BytesIO
from pathlib import Path
import pygame as pg
from scripts.preferences import volume

# Approximate transitions in seconds, based on changes of tempo and local energy minima.
CUES = (2.8,158.6,284.8,396.88,511.96,634.12,779.28,935.08,1061.04,1211.32,
        1349.92,1514.64,1644.24,1778.84,1951.,2111.52,2255.,2422.48,2569.72,2695.08,2842.04,2923.52)


LOCAL = Path('data/local/music')
PUBLIC = Path('data/music')


def original(path):
    if path.stat().st_size != 29264176:
        return False
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest() == (
            '8cd59a6e3964307cf2456da53d4bdb87c93347cb0e9e9ff5cac1df214b0dca34')


def excerpt(path, start, end):
    # This file is CBR MPEG-1 Layer III (80 kb/s, 32 kHz). Skip ID3 and
    # the Info frame. Feeding SDL just one range avoids a linear MP3 seek.
    frame = 360
    first = int(start/.036)
    count = int(end/.036)-first
    with path.open('rb') as stream:
        stream.seek(4096+frame*(first+1))
        data = stream.read(count*frame)
    if not data.startswith(bytes.fromhex('fffb68')):
        raise ValueError('Eurobeat cue sheet does not match the MP3')
    return BytesIO(data)


class Mix:
    """One shuffled queue per source. Only load audio when a song starts."""

    def __init__(self, local=LOCAL, public=PUBLIC):
        self.local, self.public = local, public
        self.current = None
        self.bag = []
        self.songs = []
        self.duration = None
        self.fading = False
        self.personal = False

    def _select(self, personal):
        self.personal = personal
        self.bag.clear()
        self.songs.clear()
        folder = self.local if personal else self.public
        if not folder.is_dir():
            return
        for path in sorted(folder.iterdir()):
            if path.suffix.lower() not in ('.mp3','.ogg','.wav') or not path.is_file():
                continue
            if personal and original(path):
                self.songs.extend((path, i) for i in range(len(CUES)-1))
            else:
                self.songs.append((path, None))

    def start(self, personal=True):
        if not pg.mixer.get_init():
            return
        self._select(personal)
        self.next()

    def switch(self):
        if self.personal or self.local.is_dir():
            self.start(not self.personal)

    def next(self):
        if not pg.mixer.get_init():
            return
        while self.songs or self.personal:
            if not self.songs:
                self._select(False)
                continue
            if not self.bag:
                self.bag = self.songs.copy()
                random.shuffle(self.bag)
                if len(self.bag)>1 and self.bag[-1] == self.current:
                    self.bag[0],self.bag[-1] = self.bag[-1],self.bag[0]
            path, index = song = self.bag.pop()
            try:
                if index is None:
                    pg.mixer.music.load(str(path))
                    self.duration = None
                else:
                    start, end = CUES[index:index+2]
                    pg.mixer.music.load(excerpt(path,start,end),'mp3')
                    self.duration = round(1000*(end-start))
                volume()
                pg.mixer.music.play(fade_ms=800)
            except (OSError,ValueError,pg.error):
                self.songs.remove(song)
                continue
            self.current = song
            self.fading = False
            return
        pg.mixer.music.stop()
        self.current = None

    def update(self):
        if self.current is None or not pg.mixer.get_init():
            return
        if not pg.mixer.music.get_busy():
            self.next()
        elif self.duration and not self.fading and pg.mixer.music.get_pos() >= self.duration-950:
            pg.mixer.music.fadeout(900)
            self.fading = True


mix = Mix()
