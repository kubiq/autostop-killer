# Building it on a 3×7 cm perfboard (hand-soldered)

For a one-off you don't need the fabbed PCB — the whole circuit fits in a **~23 × 10 hole
area (~58 × 25 mm)** of any **2.54 mm double-sided prototype board** with isolated round
pads (a 9 × 15 cm board cut down works fine). The layout below is spread out on purpose so
**no jumpers cross**. Every pad is its own island, so **each connection is a jumper** you
solder on the back.

## Wiring schematic

Same circuit as the fab PCB, drawn for the hand-build — the **wire colours match the
solder-map below**, so you can trace each net from schematic → board.

![Perfboard wiring schematic](protoboard-schematic.png)

*Drawn planar — **no wires cross**. The two rails run straight (+5 V top, GND middle),
and the blue ISG return has its own lane along the bottom. Every filled dot is a real
junction / solder joint.*

## Solder map (component side)

![Perfboard layout](protoboard-layout.png)

*Top view (component side), drawn to the hole grid — **no jumpers cross**. Colours = nets.
The two **thick bare wires** are the power rails (GND across the middle, +5 V across the
top); the **blue ISG jumper** runs right around the outside/bottom edge to J1. Every other
coloured line is an insulated jumper on the back. Unconnected grey pads = spare DIP-socket
holes.*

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
| J1 | 3-pin | 2.54 mm header or screw terminal → car harness (see note) |

> **J1 on perfboard — mind the pitch.** The fabbed PCB uses a **5.00 mm** screw terminal
> (KLS 300-5.00-03P), but **5.00 mm doesn't land on the 2.54 mm perfboard grid** (2 × 2.54 =
> 5.08 mm). For a hand-build use a **2.54 mm** part instead — a 2-/3-way **5.08 mm** terminal
> block *can* be forced into the 0.1″ grid (0.08 mm/pole is within lead flex), or just use a
> **2.54 mm pin header / screw terminal**. Pin order stays **1 = +12 V, 2 = GND, 3 = ISG**.

