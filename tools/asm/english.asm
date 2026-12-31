; Keep the original GPU packet emitters, draw loops and allocation sizes.
.psx
.open exe_file, 0x8000f800
; MSG: 8-bit cells and ff end. Keep the ordering table mask at 00ffffff.
.org 0x80019ed8
    ori a1, zero, 0xff
.org 0x80019eec
    lbu v1, 0(s3)
.org 0x80019f28
    ori s6, s6, 0xffff
.org 0x80019f34
    lbu v1, 0(s3)
.org 0x80019fe4
    addiu s3, s3, 1
.org 0x8001a038
    lbu v1, 0(s3)
.org 0x8001a040
    ori v0, zero, 0xff
.close

.open pfs_file, 0x8009c520
; Set the width independently of the height at MSG init.
.org 0x800a15d8
    addiu v0, zero, 9
    sh v0, 0x3f0(v1)
    addiu v0, zero, 18
    sh v0, 0x3f2(v1)
    addiu v0, zero, 0x1f
    sh v0, 0x3f4(v1)
    addiu v0, zero, 0x7768
    sh v0, 0x3f6(v1)

; Staff: byte index into 10x10, 24px square cells. 0..94 are 12px
; singles. 95..253 are 24px pairs. fe tab and ff end as before.
.org 0x800b5974
    addiu v0, zero, 255
    lbu v1, 0(s5)
    lbu a0, 0(s5)
.org 0x800b59b8
    addiu v0, zero, 254
.org 0x800b59c0
    sltiu v0, v1, 95
.org 0x800b59cc
    addiu s5, s5, 1
    ; subtract 12 from sprite width for single glyphs
    sll a0, v0, 1
    addu v0, a0, v0
    sll v0, v0, 2
    subu v0, t4, v0
    sh v0, 0(s1)
    sh t4, 2(s1)
    move s4, zero
    addiu a0, zero, 10
    divu zero, v1, a0
    mflo a1
    mfhi a2
    nop
    nop
    divu zero, a1, a0
    mflo a3
    mfhi v0
    sll a0, a3, 6
    addiu a0, a0, 0x3c28
    sh a0, 6(s1)
    addiu a3, a3, 0x4a
    sh a3, 4(s1)
    multu a2, t4
    mflo a0
    sh a0, 0x18(sp)
    nop
    multu v0, t4
    mflo s2
    j 0x800b5b68
    nop
.org 0x800b5bd8
    addiu s5, s5, 1
.org 0x800b5c84
    addiu v0, zero, 255
    lbu v1, 0(s5)
    lbu a0, 0(s5)
.close

.open pfm_file, 0x8009c520
.if IS_ENGLISH
; Centre the two Tutorial menu prompts over the NEXT/CONTENTS/EXIT box (x=160).
.org 0x800dd574
    ori a0, zero, 0xffcd        ; "Select an option." (17*6=102px -> -51)
.org 0x800ddca8
    ori a0, zero, 0xffd3        ; "Choose a topic." (15*6=90px -> -45)
.endif
; In 480i the tutorial may show only one field. Double each bitmap row.
.org 0x800e13d8
    addiu v0, zero, 6
    sh v0, 0x3f0(v1)
    addiu v0, zero, 16
    sh v0, 0x3f2(v1)
    addiu v0, zero, 0xd
    sh v0, 0x3f4(v1)
    addiu v0, zero, 0x3ff3
    sh v0, 0x3f6(v1)
    addiu v0, zero, 0x80
    sb v0, 0x3fb(v1)
    sb v0, 0x3fa(v1)
    sb v0, 0x3f9(v1)
; The lesson banner occupies y=156..171. Keep the instruction pairs
; below it and separate their baselines by at least 18 lines.
.org 0x800dfc38
    addiu a0, zero, 34
    ori a1, zero, 0xffbe
.org 0x800dfc48
    addiu a0, zero, 34
    ori a1, zero, 0xffd0
; Full prose pages have no icon banner.
.org 0x800dfc90
    ori a1, zero, 0xffbe
.org 0x800dfcb8
    ori a1, zero, 0xffbe
; Two-line button lessons: keep line 1 above the top button pill (0xffaa = -86,
; 2px higher than original 0xffac for the 16px font) and align all four to x=58.
.org 0x800dfd3c
    addiu a0, zero, 58
    ori a1, zero, 0xffaa
.org 0x800dfd4c
    addiu a0, zero, 58
    ori a1, zero, 0xffd0
.org 0x800dfd84
    addiu a0, zero, 58
    ori a1, zero, 0xffaa
.org 0x800dfd94
    addiu a0, zero, 58
.org 0x800dfe18
    addiu a0, zero, 58
    ori a1, zero, 0xffaa
.org 0x800dfe28
    addiu a0, zero, 58
.org 0x800dfeac
    addiu a0, zero, 58
    ori a1, zero, 0xffaa
.org 0x800dfebc
    addiu a0, zero, 58
    ori a1, zero, 0xffd0
.close
