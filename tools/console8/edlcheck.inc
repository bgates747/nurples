exact_size:
    ld a,(info+8)
    and 18h
    ret nz
    ld a,(info+3)
    or a
    ret nz
    ld hl,(info)              ; ADL24 OK: size low 24, high byte checked above
    sbc hl,de
    ret
; Read an exact, stat-checked length at 040000h. No open FIL survives a run.
read_guest:
    push bc
    ld hl,fil
    ld c,fa_read
    MOSCALL ffs_fopen
    pop bc
    or a
    ret nz
    push bc
    ld de,guest
    ld hl,fil
    MOSCALL ffs_fread
    pop hl
    or a
    jr nz,close_file
    sbc hl,bc
close_file:
    push af
    ld hl,fil
    MOSCALL ffs_fclose
    or a
    jr nz,close_failed
    pop af
    ret
close_failed:
    pop af
    jr invalid
bytes_equal:
    ld a,(de)
    cp (hl)
    ret nz
    inc hl
    inc de
    djnz bytes_equal
    ret
invalid:
    ld a,1
    or a
    ret

; Report saved means structurally complete, not a performance verdict.
; Independently sum VBlanks, skipped and zero-tick rows against the header.
check_report:
    ld hl,guest
    ld de,magic
    ld b,4
    call bytes_equal
    ret nz
    ld hl,(guest+4)           ; ADL24 OK: EDL1 fields are 24-bit
    ld de,(ix+6)
    or a
    sbc hl,de
    ret nz
    ld hl,(guest+10)
    ld de,frames
    or a
    sbc hl,de
    ret nz
    ld a,(guest+32)           ; trace overflow
    or a
    ret nz
    ld iy,guest+33
    ld bc,frames
    ld de,0
    ld hl,0
    ld (zeros),hl
sum_loop:
    ld a,(iy+3)
    and 0e8h                 ; unknown or clipped tick delta (see EFT1)
    jr nz,invalid
    ld e,(iy+2)
    add hl,de
    ld a,e
    or a
    jr nz,have_ticks
    push hl
    ld hl,(zeros)
    inc hl
    ld (zeros),hl
    pop hl
have_ticks:
    push de
    ld de,10
    add iy,de
    pop de
    dec bc
    ld a,b                   ; BC begins at 4544 (upper byte is zero)
    or c
    jr nz,sum_loop
    push hl
    ld de,(guest+7)
    or a
    sbc hl,de
    pop hl
    ret nz
    ld de,(zeros)
    add hl,de
    ld de,frames
    or a
    sbc hl,de
    ld de,(guest+16)
    or a
    sbc hl,de
    ret nz
    ld hl,(zeros)
    ld de,(guest+13)
    or a
    sbc hl,de
    ret
