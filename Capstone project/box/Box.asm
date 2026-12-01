// Box.asm - Ansh Khan, Roll 2501010163, K = 63
// Box: starts row 63, 20 rows tall, 64 pixels wide (4 words)
// Start address = SCREEN + 32*63 = 16384 + 2016 = 18400
// Key pressed -> black box. Key released -> box disappears.

(LOOP)
    @color
    M=0            // default colour = white (0)
    @KBD
    D=M            // read keyboard
    @DRAW
    D;JEQ          // no key -> keep white
    @color
    M=-1           // key pressed -> black (all 16 bits = 1)

(DRAW)
    @18400
    D=A
    @addr
    M=D            // addr = first word of row 63
    @20
    D=A
    @rows
    M=D            // rows = 20

(ROWLOOP)
    @4
    D=A
    @cols
    M=D            // cols = 4 words per row
    @addr
    D=M
    @ptr
    M=D            // ptr = start of this row

(COLLOOP)
    @color
    D=M
    @ptr
    A=M
    M=D            // RAM[ptr] = color (paint 16 pixels)
    @ptr
    M=M+1          // next word
    @cols
    M=M-1
    D=M
    @COLLOOP
    D;JGT          // repeat until 4 words done

    @32
    D=A
    @addr
    M=D+M          // move down one screen row (+32 words)
    @rows
    M=M-1
    D=M
    @ROWLOOP
    D;JGT          // repeat until 20 rows done

    @LOOP
    0;JMP          // start again forever
