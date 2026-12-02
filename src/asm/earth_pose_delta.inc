; Fixture only. A valid byte plus a frame byte per physical sprite number:
; frame 0 and frame 255 are both ordinary values. Only pose publication is
; conditional; explicit frame writers outside the pose path still go out.
df_cache: blkb 512,0
df_omitted: db 0 ; eligible formation poses only, per measured update (0..32)

df_entry: ; A=id -> HL=valid byte; destroys BC
    ld hl,0
    ld l,a
    add hl,hl
    ld bc,df_cache
    add hl,bc
    ret

df_forget_selected:
    ld a,(df_selected)
df_forget_id:
    call df_entry
    ld (hl),0
    ret

df_forget_all:
    push de
    ld hl,df_cache
    ld de,df_cache+1
    ld bc,511
    ld (hl),0
    ldir
    pop de
    ret

df_remember_selected: ; A=absolute frame, selected slot may differ from IY
    push af
    ld a,(df_selected)
    call df_entry
    ld (hl),1
    inc hl
    pop af
    ld (hl),a
    ret

df_claim: ; IY=actor; A=desired frame, carry iff command is needed
    ld a,(iy+sprite_id)
    call df_entry
    ld a,(hl)
    or a
    ld (hl),1
    inc hl
    ld a,(iy+sprite_frame)
    jr z,@write
    cp (hl)
    ret z ; CP equal also clears carry
@write:
    ld (hl),a
    scf
    ret

df_publish_ordinary:
    call df_claim
    ret nc
    jp df_send_absolute

; Same pose order as the control. The common bytes are still emitted even on
; a cache hit. Build variable-length batches in their final transmit buffer.
df_publish:
    ld hl,pose_frame_n
    inc (hl)
    .if pose_direct
    ld a,(iy+sprite_id)
    call vdu_sprite_select
    call df_claim
    jr nc,@direct_hit
    call df_send_absolute
    ld hl,pose_frame_sends
    inc (hl)
    jr @move
@direct_hit:
    ld hl,df_omitted
    inc (hl)
@move:
    ld hl,pose_frame_sends
    inc (hl)
    inc (hl)
    ld bc,(iy+sprite_x)
    ld de,(iy+sprite_y)
    jp vdu_sprite_move_abs168
    .else
    ld ix,(pose_cursor)
    ld (ix+0),23
    ld (ix+1),27
    ld (ix+2),4
    ld a,(iy+sprite_id)
    ld (ix+3),a
    ld (df_selected),a ; same logical ordering; existing barriers precede any outside writer
    call df_claim
    jr nc,@batch_hit
    ld (ix+4),23
    ld (ix+5),27
    ld (ix+6),10
    ld (ix+7),a
    lea ix,ix+4
    jr @batch_move
@batch_hit:
    ld hl,df_omitted
    inc (hl)
@batch_move:
    ld (ix+4),23
    ld (ix+5),27
    ld bc,(iy+sprite_x)
    ld hl,origin_left*256
    add hl,bc
    ld (ix+6),hl ; ADL24: disposable move opcode, X low, X high
    ld (ix+6),13
    ld a,(ix+8)
    ld bc,(iy+sprite_y)
    ld hl,origin_top*256
    add hl,bc
    ld (ix+8),hl ; ADL24: saved X high, Y low, Y high
    ld (ix+8),a
    lea hl,ix+11
    ld (pose_cursor),hl
    ret
    .endif
