"""Create collision masks from exact road colours in bounded row batches."""
import sys

import numpy as np
import pygame as pg


def colour_masks(surface, *colours):
    width, height = surface.get_size()
    masks = [pg.Mask((width, height)) for _ in colours]
    # Pygame exposes columns of machine words, with the left pixel in bit 0.
    words = [np.asarray(mask).T for mask in masks]
    dtype = words[0].dtype
    if (sys.byteorder != 'little' or dtype.kind != 'u' or surface.get_bytesize() != 4
            or surface.get_masks()[3] or words[0].shape != (height, -(-width//(8*dtype.itemsize)))):
        return [pg.mask.from_threshold(surface, pg.Color(c), (1,1,1,255)) for c in colours]
    values = [surface.map_rgb(pg.Color(c)) for c in colours]
    pixels = pg.surfarray.pixels2d(surface).T
    padding = words[0].shape[1]*dtype.itemsize - (width+7)//8
    for start in range(0,height,128):
        rows = pixels[start:start+128]
        for dst, value in zip(words, values):
            bits = np.packbits(rows == value, axis=1, bitorder='little')
            if padding:
                bits = np.pad(bits, ((0,0),(0,padding)))
            dst[start:start+128] = bits.view(dtype)
    return masks


def draw_double(walls, rails, pad):
    """Expand each rail pixel into a 2x2 square without a full-size temporary."""
    w, h = rails.get_size()
    src = np.asarray(rails).T
    # Each input byte maps to a pair of bytes with doubled bits.
    bits = np.unpackbits(np.arange(256,dtype=np.uint8)[:,None],axis=1,bitorder='little')
    pairs = np.packbits(bits.repeat(2,axis=1),axis=1,bitorder='little').view('<u2').ravel()
    for y in range(0,h,512):
        n = min(512,h-y)
        strip = pg.Mask((2*w,2*n))
        dst = np.asarray(strip).T
        if sys.byteorder == 'little' and src.dtype.kind == 'u' and w % (8*src.itemsize) == 0:
            packed = np.ascontiguousarray(src[y:y+n]).view(np.uint8)
            doubled = pairs[packed].view(src.dtype)
            dst[::2] = doubled
            dst[1::2] = doubled
        else:
            small = pg.Mask((w,n))
            small.draw(rails,(0,-y))
            strip = small.scale((2*w,2*n))
        walls.draw(strip,pad+(0,2*y))
