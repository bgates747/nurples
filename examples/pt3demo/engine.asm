    .assume adl=1
    org 0a0000h
    jp begin
    jp tick
    jp finish
    jp start
    jp ticks
    jp stop

; C ABI: 24-bit argument on stack, integer result in HL; preserve IX/IY.
begin:
    push ix
    ld ix,0
    add ix,sp
    push iy
    ld hl,(ix+6)
    push hl
    call ay_init
    ld hl,ay_amptab2
    ld (ay_amps),hl
    pop hl
    call pt3_init
    jr restore
tick:
    push ix
    push iy
    call pt3_play
    call ay_update
    jr restore
finish:
    push ix
    push iy
    call ay_shutdown
restore:
    pop iy
    pop ix
    ret

start:
    in0 a,(083h)
    ld (old_ctl),a
    and 041h
    ld hl,0
    ret nz                  ; timer running or interrupt enabled
    ld (counter),hl
    in0 a,(092h)
    ld (old_iss),a
    and 0f3h
    out0 (092h),a
    push ix
    push iy
    ld e,0ch
    ld hl,irq
    ld a,14h                ; mos_setintvector
    rst.lil 08h
    ld (old_vector),hl
    ld hl,1440              ; 18.432 MHz / 256 / 1440 = 50 Hz
    out0 (084h),l
    out0 (085h),h
    ld a,05fh
    out0 (083h),a
    ld hl,1
    jr restore
irq:
    push af
    push hl
    in0 a,(083h)
    ld hl,(counter)
    inc hl
    ld (counter),hl
    pop hl
    pop af
    ei
    reti.l
ticks:
    ld hl,(counter)
    ret
stop:
    xor a
    out0 (083h),a
    in0 a,(083h)
    push ix
    push iy
    ld hl,(old_vector)
    ld e,0ch
    ld a,14h
    rst.lil 08h
    in0 a,(092h)
    and 0f3h
    ld b,a
    ld a,(old_iss)
    and 0ch
    or b
    out0 (092h),a
    ld a,(old_ctl)
    and 07ch
    out0 (083h),a
    jp restore
counter: dl 0
old_vector: dl 0
old_ctl: db 0
old_iss: db 0
    include "libsupport.asm"
    include "pt3play.asm"
    include "pt3tab.inc"
    include "ayvdp.asm"
