// Fixed settings shared by the host and the ESP32-C3.
#define JD_SZBUF 512
#define JD_FORMAT 3  // Native 4:2:0 MCU blocks, before RGB conversion.
#define JD_TBLCLIP 1
#define JD_FASTDECODE 1
#define JD_USE_SCALE 0
#define JD_DEFAULT_HUFFMAN 0
#define jd_prepare bench_jd_prepare
#define jd_decomp bench_jd_decomp
