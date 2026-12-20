// Optional 32-bit pixel scan converter, variable width render surface.
#include <stdint.h>
#ifdef _WIN32
__declspec(dllexport)
#endif
void road(const uint32_t *src, int w, int h, uint32_t *dst,
          double c, double s, double cx, double cy, double k, double pitch, int width, const double *profile){
    double half=width*.5;
    for(int row=0; row<386; ++row){
        double q=1/(1+k*(row-265)), d=(row-265)*q/pitch;
        if(profile){ q=profile[row*2]; d=profile[row*2+1]; }
        double x=cx+s*d-half*c*q, y=cy+c*d+half*s*q;
        int rise=(int)(12/q);
        for(int i=0;i<width;i++,x+=c*q,y-=s*q){
            int u=x<0?0:x>=w?w-1:(int)x, v=y<0?0:y>=h?h-1:(int)y;
            uint32_t p=src[v*w+u];
            if((p|1)!=0xaeb8bf){
                if(row<360) dst[row*width+i]=p;
                continue;
            }
            int top=row-rise;
            int grain = (u/3*37 + v/3*17) % 23;
            uint32_t wear = grain<3 ? 0x151515 : grain==8 ? 0x242424 : 0;
            for(int j=row>359?359:row; j>top && j>=0;--j)
                dst[j*width+i]=row-j<3 ? 0x343448 : (p==0xaeb8be ? 0xb73d35 : 0xc3bba4)-wear;
            if(top>=0 && top<360)
                dst[top*width+i]=((p==0xaeb8be)?0xe4523c:0xffefcf)-wear;
        }
    }
}

// Nearest-neighbour draw directly into the clipped viewport. No temporary sprite.
#ifdef _WIN32
__declspec(dllexport)
#endif
void scenery(const uint32_t *src, int sw, int sh, uint32_t *dst, int width,
             int x, int y, int w, int h, int faded){
    int start=x<0?-x:0, end=x+w>width?width-x:w;
    if(start>=end || h<=0 || w<=0) return;
    uint32_t dx=(uint32_t)(((uint64_t)sw<<16)/w);
    for(int j=y<0?-y:0;j<h && y+j<360;j++){
        const uint32_t *row=src+(j*sh/h)*sw;
        uint32_t *out=dst+(y+j)*width+(x+start);
        uint32_t u=start*dx;
        for(int i=start;i<end;i++,u+=dx,out++){
            uint32_t p=row[u>>16];
            if(p==0xf0e68c) continue;
            if(!faded) *out=p;
            else *out=((*out & 0xfcfcfc)>>2)*3+((p & 0xfcfcfc)>>2);
        }
    }
}

#include <string.h>
#ifdef _WIN32
__declspec(dllexport)
#endif
void compose(const uint32_t *world, int width, const uint32_t *hud, uint32_t *dst,
             int w, int h, int left, int top, int vw, int vh){
    // Repeat identical output lines instead of resampling both textures.
    int last=-1, prev=-2;
    uint64_t dx=((uint64_t)width<<32)/w, step=((uint64_t)1200<<32)/vw;
    for(int y=0;y<h;y++){
        int r=y*360/h, t=y<top || y>=top+vh ? -1 : (y-top)*720/vh;
        if(last==r && prev==t){
            memcpy(dst,dst-w,w*sizeof(*dst));
        }else{
            uint64_t u=0;
            const uint32_t *row=world+r*width;
            for(int x=0;x<w;x++,u+=dx) dst[x]=row[u>>32];
            if(t>=0){
                row=hud+1200*t;
                u=0;
                for(int x=left;x<left+vw;x++,u+=step){
                    uint32_t p=row[u>>32];
                    if(p!=0x010203) dst[x]=p;
                }
            }
        }
        dst+=w;
        last=r;
        prev=t;
    }
}
