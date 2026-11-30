"""Memory aids shown under each Unit-2 figure: shape (the skeleton), draw (the order to draw it in), hook (mnemonic)."""

MEMO = {
    'F1': dict(
        shape='Four boxes in a row with a loop back underneath.',
        draw=['Sequencer → CAR → control memory (ROM) → control data register → “control word” out.',
              '“External input” arrow into the sequencer from above.', 'Loop from the data register back to the sequencer: “next-address information”.'],
        hook='Left to right: <b>“Some Computers Run Daily”</b> = Sequencer, CAR, ROM, Data register.'),
    'F2': dict(
        shape='Two columns side by side, both starting from the instruction register.',
        hook='<b>Hardwired: signals come from GATES</b> (decoder + logic + timing). <b>Microprogrammed: signals come from MEMORY</b> (mapping → sequencer → control memory, with a loop back).'),
    'F3': dict(
        shape='CAR in the middle, control memory below it, the multiplexer above it with four roads coming in.',
        draw=['CAR in the centre, clock on its left; control memory below.', 'Multiplexers above CAR.',
              'Road 1: instruction code → mapping logic → MUX (from the top).',
              'Road 2: CAR → incrementer → MUX (loops round on the right).',
              'Road 3: incrementer → SBR → MUX (for CALL / RET).',
              'Road 4: branch address from control memory → MUX (loops round the far right).',
              'Branch logic on the left: status bits in, “select a status bit” from control memory, its output selects the MUX.'],
        hook='Four roads into CAR: <b>“I-B-M-S”</b> = Incrementer, Branch, Mapping, Subroutine register.'),
    'F4': dict(
        shape='Three rows of bit boxes: opcode → 0 xxxx 00.',
        hook='<b>Address = opcode × 4</b>: a 0 in front, 00 at the end, so each routine gets 4 words. 1011 → 44.'),
    'F5': dict(
        shape='Read → execute → BR? → four branches → back to read.',
        hook='BR = <b>“Jump, Call, Return, Map”</b> for 00, 01, 10, 11. Only JMP and CALL test the CD condition; RET and MAP always happen.'),
    'F6': dict(
        shape='Control unit (SBR, CAR, control memory) in a dashed box at bottom-left; AR and PC column; memory top-right; DR; ALU and AC bottom-right.',
        hook='<b>No bus and no IR</b>: multiplexers instead of a bus, and the instruction stays in DR. Sizes: memory 2048 × 16 (11-bit), control memory 128 × 20 (7-bit).'),
    'F7': dict(
        shape='Two bars: the instruction (I | opcode | address) and the microinstruction (six fields).',
        hook='<b>1-4-11 = 16</b> and <b>3-3-3-2-2-7 = 20</b> (F1 F2 F3 CD BR AD).'),
    'F8': dict(
        shape='Three 3 × 8 decoders on top; outputs go down-left to AR and down-right to the ALU.',
        hook='<b>Each decoder output is one control signal.</b> PCTAR (6) and DRTAR (5) both load AR; 5 also makes the MUX pick DR instead of PC.'),
    'F9': dict(
        shape='Fig. 2.1 again, plus a tester (MUX 2) and a decider (input logic).',
        draw=['MUX 1 with inputs 3 2 1 0 = MAP, SBR, AD, incrementer; CAR below it; control memory below CAR.',
              'Microinstruction fields at the bottom: micro-ops | CD | BR | AD.',
              'Incrementer to the right of CAR, feeding MUX 1 input 0 and SBR.',
              'MUX 2 bottom-left: inputs 1, I, S, Z, selected by CD → output T.',
              'Input logic top-left: BR (I1 I0) + T → S1 S0 to MUX 1, and L to load SBR.'],
        hook='<b>S1 = I1, S0 = I1I0 + I1′T, L = I1′I0T.</b> Read L as “load SBR only on a CALL that succeeds”.'),
    'F10': dict(
        shape='A row of 7 registers; a bus below them into MUX A and MUX B → ALU → back to the top; a decoder on the left.',
        hook='<b>“2 MUX, 1 ALU, 1 decoder”</b> and the control word <b>3-3-3-5</b> (SELA, SELB, SELD, OPR).'),
    'F11': dict(
        shape='A column of words 0–63, SP pointing at the top item, FULL and EMTY flags, DR below.',
        hook='Register stack: <b>PUSH = “up, then write”</b>; <b>POP = “read, then down”</b>. 64 words → 6-bit SP.'),
    'F12': dict(
        shape='One memory column: program (PC), data (AR), stack (SP) at the bottom, growing towards lower addresses.',
        hook='Memory stack: <b>PUSH = “down, then write”</b>; <b>POP = “read, then up”</b>. Three pointers into one memory: PC, AR, SP.'),
    'F13': dict(
        shape='One column per symbol showing the stack after it.',
        hook='<b>Number → push; operator → pop two, push one.</b> The stack grows by 1 for a number and shrinks by 1 for an operator.'),
    'F14': dict(
        shape='One column per symbol of 3 5 * 4 2 * +.',
        hook='Two products first (15, 8), then add: 23.'),
    'F15': dict(
        shape='One column per symbol of 3 4 + 2 6 + 10 * 8 + *.',
        hook='Left part 7, right part 8 → 80 → 88, finally 7 × 88 = 616.'),
    'F16': dict(
        shape='Instruction format bar; three registers (PC 200, R1 400, XR 100); memory addresses 200–202, 399, 400, 500, 600, 702, 800.',
        hook='The address chain <b>500 → 800 → 300</b> gives direct (800) and indirect (300); <b>600 = 500 + XR</b> (900); <b>702 = 500 + PC</b> (325); '
             'R1 = 400 → register 400, register indirect 700, autodecrement 399 → 450.'),
    'F17': dict(
        shape='An 8-bit ALU with four flag boxes underneath.',
        hook='<b>“Carry, Sign, Zero, oVerflow”</b>: C = C8, S = F7, Z = 1 if the result is all 0s, V = C7 ⊕ C8.'),
}
