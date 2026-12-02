#include <agon/mos.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

extern const char engine_image[], engine_end[];
extern int timer_start(void), timer_ticks(void);
extern void timer_stop(void), amp_begin(const void *), amp_tick(void), amp_end(void);
static unsigned char song[16384];

/* Trusted, single-chip PT3s only. Check file size, positions and pattern
   pointers before passing stable RAM to the original assembly decoder. */
static int load(const char *name) {
    uint8_t f = mos_fopen(name, FA_READ);
    if (!f) return 0;
    unsigned n = mos_fread(f, (char *)song, sizeof song);
    int eof = mos_feof(f);
    mos_fclose(f);
    if (!eof || n < 203 || !song[100] || !song[101] ||
        song[102] >= song[101] || 201u + song[101] >= n) return 0;
    unsigned table = song[103] + 256u * song[104];
    for (unsigned i = 0; i < song[101]; ++i) {
        unsigned pos = table + 2u * song[201 + i];
        if (pos + 6 > n) return 0;
        for (unsigned j = pos; j < pos + 6; j += 2)
            if (song[j] + 256u * song[j+1] >= n) return 0;
    }
    return 1;
}

int main(int argc, char **argv) {
    int probe = argc == 2 && !strcmp(argv[1], "timer");
    if (argc > 2) { puts("pt3demo [timer | filename.pt3]"); return 1; }
    if (!probe && !load(argc == 2 ? argv[1] : "demo.pt3")) {
        puts("Cannot read trusted PT3 (max 16 KiB). Check current directory."); return 1;
    }
    memcpy((void *)0xa0000, engine_image, (uintptr_t)engine_end - (uintptr_t)engine_image);
    volatile const uint8_t *keys = mos_getkbmap();
    puts(probe ? "Measuring 250 PRT1 ticks..." : "Playing PT3. Escape stops.");
    if (!timer_start()) { puts("PRT1 is busy."); return 1; }
    uint32_t start = getsysvar_time(), progress = start;
    if (!probe) amp_begin(song);
    unsigned seen = timer_ticks(), now = seen;
    int stalled = 0;
    while (!(keys[14] & 1)) {
        now = (unsigned)timer_ticks();
        if (now != seen) {
            if (probe) seen = now;
            else { ++seen; amp_tick(); }
            progress = getsysvar_time();
        } else if (getsysvar_time() - progress > 240) { stalled = 1; break; }
        if (probe && now >= 250) break;
    }
    timer_stop();
    if (!probe) amp_end();
    if (probe) printf("%u PRT1 ticks, %lu MOS time units\n", now,
                      (unsigned long)(getsysvar_time() - start));
    if (stalled) puts("PRT1 stopped advancing.");
    return stalled;
}
