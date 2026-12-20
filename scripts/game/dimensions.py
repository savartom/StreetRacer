"""One plan voxel is 125 mm. Original sheets keep their palettes and layers."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Dimensions:
    length: int
    width: int
    height: int
    base: int
    front: int  # estimated nose to front axle
    # Wheel centres measured in the original sheet, in tail-first coordinates.
    source: tuple = ()
    # Transparent border on sprites with inset body sides.
    margin: int = 0
    padding: int = 0

    @property
    def axles(self):
        front = round((self.length-self.front)/125-.5)
        return front-round(self.base/125),front

    @property
    def size(self):
        return round(self.width/125)+2*self.margin,round(self.length/125)

    def rows(self, height):
        """Map tail, axles and nose separately to avoid scaling the overhangs together."""
        length = self.size[1]
        if not self.source:
            return list(range(length))
        rear,front = self.source
        dst = (0,*self.axles,length-1)
        src = (self.padding,rear,front,height-1-self.padding)
        result = []
        for i in range(3):
            for y in range(dst[i],dst[i+1]):
                t = (y-dst[i])/(dst[i+1]-dst[i])
                result.append(round(src[i]+t*(src[i+1]-src[i])))
        return result+[src[-1]]


FLEET = {
    'nissan_gt-r_r32': Dimensions(4545,1755,1340,2615,935),
    'nissan_skyline_r34': Dimensions(4600,1785,1360,2665,930,(6,24),1),
    'subaru_impreza_gc8': Dimensions(4350,1690,1405,2520,935),
    'honda_s2000': Dimensions(4135,1750,1285,2400,920),
    'honda_civic_eg6': Dimensions(4070,1695,1350,2570,845,(6,25)),
    'toyota_ae86': Dimensions(4205,1625,1335,2400,885,(8,30)),
    'mazda_rx-7': Dimensions(4285,1760,1230,2425,980,(8,30),padding=1),
    'mitsubishi_evo_iii': Dimensions(4310,1695,1420,2510,930,(8,30)),
    'ford_f-150': Dimensions(5890,2029,1960,3683,960,(9,29),1),
    'toyota_land_cruiser': Dimensions(4950,1970,1880,2850,935,(8.5,28.5),2),
    'hyundai_creta': Dimensions(4270,1780,1630,2590,840,(4,20),1),
    'dodge_challenger': Dimensions(5022,1923,1450,2950,960,(6,23),1),
    'lamborghini_aventador': Dimensions(4780,2030,1136,2700,1100,(5,23),1),
}
