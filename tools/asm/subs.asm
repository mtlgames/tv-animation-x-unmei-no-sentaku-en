; Runtime movie subtitles. The movie is 24-bit, so the text is composited into each
; decoded 16px slice in RAM just before the player uploads it (no STR re-encoding).
; The EXE has no free space (its zero runs are load buffers and BSS) and growing its load size
; breaks battle loading. So the payload rides on the end of the frontend overlay 1_PFS.B (the only
; one that plays movies): the EXE calls the overlay's init through a table, which now points at a
; stub that copies the payload up under the stack, which no scene writes (0x801FC000..0x801FF000).
.psx
.open exe_file, 0x8000f800

; Overlay init table: entry 0 = 1_PFS.B (originally 0x8009D70C), called right after it is loaded.
.org 0x8001b724
    .word 0x800ca520

; strNext: remember the decoded frame number and the movie record (s1).
.org 0x80027484
    jal save_frame
    nop

; DecDCTout callback: LoadImage(a0 = slice rect, a1 = RGB888 pixels).
.org 0x80027380
    jal draw_subs

.close

.open pfs_file, 0x8009c520
.org 0x800ca520             ; the original end of the file
    la t0, 0x800ca560
    la t1, 0x801fc800
    li t2, 0xfc0 / 4
copy:
    lw t3, 0(t0)
    addiu t0, t0, 4
    addiu t2, t2, -1
    sw t3, 0(t1)
    bnez t2, copy
    addiu t1, t1, 4
    j clear_source
    nop

.headersize 0x801fc800 - (0x800ca560 - 0x8009c520)
.org 0x801fc800
.area 0xfc0, 0
; The overlay's BSS may reach past its file: leave the RAM it was loaded into zeroed.
clear_source:
    lui t0, 0x800d
    addiu t0, t0, -0x5ae0   ; 0x800ca520
    li t2, 0x1000 / 4
clear:
    addiu t2, t2, -1
    sw zero, 0(t0)
    bnez t2, clear
    addiu t0, t0, 4
    j 0x8009d70c
    nop

save_frame:
    lw v0, 8(a0)            ; the replaced instruction: header frame number
    la t0, state
    sw s1, 4(t0)
    jr ra
    sw v0, 0(t0)

draw_subs:
    addiu sp, sp, -0x48
    sw a0, 0x28(sp)
    sw a1, 0x2c(sp)
    sw ra, 0x30(sp)
    sw s0, 0x34(sp)
    sw s1, 0x38(sp)
    sw s2, 0x3c(sp)
    sw s3, 0x40(sp)
    la t0, state
    lw t1, 0(t0)            ; frame
    lhu t2, 4(t0)           ; movie record, low half
    la t3, cues
find_cue:
    lhu t4, 0(t3)
    lhu t5, 2(t3)
    lhu t6, 4(t3)
    beqz t4, done
    lhu t7, 6(t3)
    bne t4, t2, next_cue
    sltu at, t1, t5
    bnez at, next_cue
    sltu at, t1, t6
    bnez at, found
next_cue:
    nop
    b find_cue
    addiu t3, t3, 8
found:
    la s0, text
    addu s0, s0, t7
    lhu s3, 0(a0)           ; slice x in VRAM halfwords; 3 bytes a pixel
    li at, 3
    divu zero, s3, at
    mflo s3
    sll s3, s3, 1           ; slice x in screen pixels

next_line:
    lbu s1, 0(s0)           ; x / 2, or ff after the last line
    li at, 0xff
    beq s1, at, done
    lbu s2, 1(s0)           ; top row
    sll s1, s1, 1
    addiu s0, s0, 2
    sw zero, 0(sp)          ; 8 rows of fill bits; bit 0 = slice x - 2
    sw zero, 4(sp)
    sw zero, 8(sp)
    sw zero, 12(sp)
    sw zero, 16(sp)
    sw zero, 20(sp)
    sw zero, 24(sp)
    sw zero, 28(sp)
next_char:
    lbu t0, 0(s0)
    addiu s0, s0, 1
    li at, 0xff
    beq t0, at, rows
    sll t1, t0, 3
    addu t1, t1, t0         ; 9 bytes a glyph
    la t2, font
    addu t2, t2, t1
    lbu t3, 8(t2)           ; advance
    subu t4, s1, s3
    addiu t4, t4, 2         ; bit position of this glyph
    addu s1, s1, t3
    slti at, t4, -7
    bnez at, next_char
    slti at, t4, 20
    beqz at, next_char
    li t5, 0
glyph_row:
    addu t6, t2, t5
    lbu t7, 0(t6)
    addu t8, sp, t5
    addu t8, t8, t5
    addu t8, t8, t5
    addu t8, t8, t5
    bltz t4, shift_right
    lw t9, 0(t8)
    b merge
    sllv t7, t7, t4
shift_right:
    subu t6, zero, t4
    srlv t7, t7, t6
merge:
    or t9, t9, t7
    addiu t5, t5, 1
    slti at, t5, 8
    bnez at, glyph_row
    sw t9, 0(t8)
    b next_char
    nop

rows:
    li t0, -2               ; row relative to the line top (glyph rows are doubled)
row:
    li t1, 0                ; dilated bits
    li t2, -2
spread:
    addu t3, t0, t2
    sltiu at, t3, 16
    beqz at, spread_next
    srl t3, t3, 1
    sll t3, t3, 2
    addu t3, sp, t3
    lw t4, 0(t3)
    nop
    or t1, t1, t4
spread_next:
    addiu t2, t2, 1
    slti at, t2, 3
    bnez at, spread
    nop
    beqz t1, row_next
    sll t2, t1, 1
    sll t3, t1, 2
    srl t4, t1, 1
    srl t5, t1, 2
    or t1, t1, t2
    or t1, t1, t3
    or t1, t1, t4
    or t1, t1, t5
    srl t1, t1, 2           ; outline bits, bit 0 = slice x
    li t2, 0                ; fill bits
    sltiu at, t0, 16
    beqz at, pixels
    srl t3, t0, 1
    sll t3, t3, 2
    addu t3, sp, t3
    lw t2, 0(t3)
    nop
    srl t2, t2, 2
pixels:
    lw t3, 0x28(sp)
    lw t4, 0x2c(sp)         ; buffer
    lhu t3, 4(t3)           ; rect width in halfwords
    addu t5, s2, t0         ; screen row
    sll t3, t3, 1           ; bytes a row
    multu t3, t5
    mflo t5
    addu t4, t4, t5
    li t6, 16
pixel:
    andi at, t1, 1
    beqz at, pixel_next
    andi at, t2, 1
    beqz at, put
    li t7, 16               ; outline
    li t7, 255
put:
    sb t7, 0(t4)
    sb t7, 1(t4)
    sb t7, 2(t4)
pixel_next:
    srl t1, t1, 1
    srl t2, t2, 1
    addiu t6, t6, -1
    bnez t6, pixel
    addiu t4, t4, 3
row_next:
    addiu t0, t0, 1
    slti at, t0, 18
    bnez at, row
    nop
    b next_line
    nop

done:
    lw a0, 0x28(sp)
    lw a1, 0x2c(sp)
    lw ra, 0x30(sp)
    lw s0, 0x34(sp)
    lw s1, 0x38(sp)
    lw s2, 0x3c(sp)
    lw s3, 0x40(sp)
    j 0x8005944c
    addiu sp, sp, 0x48

.align 4
state:
    .word 0, 0
cues:
    .incbin cue_file
.align 2
text:
    .incbin text_file
font:
    .incbin font_file
.endarea
.close