## ⚠️ Watch the pinouts — match the **pad labels in the layout**, not just left/right
- **🔴 78L05 (TO-92) — getting this backwards dumps 12 V onto the ATtiny and kills it.**
  The layout puts the pins **IN · GND · OUT** left→right, so **IN sits on the left, next to
  C1** (that's the natural direction — 12 V flows in from C1, 5 V flows out to the chip).
  On the part itself, flat-facing-you / legs-down is **OUT · GND · IN**, so here the **flat
  face points away from you** (rounded side toward you). Sanity check against the datasheet,
  and **always do the 5 V test in step 7 below before inserting the chip.**
- **BS170 (TO-92):** mounted **vertically** here — **D (top) · G (middle) · S (bottom)**,
  per the D/G/S labels. Gate is always the middle leg; splay the D and S legs into the
  top/bottom holes. (BS170 is the *mirror* of a 2N7000 — don't assume.)
- **ATtiny85 DIP-8:** pin 1 (dot/notch) top-left. Pin 4 = GND, pin 5 = PB0, pin 8 = VCC.
  The five grey pads are unused socket holes.
- **SS34 (SMB):** it's surface-mount — lay it flat bridging two adjacent pads and solder
  each end terminal to a pad. The **banded end = cathode** faces the regulator (VBAT) side.
  (If you'd rather, any through-hole 1N58xx / SS34 axial diode drops straight in instead.)

## Solder order (easiest first)
1. **Fit the two bare-wire rails first.** Strip solid-core wire and lay it flat along the
   **GND rail (the long middle row)** and a shorter one along the **+5 V rail (upper row)**;
   tack every pad it crosses. These give you a rail to drop grounds/power into. (The blue
   **ISG** jumper runs later around the outside/bottom edge — leave the bottom rows clear.)
2. **DIP-8 socket** for the ATtiny (cols shown; pin 1 top-left). Don't insert the chip yet.
3. **TO-92 parts** (U2, Q1) and **R1** — bend legs into the holes shown, solder, trim.
4. **Caps** (C1 watch polarity — stripe = −; C2 either way) and **D1** (band toward +5 V).
5. **J1** header on the left edge.
6. **Run the insulated jumpers** per the colour map below.
7. **🔴 5 V test — chip still OUT of the socket.** Apply 12 V to J1 and measure the empty
   socket's **pin 8 (VCC) → pin 4 (GND)**. It **must read ~5.0 V**. If it reads ~11–12 V,
   U2 is in backwards (or bridged) — fix it *before* the chip goes in. A current-limited
   bench supply (~100 mA) here saves parts. Also confirm nothing gets hot.
8. Only once you see 5.0 V, insert the **programmed ATtiny**, power up, and confirm the
   ISG-drive behaviour (same one-pulse-after-~6 s you saw on the LED test — clip the
   LED + 330 Ω from PB0/pin 5 to GND again to watch it).

## 🔧 If it doesn't blink — troubleshooting (bring-up checklist)

Work top-down; each step rules out a whole chunk of the circuit. The signal chain is
**12 V → D1 → C1 → U2 (5 V) → U1 VCC → (6 s) → PB0 pulse → Q1 gate → Q1 drain → ISG**.

1. **5 V rail present?** With the **ATtiny out of the socket**, apply 12 V and measure
   **socket pin 8 → pin 4 = ~5.0 V** (not just at U2 — this also checks the `U2 OUT → pin 8`
   jumper). ~12 V here = U2 backwards/bridged (see the red-flag note above); 0 V = broken
   VCC jumper or dead U2. Fix before inserting the chip.
2. **Chip alive + actually programmed?** Read it over ISP (see `../firmware/README.md`):
   `avrdude -c stk500v1 -p t85 -P <port> -b 19200 -v`.
   - **`Device signature = 1E 93 0B`** → the silicon is alive. **But note: the signature
     reads fine on a blank or corrupted chip too — it does NOT mean firmware is present.**
     If you're unsure, just reflash (`make fuses … && make flash …`). A "no blink" chip is
     very often simply unprogrammed, not dead.
   - **won't read** → check ISP wiring / pin-1 orientation / the 10 µF RESET cap first; if
     wiring is confirmed good, the chip is dead — swap it.
3. **RESET not held low?** The chip only runs with **pin 1 (RESET) high** (internal pull-up
   handles this — leave it floating). If **any ISP wire is still connected — especially
   D10 → pin 1 — the programmer holds RESET low and the chip never runs.** Unplug the ISP
   harness fully before expecting it to run.
4. **Is PB0 pulsing?** Scope/meter **socket pin 5 (PB0) → GND**: ~5 V for **~0.7 s, once,
   ~6 s after power-on**, then nothing. Remember it's **one pulse per power-up** — power-cycle
   to re-arm; a DMM barely catches a 0.7 s blip.
5. **Gate driven?** Probe **Q1 middle leg (gate) → GND** — you should see the same 5 V spike.
   Present = the `PB0 → gate` jumper is good. **R1 (100 kΩ) is a pull-down from the gate node
   to GND, *not* in series** — so measuring "after R1" reads GND/no pulse *by design*; that's
   not a fault.
6. **Switch switching?** Q1's **drain floats** with nothing on the ISG line, so it shows
   nothing on its own — **give it a load**. Clip from the **board's own +5 V rail**:
   `+5V → LED → 330 Ω → Q1 drain` (or a 1–10 kΩ pull-up `+5V → drain`). On the pulse the
   **LED blinks / the drain drops to ~0 V** = Q1 is pulling ISG to ground = success. In the
   car this load isn't needed — the factory ISG line has its own pull-up.

> **LED test polarity:** clip **PB0 (or drain) → LED anode**, then **cathode → 330 Ω → GND**.
> Backwards = no light even with a perfect signal — the #1 false "it's dead".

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
