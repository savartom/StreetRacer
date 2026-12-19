// Optional 32-bit pixel scan converter, variable width render surface.
#include <stdint.h>
#ifdef _WIN32
__declspec(dllexport)
#endif
void road(const uint32_t *src, int w, int h, uint32_t *dst,
          double c, double s, double cx, double cy, double k, double pitch, int width){
    double half=width*.5;
    for(int row=0; row<386; ++row){
        double q=1/(1+k*(row-265)), d=(row-265)*q/pitch;
        double x=cx+s*d-half*c*q, y=cy+c*d+half*s*q;
        int rise=(int)(12/q);
        for(int i=0;i<width;i++,x+=c*q,y-=s*q){
            int u=x<0?0:x>=w?w-1:(int)x, v=y<0?0:y>=h?h-1:(int)y;
            uint32_t p=src[v*w+u];
            if(p!=0xaeb8bf){
                if(row<360) dst[row*width+i]=p;
                continue;
            }
            int top=row-rise;
            for(int j=row>359?359:row; j>top && j>=0;--j)
                dst[j*width+i]=row-j<3 ? 0x343448 : 0x73788a;
            if(top>=0 && top<360)
                dst[top*width+i]=((u/60+v/60)&1)?0xe4523c:0xffefcf;
        }
    }
}
