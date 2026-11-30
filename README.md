# CSO Notes (ITITC303)

Unit-wise study notes with diagrams and fully solved previous-year questions. Open `index.html` in a browser.

| Unit | Folder | Topic |
|---|---|---|
| 1 | `unit1/` | Basic computer: RTL and microoperations, ALSU, instructions, common bus, instruction cycle, interrupt, design, assembly programming |
| 2 | `unit2/` | Microprogrammed control (control memory, address sequencing, microprogram, sequencer) and CPU (general registers, stack/RPN, instruction formats, addressing modes) |
| 3 | `unit3/` | Computer arithmetic: add/subtract, Booth, array multiplier, division, floating point, BCD |
| 4 | `unit4/` | I/O organization: interface, asynchronous transfer, modes of transfer, interrupts, priority interrupt, DMA |
| 5 | `unit5/` | Memory organization (slides 1–25): hierarchy, main/auxiliary/associative memory, cache mapping, virtual memory, page replacement |

Each unit is a single self-contained `index.html` generated from `unitN/src/`. The list of units (titles, which are written) lives in
`units.py`; it drives the unit switcher in every sidebar, the previous/next links at the bottom of each unit, and the home-page cards.

```sh
python3 build_all.py                              # rebuild every unit + home cards
cd unit4/src && python3 build.py ../index.html    # rebuild one unit
```

Adding a unit: write `unitN/src/`, set `ready=True` for it in `units.py`, run `python3 build_all.py`, commit and push.

Inside solved answers, any mention of “Fig. X.Y” (or “Unit N, Fig. X.Y”) automatically gets that figure inserted next to it at build time (`figrefs.py`), so the answers are complete on their own. Answers never say “write the table of section X”: they use `{{inc:tbl|box|pre|ol|ul|p:SECTION[:N]}}`, which copies the N-th such element of that section into the answer at build time.
