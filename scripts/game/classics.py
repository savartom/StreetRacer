"""Small, symmetric voxel cross-sections. Coordinates run from tail to nose."""
import pygame as pg


# Sill, flank, paint, upper panel, highlight.
PALETTE = {
    'subaru_impreza_gc8': ('#102758','#163997','#1d54ce','#246df1','#599aff'),
    'honda_s2000': ('#102344','#162e61','#254a91','#2e60ac','#6092d9'),
}


def build(name,w,h):
    subaru = name=='subaru_impreza_gc8'
    if name=='nissan_gt-r_r32':
        return skyline_r32()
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
    bar(2,0,3,black)
    bar(3,0,4,sill)
    bar(2,h-1,3,black)
    bar(3,h-1,4,black)
    bar(4,h-1,5,glass)
    pair(3,h-1,2,'#ffec9e' if subaru else glass,2)
    for z in (4,5,6):
        bar(z,0,2,side)
        pair(z,0,2,'#ff5242' if z==5 else '#bd2035',4 if subaru else 3,2)
        pair(z,1,1,'#e53531',1,2)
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
        # High blue wing on the GC8.
        high = 10
        for z in range(7,high):
            pair(z,3,3,side,1,2)
        bar(high,3,1,paint,2)
        bar(high,3,2,shine)
        bar(7,5,2,sill)
    return sheet


def skyline_r32():
    """BNR32. Same two-pixel blocks as the R34, with a lower belt and shorter wing."""
    sheet = pg.Surface((15, 36*12),pg.SRCALPHA)
    def row(z,y,inset,colour,count=1):
        sheet.fill(colour,(inset,(11-z)*36+y,15-2*inset,count))

    def pair(z,y,x,colour,width=1,count=1):
        for edge in (x,15-x-width):
            sheet.fill(colour,(edge,(11-z)*36+y,width,count))

    skirt,shadow,metal,upper,highlight = '#272936','#444958','#616678','#767e90','#9da5b3'
    black,glass,sky = '#101421','#1a2636','#40526a'
    # Layered bumpers, strip along the doors and pronounced rear haunches.
    for z,col in enumerate((skirt,shadow,metal,shadow,metal,upper),1):
        for y in range(36):
            inset = 2 if y in (0,35) else 1 if y in (1,2,33,34) or z==1 else 0
            row(z,y,inset,col)
            if z in (5,6):
                pair(z,y,inset,metal if z==5 else upper)
    # Rear fascia and four separate round lamps.
    row(4,0,2,skirt,2)
    row(5,0,2,shadow,2)
    row(6,0,2,metal,2)
    row(2,0,5,black)
    row(3,0,6,'#efebdc')
    for x in (2,5):
        pair(4,0,x,'#9b1726',1,2)
        pair(5,0,x-1,'#c52331',2,2)
        pair(5,0,x,'#ff5245',1,2)
        pair(6,0,x,'#ea3542',1,2)
    # A thin lip, open lower grille and long square headlamps.
    row(1,35,2,black)
    row(2,35,4,black)
    row(3,35,4,'#363e4b')
    pair(3,35,2,black)
    row(5,35,2,black)
    pair(5,35,2,'#fff6d8',3)
    pair(5,34,1,'#fbab53')
    pair(5,34,2,'#ccd5e2',3)
    pair(5,35,6,'#a52238')
    row(6,34,1,upper)
    row(6,35,2,black)
    pair(6,35,2,'#fff6d8',3)
    pair(6,34,1,'#ffb251')
    pair(6,34,2,'#d7e3ed',3)
    pair(6,35,6,black)
    pair(3,34,1,'#eaa454')
    # Boot and bonnet creases. The cabin sits behind the engine.
    row(7,2,2,upper,7)
    pair(7,4,2,highlight,1,4)
    row(7,22,2,upper,10)
    pair(7,23,2,highlight,1,9)
    pair(6,25,0,highlight,1,6)
    pair(6,5,0,highlight,1,6)
    for z,lo,hi,edge in ((7,7,24,1),(8,9,23,1),(9,11,21,2),(10,13,20,2)):
        row(z,lo,edge,glass,hi-lo)
        pair(z,lo,edge,shadow)
        pair(z,hi-1,edge,metal)
        pair(z,15,edge,black)
        if z!=10:
            row(z,lo,edge+1,glass if z==7 else sky,2)
            pair(z,lo,edge+1,metal,1,2)
            row(z,hi-2,edge+1,sky)
    # Quarter windows and rear screen.
    row(8,8,3,glass,5)
    row(9,11,3,sky,2)
    row(10,12,2,metal,8)
    row(11,13,3,upper,6)
    pair(10,12,2,highlight,1,8)
    pair(7,21,0,shadow,1,2)
    pair(8,21,0,metal)
    pair(5,14,0,skirt,1,2)
    pair(6,14,0,upper,1,2)
    pair(5,8,0,metal,1,5)
    pair(5,26,0,metal,1,5)
    # Short raised spoiler with a gap under the blade.
    pair(8,2,3,shadow,1,2)
    pair(8,2,1,metal,1,2)
    row(9,2,1,metal,2)
    row(9,2,2,highlight)
    return sheet
