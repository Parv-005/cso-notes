"""Memory aids shown under each Unit-1 figure: shape (the skeleton), draw (the order to draw it in), hook (mnemonic)."""

MEMO = {
    'F1': dict(
        shape='Four small sketches of the same register, zooming in step by step.',
        hook='<b>Box → bits → bit numbers → halves.</b> Bits are numbered from 0 at the right; PC(H) = 15–8, PC(L) = 7–0.'),
    'F2': dict(
        shape='Left: R1 above R2, control box feeding R2. Right: clock and one Load pulse.',
        draw=['R1 on top, R2 below, an arrow between them with a slash and “n”.',
              'Control circuit on the left; its output P goes into R2 at “Load”.',
              'Clock arrow into the bottom of R2.',
              'Timing: regular clock; Load goes high just after edge <i>t</i> and stays for one period; mark “transfer occurs here” at <i>t</i> + 1.'],
        hook='<b>P opens the gate for one clock; the copy happens at the NEXT edge.</b>'),
    'F3': dict(
        shape='Bus bar on top, four MUXes in a row, four registers below.',
        draw=['Bus bar across the top.', 'MUX 3, 2, 1, 0 left to right, each output up to the bus.',
              'S1 and S0 lines running through all four MUXes.', 'Under MUX i write A<sub>i</sub>, B<sub>i</sub>, C<sub>i</sub>, D<sub>i</sub> on inputs 0–3.'],
        hook='<b>MUX number = bit number; input number = register</b> (0 A, 1 B, 2 C, 3 D). Rule: n registers of k bits → <b>k MUXes of n × 1</b>.'),
    'F4': dict(
        shape='(a) A triangle with a control line from below. (b) A decoder on the left, four triangles stacked, all outputs tied to one line.',
        draw=['2 × 4 decoder with S1, S0, E.', 'Four buffers with inputs A0, B0, C0, D0.',
              'Decoder outputs 0–3 to the bottoms of the buffers.', 'Tie all buffer outputs to one vertical bus line.'],
        hook='<b>The decoder lets only ONE buffer speak</b>; the others are disconnected (high impedance).'),
    'F5': dict(
        shape='One box with arrows on three sides.',
        hook='<b>Address always comes from AR.</b> Read: M → DR. Write: R1 → M.'),
    'F6': dict(
        shape='Four FA boxes in a row; carries run right to left.',
        draw=['FA boxes left to right for bits 3, 2, 1, 0.', 'B<sub>i</sub>, A<sub>i</sub> on top; S<sub>i</sub> below.',
              'C0 enters at the right, C4 leaves at the left.'],
        hook='<b>Like adding on paper</b>: start at the right, the carry moves left.'),
    'F7': dict(
        shape='The 4-bit adder with an XOR gate on every B input; M goes to every XOR and to C0.',
        hook='<b>M = 0 “Mode add”, M = 1 “Minus”</b>: XOR flips B to B′ and C0 = 1 adds the +1 of the 2′s complement.'),
    'F8': dict(
        shape='The adder again, but with half adders and only A inputs; a “1” goes into the right end.',
        hook='<b>Incrementer = adder with B = 0000 and C0 = 1</b>, so half adders are enough.'),
    'F9': dict(
        shape='Four identical rows: MUX (B, B′, 0, 1) → FA ← A; the carry runs down the right.',
        draw=['One row: B line, a branch through an inverter for B′, constants 0 and 1 → 4 × 1 MUX.',
              'MUX output Y into the FA; A goes over the top into the FA; D out to the right.',
              'Copy the row 4 times; C<sub>in</sub> into the top FA, the carry chain down, C<sub>out</sub> at the bottom.'],
        hook='Y for S1S0 = 00, 01, 10, 11 is <b>“B, B-bar, Zero, One”</b> → add, subtract, increment, decrement. Always <b>D = A + Y + C<sub>in</sub></b>.'),
    'F10': dict(
        shape='Two rails A<sub>i</sub>, B<sub>i</sub> → four gates → one 4 × 1 MUX → E<sub>i</sub>.',
        hook='Gates in the order you learnt them: <b>AND, OR, XOR, NOT</b> = S1S0 00, 01, 10, 11.'),
    'F11': dict(
        shape='Four panels; each is a register with arrows showing where the bits go.',
        hook='<b>Logical</b>: a 0 walks in. <b>Circular</b>: the bit that falls off walks round to the other end. '
             '<b>Arithmetic right</b>: the sign bit stays and copies itself.'),
    'F12': dict(
        shape='Four 2 × 1 MUXes stacked, one S line to all of them.',
        hook='<b>S = 0: take from the left neighbour</b> (A<sub>i+1</sub>) = shift right; <b>S = 1: from the right neighbour</b> (A<sub>i−1</sub>) = shift left. The end MUXes get IR and IL.'),
    'F13': dict(
        shape='Two grey boxes (arithmetic, logic) and two plain lines (A<sub>i+1</sub>, A<sub>i−1</sub>) into one tall 4 × 1 MUX.',
        hook='MUX inputs top to bottom: <b>Arithmetic, Logic, shift Right, shift Left</b> (“A-L-R-L”) for S3S2 = 00, 01, 10, 11.'),
    'F14': dict(
        shape='Top half: Y-MUX → FA (arithmetic). Bottom half: AND, OR, shr, shl → L-MUX. Right: a 2 × 1 MUX on S2.',
        hook='<b>S2 is the family</b> (0 arithmetic, 1 logic/shift), <b>S1S0 the member</b>. C<sub>in</sub> = S1 ⊕ S0.'),
    'F15': dict(
        shape='Left: two bars (opcode | address, and a 16-bit operand). Right: memory split into instructions and data, with AC below.',
        hook='<b>4 + 12 = 16 bits; 2<sup>12</sup> = 4096 words.</b> One register (AC) does the work.'),
    'F16': dict(
        shape='Two memory columns with arrows: direct makes one hop, indirect makes two.',
        hook='<b>Direct: 22 → 457</b> (one hop). <b>Indirect: 35 → 300 → 1350</b> (two hops). Hops + the fetch = memory references: <b>2 vs 3</b>.'),
    'F17': dict(
        shape='Memory box on the left; registers in two columns, small I/O registers at the bottom.',
        hook='Sizes by job: <b>addresses 12 bits</b> (AR, PC), <b>data 16 bits</b> (DR, AC, IR, TR), <b>characters 8 bits</b> (INPR, OUTR).'),
    'F18': dict(
        shape='A tall bus bar on the right; units stacked down the left in code order.',
        draw=['Tall bus bar on the right (“S2 S1 S0 select the source”).',
              'Memory at the top (code 7), Read and Write on top; AR′s address line loops up on the left into memory.',
              'AR 1, PC 2, DR 3 going down; each has an arrow out to the bus with its number and an arrow in from the bus.',
              'Adder and logic (with E beside it), then AC 4 under it: AC is loaded only from the adder.',
              'INPR (feeds the adder), IR 5, TR 6, and OUTR at the bottom (to the printer).'],
        hook='Top to bottom follows the codes: <b>“A Proper Diet Avoids Illness, Try it”</b> = AR 1, PC 2, DR 3, AC 4, IR 5, TR 6, with Memory 7 (= 111) on top.'),
    'F19': dict(
        shape='Three 16-bit bars. The first starts with I + opcode; the other two start with 0111 and 1111.',
        hook='<b>Opcode 111 means “no memory”</b>; then I chooses Register (I = 0 → 7xxx) or I/O (I = 1 → Fxxx).'),
    'F20': dict(
        shape='IR on top split 1 | 3 | 12 bits; three things go down from it; sequence counter at the bottom; a big gate box on the right.',
        draw=['IR: bit 15 | bits 14–12 | bits 11–0.', 'Bit 15 → I flip-flop. Bits 14–12 → 3 × 8 decoder → D0…D7. Bits 11–0 → straight to the gates.',
              'Sequence counter (INR, CLR, clock) → 4 × 16 decoder → T0…T15.', 'Everything into “control logic gates” → control outputs.'],
        hook='The gates get <b>WHAT</b> (D0–D7), <b>WHEN</b> (T0–T15) and <b>HOW</b> (I, bits 0–11).'),
    'F21': dict(
        shape='A staircase: T0, T1, T2, T3, T4 each high for one clock; D3 steps up and stays; CLR SC is high during T4.',
        hook='Example <b>D3T4: SC ← 0</b> (STA ends at T4), so the staircase restarts at T0.'),
    'F22': dict(
        shape='<b>3 boxes → 1 diamond (D7) → 2 diamonds (I) → 4 endings.</b>',
        draw=['Start, SC ← 0.', 'T0: AR ← PC.', 'T1: IR ← M[AR], PC ← PC + 1.', 'T2: decode, AR ← IR(0–11), I ← IR(15).',
              'D7? 0 to the left (memory-reference), 1 to the right.',
              'Left I: 1 → AR ← M[AR], 0 → nothing; both → execute MRI from T4.',
              'Right I: 1 → execute I/O, 0 → execute register-reference (at T3).'],
        hook='Remember <b>“3-2-4”</b>. Fetch is <b>“PC to AR, read and bump, decode”</b>. The left side needs memory (so it fetches the address); on the right, <b>I stands for I/O</b>.'),
    'F23': dict(
        shape='Two memory columns: before (PC = 21, AR = 135) and after (135 holds 21, PC = 136).',
        hook='BSA = <b>“Bookmark, Start After”</b>: write the bookmark (return address) in the first word, start one word later, come back with BUN 135 I.'),
    'F24': dict(
        shape='Seven small columns, one per instruction; each box is one clock pulse from T4.',
        hook='Number of pulses: <b>AND 2, ADD 2, LDA 2, STA 1, BUN 1, BSA 2, ISZ 3</b> (“2-2-2-1-1-2-3”). Anything that uses the operand starts with DR ← M[AR].'),
    'F25': dict(
        shape='Three columns: terminal | interfaces | registers, with AC at the far right. Output on the top row, input on the bottom row.',
        hook='<b>Out goes along the top</b> (AC → OUTR → transmitter → printer); <b>in comes along the bottom</b> (keyboard → receiver → INPR → AC). Each register has its flag under it.'),
    'F26': dict(
        shape='Diamond R on top; left column: instruction cycle then three checks; right column: four interrupt boxes; R ← 1 in the middle.',
        hook='Left asks <b>“Allowed? (IEN) Anyone waiting? (FGI, FGO)”</b> → set R. Right: <b>save PC in 0, go to 1, interrupts off</b>.'),
    'F27': dict(
        shape='Two memory columns: before (PC = 256) and after (location 0 holds 256, PC = 1).',
        hook='<b>Location 0 = where I came from, location 1 = where to go</b> (BUN 1120). The I/O program returns with BUN 0 I.'),
    'F28': dict(
        shape='Fig. 8.3 on the left (with R′ added to T0–T2) + the interrupt cycle column on the right.',
        hook='Nothing new: <b>instruction cycle + interrupt column</b>. RT0, RT1, RT2 = <b>“zero, save, one-off”</b>: AR ← 0, TR ← PC; M[AR] ← TR, PC ← 0; PC ← PC + 1, IEN ← 0, R ← 0, SC ← 0.'),
    'F29': dict(
        shape='Five AND gates on the left; the top three go through one OR into LD; the 4th goes to INR, the 5th to CLR.',
        hook='Collect every statement that changes AR: <b>3 loads</b> (R′T0, R′T2, D7′IT3), <b>1 increment</b> (D5T4 = BSA), <b>1 clear</b> (RT0 = interrupt).'),
    'F30': dict(
        shape='(a) A JK flip-flop with one AND on J and an OR on K. (b) An encoder: 7 inputs in, 3 outputs out.',
        hook='<b>ION sets IEN (J); IOF or the interrupt cycle resets it (K).</b> Encoder: input x<sub>k</sub> gives code k.'),
    'F31': dict(
        shape='Adder and logic box (DR, INPR and AC feedback in) → AC → bus; control gates under AC.',
        hook='<b>Everything AC receives goes through the adder.</b> Three inputs, one output.'),
    'F32': dict(
        shape='Seven AND gates into one OR → LD; two lone AND gates → INR and CLR.',
        hook='The seven LD sources: <b>AND, ADD, DR</b> (memory-reference at T5), <b>INPR</b> (I/O), <b>COM, SHR, SHL</b> (register-reference). INR = INC (rB5), CLR = CLA (rB11).'),
    'F33': dict(
        shape='Seven AND gates (a data bit + a control name) → one big OR → AC(i).',
        hook='<b>The same seven names as Fig. 11.4, in the same order.</b> Only one is 1 at a time, so the OR just passes that bit.'),
    'F34': dict(
        shape='A spine of three diamonds with one side box each; everything loops back to “Scan next line”.',
        draw=['First pass → LC ← 0 → Scan next line.', 'Label? yes → store the symbol with LC.', 'ORG? yes → set LC.',
              'END? yes → go to the second pass; no → increment LC.', 'Every side box loops back to Scan.'],
        hook='<b>“L-O-E”</b>: Label, ORG, END. Pass 1 only builds the label table.'),
    'F35': dict(
        shape='A spine of lookups: Pseudo? → MRI? → valid non-MRI? → error; every path ends in “Increment LC” and loops back.',
        hook='<b>“P-M-N-E”</b>: Pseudo, MRI, Non-MRI, Error. An MRI word = opcode (bits 2–4) + address from the table (bits 5–16) + the I bit.'),
    'F36': dict(
        shape='One long spine: set-up, “cir” the multiplier, test E, “cil” the multiplicand, count; one side branch (add) and one loop back.',
        draw=['CTR ← −8, P ← 0 at the top.', 'E ← 0 (the loop starts here) → AC ← Y → cir EAC → Y ← AC.',
              'Diamond E? : = 1 → P ← P + X → E ← 0 on the right; = 0 straight down.',
              'AC ← X → cil EAC → X ← AC → CTR ← CTR + 1.', 'Diamond CTR? : = 0 → Stop; ≠ 0 → back up to E ← 0.'],
        hook='<b>“Right the multiplier, left the multiplicand”</b>: CIR tests the next bit of Y, CIL doubles X. Add X to P only when the bit is 1.'),
}
