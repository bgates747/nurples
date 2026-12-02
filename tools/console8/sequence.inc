; Six original Earth programs in one MOSlet invocation. No autoexec, reset,
; firmware commands or game changes. Absolute executable paths, new report CWDs.
    assume adl=1
    org 0b0000h
    jp start
    align 64
    db "MOS",0,1
    include "mos_api.inc"
guest: equ 040000h
frames: equ 4544
report_size: equ frames*10+33
start:
    push af
    push bc
    push de
    push ix
    push iy
    ld hl,cwd
    ld bc,256
    MOSCALL ffs_getcwd
    or a
    jp nz,error
    call cd_base
    jp nz,failed
    ld de,busy
    call absent
    jp nz,failed
    ld de,done
    call absent
    jp nz,failed
    ld de,armed
    call stat_file
    or a
    jp nz,failed
    ld de,0
    call exact_size
    jp nz,failed
    ld hl,armed
    ld de,busy
    MOSCALL ffs_rename
    or a
    jp nz,failed
    ld ix,arms
next:
    call cd_arm
    jp nz,failed
    ld de,report
    call absent
    jp nz,failed
    ld de,returned
    call absent
    jp nz,failed
    ld de,(ix+9)            ; original executable, outside this report directory
    call stat_file
    or a
    jp nz,failed
    ld de,(ix+3)
    call exact_size
    jp nz,failed
    ld de,(ix+9)
    ld bc,(ix+3)
    call read_guest
    jp nz,failed
    ld a,(guest)
    cp 0c3h
    jp nz,failed
    ld hl,guest+64
    ld de,header
    ld b,5
    call bytes_equal
    jp nz,failed
    .if mode_diag
    ld hl,(ix+9)
    ld de,p2
    or a
    sbc hl,de
    jr nz,no_patch
    ld hl,059fa5h             ; unique select call + JP NC in the pinned U256
    ld de,expected_branch
    ld b,8
    call bytes_equal
    jp nz,failed
    ld hl,mode_probe
    ld (059faah),hl           ; only the failure destination, only in guest RAM
no_patch:
    .endif
    ld de,attempt
    call mark_new
    jp nz,failed
    ld hl,running
    call puts
    ld hl,(ix+0)
    call puts
    ld hl,newline
    call puts
    push ix
    ld hl,empty
    call guest
    pop ix
    .if mode_diag
    ld a,(probe_io)
    or a
    jr z,no_probe_result
    ld hl,not_saved
    cp 2
    jr nz,print_probe
    ld hl,probe_saved
print_probe:
    call puts
no_probe_result:
    .endif
    call cd_arm
    jp nz,failed
    ld de,report
    call stat_file
    or a
    jp nz,failed
    ld de,report_size
    call exact_size
    jp nz,failed
    ld de,report
    ld bc,report_size
    call read_guest
    jp nz,failed
    call check_report
    jp nz,failed
    ld de,returned
    call mark_new            ; records return to launcher, not just game report save
    jp nz,failed
    ld de,12
    add ix,de
    ld a,(ix+0)
    or (ix+1)
    or (ix+2)
    jp nz,next
    call cd_base
    jr nz,failed
    ld hl,busy
    ld de,done
    MOSCALL ffs_rename
    or a
    jr nz,failed
    ld hl,cwd
    MOSCALL mos_cd
    or a
    jr nz,error
    ld hl,finished
    call puts
    ld hl,0
    jr leave
failed:
    ld hl,cwd
    MOSCALL mos_cd
error:
    ld hl,errmsg
    call puts
    ld hl,1
leave:
    pop iy
    pop ix
    pop de
    pop bc
    pop af
    ret
cd_arm:
    call cd_base
    ret nz
    ld hl,(ix+0)
    MOSCALL mos_cd
    or a
    ret
cd_base:
    ld hl,base
    MOSCALL mos_cd
    or a
    ret
absent:
    call stat_file
    cp 4                    ; FR_NO_FILE only
    ret
mark_new:
    ld hl,fil
    ld c,fa_write+fa_create_new
    MOSCALL ffs_fopen
    or a
    ret nz
    ld hl,fil
    MOSCALL ffs_fclose
    or a
    ret
puts:
    ld bc,0
    xor a
    rst.lil 18h
    ret
stat_file:
    ld hl,info
    MOSCALL ffs_stat
    ret
    include "edlcheck.inc"
; First nine bytes match the cold launcher's fields used by check_report.
arms: dl u1,144408,72,p1
    dl u2,144408,72,p2
    .if mode_diag
    dl 0
    .else
    dl u3,144408,72,p3
    dl a1,144408,512,p4
    dl a2,144408,512,p5
    dl s1,144431,512,p6
    dl 0
    .endif
u1: asciz "U1024"
u2: asciz "U256"
u3: asciz "U512"
a1: asciz "A512"
a2: asciz "A256"
s1: asciz "SYNC"
p1: asciz "/NURPTEST/U1024/nurples.bin"
p2: asciz "/NURPTEST/U256/nurples.bin"
p3: asciz "/NURPTEST/U512/nurples.bin"
p4: asciz "/NURPTEST/A512/nurples.bin"
p5: asciz "/NURPTEST/A256/nurples.bin"
p6: asciz "/NURPTEST/SYNC/nurples.bin"
    .if mode_diag
base: asciz "/NURPTEST/MODE014"
    .endif
    .if vdpl-mode_diag
base: asciz "/NURPTEST/VDPL014"
    .endif
    .if 1-vdpl
base: asciz "/NURPTEST/STOCK"
    .endif
armed: asciz "ARMED.TAG"
busy: asciz "BUSY.TAG"
done: asciz "DONE.TAG"
attempt: asciz "ATTEMPT.TAG"
returned: asciz "RETURN.TAG"
report: asciz "DEADLINE.BIN"
running: asciz "Running "
newline: db 13,10,0
    .if mode_diag
finished: db "2/2 returned; no startup mismatch reproduced.",13,10,0
    include "mode_probe.inc"
    .else
finished: db "6/6 returned; reports saved. Suite complete.",13,10,0
    .endif
errmsg: db "Suite stopped: keep evidence; do not restart.",13,10,0
magic: db "EDL1"
header: db "MOS",0,1
empty: db 0
zeros: dl 0
fil: ds 64
info: ds 320
cwd: ds 256
