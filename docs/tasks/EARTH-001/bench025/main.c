#include <stdint.h>
#include <stdio.h>

#include "earth_rows.h"
#include "report_writer.h"

enum { PAYLOAD_SIZE = 7 + 5 * ROWS + 3 };

static void write_le16(uint8_t *dest, unsigned value)
{
    dest[0] = (uint8_t)value;
    dest[1] = (uint8_t)(value >> 8);
}

int main(int argc, char **argv)
{
    if (argc != 2 || !olx_report_token(argv[1])) {
        puts("NURPLES TILE FAIL: invalid attempt argument");
        return 1;
    }

    uint8_t payload[PAYLOAD_SIZE] = {'N', 'T', 'L', '1', FIRST_ROW, ROWS, COLS};
    uint8_t *row = payload + 7;
    unsigned occupied = 0, total = 0;
    for (unsigned y = 0; y < ROWS; ++y, row += 5) {
        unsigned count = 0, sum = 0, weighted = 0;
        for (unsigned x = 0; x < COLS; ++x) {
            unsigned gid = tile_gids[y][x];
            count += gid != 0;
            sum += gid;
            weighted += (x + 1) * gid;
        }
        row[0] = (uint8_t)count;
        write_le16(row + 1, sum);
        write_le16(row + 3, weighted);
        occupied += count;
        total += sum;
    }
    row[0] = (uint8_t)occupied;
    write_le16(row + 1, total);

    printf("NURPLES TILE ROWS %u CELLS %u OCCUPIED %u GID-SUM %u\n",
           (unsigned)ROWS, (unsigned)(ROWS * COLS), occupied, total);
    if (olx_report_save(argv[1], "/test/nurples/bench025/direct/TILERPT.BIN",
                        payload, sizeof(payload))) {
        puts("NURPLES TILE FAIL: report I/O");
        return 1;
    }
    puts("NURPLES TILE PASS");
    return 0;
}
