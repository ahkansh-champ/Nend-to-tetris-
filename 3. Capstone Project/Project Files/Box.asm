// Box.asm - Ansh Khan, roll 2501010163, K = 63
// Box: starts at row 63, 20 rows tall, 16*((63 mod 4)+1) = 64 pixels wide
//      (= 4 words) from the left edge.
// Key pressed -> black box; key released -> box cleared.
// Row 63 starts at SCREEN + 32*63 = SCREEN + 2016 = 18400.
// (To move the box down, change 2016 = 32*row.)

(LOOP)
    @KBD
    D=M
    @PRESSED
    D;JNE          // any key pressed -> draw black
    @color
    M=0            // no key -> draw white (clear)
    @DRAW
    0;JMP
(PRESSED)
    @color
    M=-1           // -1 = 1111111111111111 (16 black pixels)

(DRAW)
    @SCREEN
    D=A
    @2016          // 32 * 63
    D=D+A
    @addr
    M=D            // addr = first word of row 63
    @20
    D=A
    @rows
    M=D            // rows = 20

(ROW)
    @color
    D=M
    @addr
    A=M
    M=D            // word 0
    A=A+1
    M=D            // word 1
    A=A+1
    M=D            // word 2
    A=A+1
    M=D            // word 3  (4 words = 64 pixels)
    @32
    D=A
    @addr
    M=D+M          // addr += 32 (next row)
    @rows
    MD=M-1
    @ROW
    D;JGT          // repeat for 20 rows
    @LOOP
    0;JMP
