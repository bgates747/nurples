; Separate untimed appliance. Same production startup, module, buffers and
; move grammar as the scored game. No level starts and no EPS1 is written.
native_visual_smoke:
    call reset_runtime_tables
    ld hl,native_smoke_before
    ld bc,native_smoke_before_end-native_smoke_before
    rst.lil 18h
    call native_smoke_hold
    ld hl,native_smoke_state
    ld bc,native_smoke_state_end-native_smoke_state
    rst.lil 18h
    ld a,6
    ld (native_run+7),a     ; unique token 6; request acknowledgement
    ld a,1
    ld (native_run+9),a
    ld hl,native_run
    ld bc,17
    ld de,0603h            ; token 6, DONE
    call native_query
    jr nc,@end
    ld hl,1
    ld (native_sends),hl
    ld (native_poses),hl
    ld a,1
    ld (bench_complete),a
    call vdu_sprite_update
    call native_smoke_hold
@end:
    ld a,1
    ld (game_exit_requested),a
    ret
native_smoke_hold:
    ld b,240               ; a visible dwell, not a timing measurement
@wait:
    call vdu_vblank
    djnz @wait
    ret
native_smoke_before:
    db 23,27,4,12,23,27,10,4,23,27,13
    dw 180,160
    db 23,27,11,23,27,15
native_smoke_before_end:
native_smoke_state:
    db 23,0,160
    dw native_args
    db 5,0c2h
    dw 0,7
    db 1,12,0              ; one ship, same ID, visibly larger bitmap
    dw 300,160
native_smoke_state_end:
native_smoke_report:
    call native_diagnostic
    ld a,(native_failed)
    or a
    jr nz,@bad
    ld a,(bench_complete)
    or a
    jr z,@bad
    ld hl,agnb_fil
    ld de,native_smoke_name
    ld c,fa_write+fa_create_new
    FFSCALL ffs_fopen
    or a
    jr nz,@bad
    ld hl,agnb_fil
    ld de,native_sends      ; adjacent 24-bit counters reconciled by entry 1
    ld bc,6
    FFSCALL ffs_fwrite
    or a
    jr nz,@close
    ld hl,6
    sbc hl,bc
@close:
    push af
    ld hl,agnb_fil
    FFSCALL ffs_fclose
    or a
    jr z,@closed
    pop af
    jr @bad
@closed:
    pop af
    jr nz,@bad
    call printInline
    asciz "POSE SMOKE OK\r\n"
    ret
@bad:
    call printInline
    asciz "POSE SMOKE FAILED\r\n"
    ret
native_smoke_name: asciz "SMOKE.BIN"
