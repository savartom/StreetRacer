"""Small, symmetric voxel cross-sections. Coordinates run from tail to nose."""
import pygame as pg


# Sill, flank, paint, upper panel, highlight.
PALETTE = {
    'subaru_impreza_gc8': ('#102758','#163997','#1d54ce','#246df1','#599aff'),
    'nissan_gt-r_r32': ('#292b35','#383b48','#515563','#646977','#9096a3'),
    'honda_s2000': ('#102344','#162e61','#254a91','#2e60ac','#6092d9'),
}


def build(name,w,h):
    subaru = name=='subaru_impreza_gc8'
    skyline = name=='nissan_gt-r_r32'
    spider = name=='honda_s2000'
    sill,side,paint,top,shine = PALETTE[name]
    black,glass,reflection = '#111520','#202b3d','#44576a'
    sheet = pg.Surface((w,h*12),pg.SRCALPHA)

    def bar(z,y,margin,color,depth=1):
        sheet.fill(color,(margin,(11-z)*h+y,w-2*margin,depth))

    def pair(z,y,x,color,size=1,depth=1):
        for left in (x,w-x-size):
            sheet.fill(color,(left,(11-z)*h+y,size,depth))

    # Underside, flared arches, lower bumper and separate wheel faces.
    for z in range(1,7):
        for y in range(h):
            end = min(y,h-1-y)
            inset = 2 if end==0 else 1 if end<=2 else 0
            if spider and end<5:
                inset += 1
            inset += int(z==1)
            bar(z,y,inset,(black,sill,side,paint,paint,top)[z-1])
            if z>=3:
                pair(z,y,inset,side if z<5 else paint)
    for axle in (7,h-8):
        for z,radius in enumerate((2,3,3,3,2)):
            pair(z,axle-radius,0,black,2,2*radius+1)
            if 1<=z<=3:
                radius = 2 if z==2 else 1
                pair(z,axle-radius,0,'#e5af44' if subaru else '#a7afbf',1,2*radius+1)
        pair(2,axle,0,'#404650')
        pair(6,axle-2,0,shine,1,5)
    bar(2,0,3,black)
    bar(3,0,4,sill)
    bar(2,h-1,3,black)
    bar(3,h-1,4,black)
    bar(4,h-1,5,glass)
    pair(3,h-1,2,'#ffec9e' if subaru else glass,2)
    for z in (4,5,6):
        bar(z,0,2,black if skyline else side)
        if skyline:
            for x in (2,5):
                pair(z,0,x,'#ef3639' if z==5 else '#aa1b30',2 if z==5 else 1,2)
        else:
            pair(z,0,2,'#ff5242' if z==5 else '#bd2035',4 if subaru else 3,2)
            pair(z,1,1,'#e53531',1,2)
    if skyline:
        for x in (2,5):
            pair(6,0,x,'#e54240',2)
    bar(4,0,6,'#fff6df')
    # Light clusters, intake and bonnet creases.
    bar(6,h-1,5,black)
    pair(6,h-1,2,'#fff6cf',3)
    pair(6,h-2,1,'#d7e8f4',3)
    pair(6,h-2,1,'#ffb759')
    if spider:
        pair(6,h-4,2,'#d7e8f4',1,3)
    for y in range(20,h-2):
        bar(7,y,3 if y<h-4 else 4,top)
        pair(7,y,3,shine)
    if subaru:
        bar(8,h-10,5,shine,3)
        bar(8,h-8,5,black)
        pair(7,h-7,2,sill,1,3)
    if skyline:
        bar(6,h-1,7,'#e04848')
    # Progressively narrower side windows, sloped glass, roof and mirrors.
    for z in range(7,11):
        rear = (6 if spider else 7)+(z-7)
        nose = (20 if spider else 24)-(z-7)
        margin = 1+(z-7)//2
        for y in range(rear,nose):
            bar(z,y,margin,reflection if y in (rear,nose-1) else glass)
            pair(z,y,margin,black if y!=15 else paint)
        pair(z,rear,margin,top)
        pair(z,nose-1,margin,top)
    # A two-tone windscreen stays visible above the bonnet in the chase view.
    if not spider:
        for i in range(5):
            z = 10-i//2
            bar(z,20+i,2,glass if i<2 else reflection)
            pair(z,20+i,2,paint)
            pair(z,20+i,3,'#637889')
    pair(7,19 if spider else 21,0,side,2,2)
    pair(8,19 if spider else 21,0,shine)
    if spider:
        # Open cabin with roll hoops, two headrests and a narrow windscreen.
        bar(10,9,3,black,8)
        pair(11,10,3,'#677280',3)
        pair(11,11,4,'#962f36',2,2)
        bar(10,16,2,reflection,4)
        bar(10,18,3,'#678298')
        bar(11,16,2,black)
    else:
        bar(10,11,2,paint,9)
        bar(11,12,3,top,7)
        pair(11,12,3,shine,1,7)
        # High blue wing on the GC8 and a lower lip on the R32.
        high = 10 if subaru else 8
        for z in range(7,high):
            pair(z,3,3,side,1,2)
        bar(high,3,1,paint,2)
        bar(high,3,2,shine)
        bar(7,5,2,sill)
    return sheet
