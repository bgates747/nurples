#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#include <agon/mos.h>

uint8_t ffs_fopen(FIL *file, const char *path, unsigned mode)
{
    if (mode != (FA_CREATE_NEW | FA_WRITE)
            || strcmp(path, "/test/nurples/bench025/direct/TILERPT.BIN") != 0)
        return 19;
    *file = fopen("TILERPT.BIN", "wbx");
    return *file ? 0 : 8;
}

uint8_t olx_ffs_write(FIL *file, const void *data, uint24_t size, uint24_t *written)
{
    if (getenv("MOCK_SHORT"))
        --size;
    *written = (uint24_t)fwrite(data, 1, size, *file);
    return ferror(*file) ? 1 : 0;
}

uint8_t ffs_fclose(FIL *file)
{
    int result = fclose(*file);
    return (result || getenv("MOCK_CLOSE")) ? 1 : 0;
}
