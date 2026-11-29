; Arthur ADL MOSlet in /mos; no startup-file writes, no port/reset operations.
    assume adl=1
    org 0b0000h
    jp start
    align 64
    db "MOS",0,1
    include "mos_api.inc"

guest: equ 040000h
frames: equ 4544
report_size: equ frames*10+33     ; ez80asm evaluates left to right

start:
    push af
    push bc
    push de
    push ix
    push iy
    ld de,armed
    call stat_file
    cp 4                      ; FR_NO_FILE: already disarmed
    jp z,ok
    or a
    jp nz,early_error
    ld a,(info+8)
    and 18h                   ; reject directory/volume
    jp nz,early_error
    ld hl,cwd
    ld bc,256
    MOSCALL ffs_getcwd
    or a
    jp nz,early_error
    ; Volatile MOS variable: a second invocation this boot may not run a game.
    ld hl,bootvar
    ld ix,0
    ld iy,0
    ld de,0
    ld c,0
    MOSCALL 031h              ; mos_readvarval, length only
    or a
    jr nz,guard_absent
    call exact_guard
    jp nz,early_error
    jp same_boot
guard_absent:
    cp 6                      ; FR_INVALID_NAME: that variable does not exist
    jp nz,early_error
    ld hl,bootvar
    ld ix,1
    ld iy,0
    ld c,1                    ; MOS_VAR_NUMBER
    MOSCALL 030h
    or a
    jp nz,early_error
    call exact_guard
    jp nz,early_error
    ld ix,arms
    xor a
    ld (launched),a
    ld (valid_n),a
next:
    ld hl,(ix+0)              ; ADL24 OK: dl path
    MOSCALL mos_cd
    or a
    jp nz,io_error
    ld de,attempt
    call stat_file
    or a
    jp z,existing
    cp 4
    jp nz,io_error
    ld a,(launched)
    or a
    jp nz,reset_msg           ; one game maximum per boot
    ; No report may predate this attempt, even if it appears valid.
    ld de,report
    call stat_file
    cp 4
    jp nz,io_error
    ld de,program
    call stat_file
    or a
    jp nz,io_error
    ld de,(ix+3)              ; ADL24 OK: dl frozen executable size
    call exact_size
    jp nz,io_error
    ld de,program
    ld bc,(ix+3)
    call read_guest
    jp nz,io_error
    ld a,(guest)
    cp 0c3h                   ; frozen images: JP entry, MOS/ADL header
    jp nz,io_error
    ld hl,guest+64
    ld de,mos_header
    ld b,5
    call bytes_equal
    jp nz,io_error
    ld hl,fil
    ld de,attempt
    ld c,fa_write+fa_create_new
    MOSCALL ffs_fopen
    or a
    jp nz,io_error
    ld hl,fil
    MOSCALL ffs_fclose
    or a
    jp nz,io_error
    ld a,1
    ld (launched),a
    ld hl,running
    call puts
    call label_arm
    ld hl,newline
    call puts
    push ix
    ld hl,empty               ; same ADL entry & empty arguments as MOS RUN
    call guest
    pop ix
    ; Guest is allowed to use its CWD; don't depend on its return value.
    ld hl,(ix+0)
    MOSCALL mos_cd
    or a
    jp nz,io_error
    jr inspect_report
existing:
    ld de,0                   ; ATTEMPT.TAG is intentionally empty
    call exact_size
    jp nz,io_error
inspect_report:
    call label_arm
    ld de,report
    call stat_file
    cp 4
    jr z,incomplete
    or a
    jp nz,io_error
    ld de,report_size
    call exact_size
    jr nz,incomplete
    ld de,report
    ld bc,report_size
    call read_guest
    jp nz,io_error
    call check_report
    jr nz,incomplete
    ld hl,valid_n
    inc (hl)
    ld hl,saved
    jr outcome
incomplete:
    ld hl,missing
outcome:
    call puts
    ld de,10
    add ix,de
    ld a,(ix+9)               ; zero in sentinel
    or a
    jp nz,next
    ld hl,armed
    ld de,done
    MOSCALL ffs_rename         ; exact private token, never touch autoexec here
    or a
    jr nz,io_error
    ld hl,summary
    call puts
    ld a,(valid_n)
    add a,'0'
    rst.lil 10h
    ld hl,finished
    jr leave_msg
reset_msg:
    ld hl,reset_text
leave_msg:
    call puts
    ld hl,cwd
    MOSCALL mos_cd
    or a
    jr nz,early_error
ok:
    ld hl,0
    jr leave
same_boot:
    ld hl,reset_text
    call puts
    jr ok
io_error:
    ld hl,cwd
    MOSCALL mos_cd
early_error:
    ld hl,error_text
    call puts
    ld hl,1
leave:
    pop iy
    pop ix
    pop de
    pop bc
    pop af
    ret

stat_file:
    ld hl,info
    MOSCALL ffs_stat
    ret
exact_guard:
    push iy
    pop hl
    ld de,bootvar
    ld b,bootvar_end-bootvar
    jp bytes_equal
    include "edlcheck.inc"

label_arm:
    ld a,(ix+9)
    rst.lil 10h
    ld hl,of_six
    call puts
    ld hl,(ix+0)
puts:
    ld bc,0
    xor a
    rst.lil 18h
    ret

arms: dl dir1,144408,72
    db '1'
    dl dir2,144408,72
    db '2'
    dl dir3,144408,72
    db '3'
    dl dir4,144408,512
    db '4'
    dl dir5,144408,512
    db '5'
    dl dir6,144431,512
    db '6'
    dl 0,0,0
    db 0                      ; no dependency on assembler's default fill
dir1: asciz "/NURPTEST/U1024"
dir2: asciz "/NURPTEST/U256"
dir3: asciz "/NURPTEST/U512"
dir4: asciz "/NURPTEST/A512"
dir5: asciz "/NURPTEST/A256"
dir6: asciz "/NURPTEST/SYNC"
program: asciz "nurples.bin"
report: asciz "DEADLINE.BIN"
attempt: asciz "ATTEMPT.TAG"
armed: asciz "/NURPTEST/ARMED.TAG"
done: asciz "/NURPTEST/DONE.TAG"
; Before the default Arthur variables in lookup order; verify the reported
; name because 3.0.2 can return an insertion neighbour for a missing name.
bootvar: asciz "!Nurples$C8Once"
bootvar_end:
mos_header: db "MOS",0,1
magic: db "EDL1"
of_six: asciz "/6 "
running: asciz "Running "
newline: db 13,10,0
saved: db " saved",13,10,0
missing: db " INCOMPLETE (not repeated)",13,10,0
summary: asciz "Console8 suite complete: "
finished: db "/6 reports saved. Disarmed. Return card for collection.",13,10,0
reset_text: db "Reset Console8 for the next run.",13,10,0
error_text: db "NURPTEST stopped: unexpected SD, MOS, or package state. Keep evidence.",13,10,0
empty: db 0
zeros: dl 0
launched: db 0
valid_n: db 0
fil: ds 64
info: ds 320
cwd: ds 256
