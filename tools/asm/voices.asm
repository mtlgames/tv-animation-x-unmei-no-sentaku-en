; Runtime subtitles for the tutorial's spoken lines, drawn with the game's own msg_draw and lesson font.
; Speech is always keyed on SPU voice 1 (0x80025274; other effects skip that voice), so a line stays up
; exactly while that voice sounds. Code and lines ride on 2_T.MSG, which the tutorial keeps on the heap:
; the code is position independent and the EXE reaches it through msg_init's table pointer.
.psx
.open exe_file, 0x8000f800

; msg_draw checks both divides for zero and overflow. The cell width is never 0 or -1: jump over the
; checks and use their room.
.org 0x80019ef4
    b 0x80019f18
    nop
; Tutorial frame: run the code in 2_T.MSG.
run_subs:
    lui t0, 0x8002
    lw t0, 0x33f4(t0)       ; 2_T.MSG + 2
    nop
    addiu t0, t0, CODE - 2
    jr t0
    nop
new_line:
    .byte 0                 ; program + 1 of a line that has just started
shown:
    .byte 0                 ; 1 while a subtitle is drawn (read by tools/debug/voice_log.lua)
line:
    .halfword 0             ; its first string id
.org 0x80019f40
    b 0x80019f64
    nop
; SsUtKeyOnV for speech: a2 = program.
note_line:
    lui at, 0x8002
    addiu t8, a2, 1
    j 0x8007f7dc
    sb t8, lo(new_line)(at)
top:
    .word 0                 ; y of its first row

.org 0x8002534c
    jal note_line

.close

.open pfm_file, 0x8009c520
; End of every tutorial frame, before the packets are sent.
.org 0x800dc24c
    jal run_subs
.close

.open msg_file, 0x80130000  ; any base: only jumps into the EXE are absolute
.org 0x80130000 + CODE
draw_voice:
    addiu sp, sp, -0x40
    sw ra, 0x3c(sp)
    sw s0, 0x18(sp)
    sw s1, 0x1c(sp)
    sw s2, 0x20(sp)
    sw s3, 0x24(sp)
    sw s4, 0x28(sp)
    sw s5, 0x2c(sp)
    lui s4, 0x8002
    lbu t1, lo(new_line)(s4)
    sb zero, lo(shown)(s4)
    beqz t1, sounding
    lui t2, 0x800f
    ; line = T_ROWS + ROWS * (first[bank] + program + (Satsuki ? LINES : 0))
    lw t2, -0x79c8(t2)      ; tutorial object
    sb zero, lo(new_line)(s4)
    lbu t2, 0x29c(t2)       ; lesson, ff in the introduction
    lui t3, 0x8003
    addiu t2, t2, 1
    andi t2, t2, 0xff
    addu t2, t2, t0
    lb t4, (tops - draw_voice)(t2)
    lbu t2, (first - draw_voice)(t2)
    sw t4, lo(top)(s4)
    lbu t3, -0x7a84(t3)     ; guide: 0 Satsuki, 1 Seiichiro
    addu t1, t1, t2
    bnez t3, seiichiro
    addiu t1, t1, -1
    addiu t1, t1, LINES
seiichiro:
    li t2, ROWS
    multu t1, t2
    mflo t1
    addiu t1, t1, T_ROWS
    sh t1, lo(line)(s4)
sounding:
    lui t1, 0x1f80
    lhu t1, 0x1c1c(t1)      ; current envelope level of SPU voice 1
    lui s3, 0x8005
    beqz t1, done
    lw t1, 0x1820(s3)       ; packet buffer 0 or 1
    li t2, 0xb400
    multu t1, t2
    mflo t1
    li t2, 0x116200 + 0xb400 - 0x2c00 ; three full rows, five passes each
    addu t1, t1, t2
    lw t2, 0x182c(s3)       ; next packet, a physical address like the buffers
    lhu s1, lo(line)(s4)
    sltu at, t1, t2
    bnez at, done
    li t1, 1
    sb t1, lo(shown)(s4)
    lw s2, lo(top)(s4)
    li t0, ROWS
    sw t0, 0x30(sp)         ; rows left
next_row:
    lw t0, 0x33f4(s4)
    sll t1, s1, 1
    addu t1, t1, t0
    lhu t1, 0(t1)
    li t3, 0xff
    addu t1, t1, t0
    li s5, 0
width:
    lbu t2, 0(t1)
    addiu t1, t1, 1
    bne t2, t3, width
    addiu s5, s5, -3        ; half a 6px cell a letter
    addiu s5, s5, 3         ; x = -3 * length
    beqz s5, row_done
    addiu s5, s5, MIDDLE
    li s0, 0
; Packets added later are drawn first: white, then four black copies that end up under it.
pass:
    jal 0x800468e8
    move a0, zero
    lw a0, 4(v0)
    lw a1, 0x182c(s3)
    move a2, s5
    beqz s0, draw
    move a3, s2
    andi t0, s0, 1
    sll t0, t0, 1
    addu a2, a2, t0
    addiu a2, a2, -1
    andi t0, s0, 2
    addu a3, a3, t0
    addiu a3, a3, -1
draw:
    andi a2, a2, 0xffff
    andi a3, a3, 0xffff
    jal 0x80019e64
    sw s1, 0x10(sp)
    sw v0, 0x182c(s3)
    sb zero, 0x3f9(s4)      ; the font's tint
    sb zero, 0x3fa(s4)
    sb zero, 0x3fb(s4)
    addiu s0, s0, 1
    slti at, s0, 5
    bnez at, pass
    nop
    li t0, 0x80
    sb t0, 0x3f9(s4)
    sb t0, 0x3fa(s4)
    sb t0, 0x3fb(s4)
row_done:
    lw t0, 0x30(sp)
    addiu s1, s1, 1
    addiu t0, t0, -1
    sw t0, 0x30(sp)
    bnez t0, next_row
    addiu s2, s2, 16
done:
    lw ra, 0x3c(sp)
    lw s0, 0x18(sp)
    lw s1, 0x1c(sp)
    lw s2, 0x20(sp)
    lw s3, 0x24(sp)
    lw s4, 0x28(sp)
    lw s5, 0x2c(sp)
    j 0x80018e88            ; the call this hook replaced
    addiu sp, sp, 0x40
first:
    .incbin first_file
tops:
    .incbin tops_file
.close
