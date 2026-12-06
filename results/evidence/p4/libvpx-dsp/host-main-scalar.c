/* Independent scalar libvpx oracle for the public PieHardware test vectors. */
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "vpx_dsp_rtcd.h"
#include "vp9_rtcd.h"

static void emit(const char *test, int a, int b, int offset, const uint8_t *buf, size_t size)
{
    uint32_t crc = UINT32_MAX;
    for (size_t i = 0; i < size; ++i) {
        crc ^= buf[i];
        for (unsigned bit = 0; bit < 8; ++bit)
            crc = (crc >> 1) ^ (crc & 1 ? UINT32_C(0xedb88320) : 0);
    }
    printf("%s,%d,%d,%d,%08x\n", test, a, b, offset, (unsigned)~crc);
}

static void prediction(void)
{
    uint8_t src[24 * 64], dst[256];
    _Alignas(16) static const InterpKernel taps[16] = {
        [1] = {-1, 3, -7, 93, 50, -15, 6, -1}
    };
    for (int i = 0; i < (int)sizeof(src); ++i) src[i] = (i * 23 + i / 67) & 255;
    const uint8_t *first = src + 3*64 + 16;
    vpx_convolve8_horiz_c(first,64,dst,16,taps,1,16,1,16,16,16);
    emit("convolve",0,0,0,dst,sizeof(dst));
    vpx_convolve8_vert_c(first,64,dst,16,taps,1,16,1,16,16,16);
    emit("convolve",1,0,0,dst,sizeof(dst));
    uint8_t blimit[16], limit[16], thresh[16], initial[256];
    memset(blimit,12,16); memset(limit,8,16); memset(thresh,8,16);
    for (int y=0;y<16;++y)
        for (int x=0;x<16;++x) initial[y*16+x] = 80+x+(y>=8 ? 5-(x&1) : 0);
    memcpy(dst,initial,sizeof(dst));
    vpx_lpf_horizontal_4_c(dst+8*16,16,blimit,limit,thresh);
    emit("horizontal_lpf4",4,0,0,dst,sizeof(dst));
    memcpy(dst,initial,sizeof(dst));
    vpx_lpf_horizontal_8_c(dst+8*16,16,blimit,limit,thresh);
    emit("horizontal_lpf8",8,0,0,dst,sizeof(dst));
    memcpy(dst,initial,sizeof(dst));
    vpx_lpf_horizontal_16_c(dst+8*16,16,blimit,limit,thresh);
    emit("horizontal_lpf16",16,0,0,dst,sizeof(dst));

    for (int i=0;i<32;++i) src[i]=11*i+1;
    for (int i=0;i<16;++i) dst[i]=3*i;
    vpx_convolve_avg_c(src,32,dst,16,NULL,0,16,0,16,16,1);
    emit("average",0,0,0,dst,16);
}

typedef void (*dct_fn)(const tran_low_t *, uint8_t *, int);
typedef void (*hybrid_fn)(const tran_low_t *, uint8_t *, int, int);
#define CASE(n,k,r) {n,r,vpx_idct##n##x##n##_##k##_add_c}
static void transforms(void)
{
    const struct { int n,rows; dct_fn transform; } dcts[] = {
        CASE(4,16,4),CASE(8,12,4),CASE(8,64,8),CASE(16,10,4),CASE(16,38,8),
        CASE(16,256,16),CASE(32,34,8),CASE(32,135,16),CASE(32,1024,32)
    };
    _Alignas(16) tran_low_t coeff[1024];
    _Alignas(16) uint8_t pixels[32*48];
    for (size_t j=0;j<sizeof(dcts)/sizeof(dcts[0]);++j) {
        const int n = dcts[j].n, rows=dcts[j].rows;
        memset(coeff,0,sizeof(coeff));
        for (int i=0;i<rows*n;++i) coeff[i]=(31*i+17)%103-51;
        memset(pixels,127,sizeof(pixels));
        dcts[j].transform(coeff,pixels,48);
        emit("dct",n,rows,0,pixels,sizeof(pixels));
    }
    const hybrid_fn hybrid[] = {vp9_iht4x4_16_add_c,vp9_iht8x8_64_add_c,vp9_iht16x16_256_add_c};
    for (int j=0;j<3;++j)
        for (int type=0;type<4;++type)
            for (int offset=0;offset<2;++offset) {
                memset(pixels,127,sizeof(pixels));
                hybrid[j](coeff,pixels+offset,48,type);
                emit("hybrid",4<<j,type,offset,pixels,sizeof(pixels));
            }
}

int main(void)
{
    puts("test,a,b,offset,crc");
    prediction();
    transforms();
    return 0;
}
