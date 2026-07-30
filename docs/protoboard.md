# Building it on a 3×7 cm perfboard (hand-soldered)

For a one-off you don't need the fabbed PCB — the whole circuit fits in a **15 × 8 hole
corner (~36 × 18 mm)** of a standard **3 × 7 cm double-sided prototype board** (2.54 mm
pitch, isolated round pads), so you can cut/snap the board down to size. Every pad is its
own island, so **each connection is a jumper** you solder on the back.

## Wiring schematic

Same circuit as the fab PCB, drawn for the hand-build — the **wire colours match the
solder-map below**, so you can trace each net from schematic → board.

![Perfboard wiring schematic](protoboard-schematic.png)

*Drawn planar — **no wires cross**. The two rails run straight (+5 V top, GND middle),
and the blue ISG return has its own lane along the bottom. Every filled dot is a real
junction / solder joint.*

## Solder map (component side)

![Perfboard layout](protoboard-layout.png)

*Top view (component side). Colours = nets. The two **thick bare wires** are the power
rails (GND along the bottom row, +5 V along the top); **every other coloured line is an
insulated jumper** on the back — so the crossings you see (e.g. the blue ISG line passing
the ground drops) are not shorts.*

## Parts (same BOM as the PCB)
| Ref | Part | Package on board |
|---|---|---|
| U1 | ATtiny85 (pre-programmed) | DIP-8 — use a socket so you can re-flash |
| U2 | 78L05 | TO-92 |
| Q1 | BS170 | TO-92 |
| D1 | SS34 | SMB (SMD — see note) |
| C1 | 100 µF / ≥25 V | radial electrolytic |
| C2 | 100 nF | ceramic |
| R1 | 100 kΩ | ¼ W axial (stand it up vertically) |
| J1 | 3-pin | header or screw terminal → car harness |

## ⚠️ Watch the pinouts (flat side facing you, legs pointing down)
- **78L05 (TO-92):** left→right = **OUT · GND · IN**
- **BS170 (TO-92):** left→right = **D · G · S** (drain-gate-source — *mirror* of a 2N7000!)
- **ATtiny85 DIP-8:** pin 1 (dot/notch) top-left. Pin 4 = GND, pin 5 = PB0, pin 8 = VCC.
- **SS34 (SMB):** it's surface-mount — lay it flat bridging two adjacent pads and solder
  each end terminal to a pad. The **banded end = cathode** faces the +5 V regulator side.
  (If you'd rather, any through-hole 1N58xx / SS34 axial diode drops straight in instead.)

## Solder order (easiest first)
1. **Fit the two bare-wire rails first.** Strip a piece of solid-core wire and lay it flat
   along the **bottom row = GND** and a shorter one along the **top row = +5 V**; tack every
   pad it crosses. These give you a rail to drop grounds/power into.
2. **DIP-8 socket** for the ATtiny (cols shown; pin 1 top-left). Don't insert the chip yet.
3. **TO-92 parts** (U2, Q1) and **R1** — bend legs into the holes shown, solder, trim.
4. **Caps** (C1 watch polarity — stripe = −; C2 either way) and **D1** (band toward +5 V).
5. **J1** header on the left edge.
6. **Run the insulated jumpers** per the colour map below.
7. Insert the **programmed ATtiny**, power with 12 V (or bench 12 V) on J1, and confirm the
   ISG-drive behaviour (same one-pulse-after-~6 s you saw on the LED test — you can clip the
   LED+330 Ω from PB0/pin 5 to GND again to watch it).

## The nets (what each jumper connects)
Solder a wire joining **all** the points listed on each line:

| Net | Colour | Connect together |
|---|---|---|
| **+12 V (raw)** | orange | J1 `+12V` → **D1 anode** |
| **+12 V (after D1)** | brown | **D1 cathode** → **C1 +** → **U2 IN** |
| **+5 V** | red | **U2 OUT** → +5 V rail → **U1 pin 8 (VCC)** → **C2 (one leg)** |
| **GND** | black | GND rail ← J1 `GND`, **C1 −**, **U2 GND**, **U1 pin 4**, **C2 (other leg)**, **Q1 S**, **R1 (bottom)** |
| **PB0 → gate** | green | **U1 pin 5 (PB0)** → **Q1 G** → **R1 (top)** |
| **ISG signal** | blue | **Q1 D** → J1 `ISG` |

That's it — 6 nets. When Q1 turns on (PB0 high), it shorts **ISG signal → GND**, exactly
mimicking one press of the factory ISG button.

> After the bench check, seal it: heat-shrink over the board or pot it in hot-glue/epoxy —
> it lives in a car (heat, vibration, humidity). Then wire J1 into the car per
> [`../INSTALL.md`](../INSTALL.md).
