; Lives in the MOSlet, not in game data. Entered via U256's original JP NC.
; First snapshot is the guest's saved mismatch, not a reread of MOS sysvars.
mode_probe:
    push af
    push bc
    push de
    push hl
    push ix
    push iy
    ld a,(04c379h)            ; playfield_display_status
    cp 4
    jp nz,probe_end
    ld a,(04c37ah)            ; playfield_display_checkpoint
    cp 1
    jp nz,probe_end
    ld hl,04c37bh
    ld de,first_snapshot
    ld bc,8
    ldir
    call 041844h              ; original vdu_query_mode: fresh cursor fence then &86
    jr c,probe_reply
    ld (query_status),a       ; 1 cursor timeout or 3 query timeout; no stale snapshot
    jr probe_write
probe_reply:
    ld a,(ix+27h)
    ld (second_snapshot),a
    ld a,(ix+15h)
    ld (second_snapshot+1),a
    ld hl,0
    ld l,(ix+0fh)
    ld h,(ix+10h)
    ld (second_snapshot+2),hl
    ld l,(ix+11h)
    ld h,(ix+12h)
    ld (second_snapshot+5),hl
probe_write:
    ld a,1
    ld (probe_io),a
    ld hl,fil
    ld de,probe_name
    ld c,fa_create_new+fa_write
    MOSCALL ffs_fopen
    or a
    jr nz,probe_end
    ld hl,fil
    ld de,probe_record
    ld bc,record_end-probe_record
    MOSCALL ffs_fwrite
    or a
    jr nz,probe_close
    ld hl,record_end-probe_record
    sbc hl,bc
probe_close:
    push af
    ld hl,fil
    MOSCALL ffs_fclose
    or a
    jr nz,close_error
    pop af
    jr nz,probe_end
    ld a,2
    ld (probe_io),a
    jr probe_end
close_error:
    pop af
probe_end:
    pop iy
    pop ix
    pop hl
    pop de
    pop bc
    pop af
    jp 04c654h                ; original presentation_flow_fail; never retry or pass
expected_branch: db 0cdh,083h,0c3h,04h,0d2h,054h,0c6h,04h
probe_name: asciz "/NURPTEST/MODE014/U256/MODEPAIR.BIN"
probe_io: db 0
probe_record: db "MDP1"
first_snapshot: db 0,0,0,0,0,0,0,0
query_status: db 0
second_snapshot: db 0,0,0,0,0,0,0,0
record_end:
probe_saved: db "Mode snapshots saved in MODEPAIR.BIN.",13,10,0
not_saved: db "MODEPAIR.BIN write incomplete; keep card.",13,10,0
