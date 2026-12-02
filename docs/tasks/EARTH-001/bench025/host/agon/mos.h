#include <stdio.h>

typedef unsigned uint24_t;
typedef FILE *FIL;
enum { FA_CREATE_NEW = 4, FA_WRITE = 2 };
unsigned char ffs_fopen(FIL *file, const char *path, unsigned mode);
unsigned char ffs_fclose(FIL *file);
