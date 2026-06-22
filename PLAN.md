# Autostop Killer — Hyundai i30N (2023 FL / PD facelift)

Auto-disables the **ISG** (Idle Stop & Go) auto start-stop system a few seconds after
every engine start, by electronically "pressing" the factory ISG OFF button once per
ignition cycle. An ATtiny is more than enough.

---

## 1. How it works (chosen approach)

Hyundai does **not** remember the ISG setting — it defaults back to **ON** every time you
start the car. The factory ISG button is a **momentary push switch**: at rest its signal
line sits at ~5 V (pulled up through the BCM, ~200 Ω), and pressing it **shorts that
signal line to ground**. Pressing once = ISG toggles OFF.

So the device only has to do this, once per start:

```
ignition ON ──▶ wait ~6 s (engine running, systems initialised)
            ──▶ "press" the ISG button for ~0.7 s (bridge signal → GND)
            ──▶ release, then sleep until ignition OFF
```

Because the device is powered from switched (ignition) 12 V, each key cycle = one boot =
one press. No CAN bus, no state machine, no reading of the dashboard — the simplest robust
design.

**Approaches considered**

| Approach | Verdict |
|---|---|
| **Button emulation (this plan)** | ✅ Simple, cheap, ATtiny-perfect, reversible |
| CAN injection (send the "ISG off" frame) | ❌ Needs CAN transceiver + reverse-engineered frame; overkill |
| Permanent hardware short / 2 kΩ resistor mod | ❌ Throws a fault / not clean; can't be toggled back |
| Toothpick / foam wedge on the button | ❌ Works but ugly and not what you asked for |

---

## 2. Bill of materials — lean car-grade (8 parts on board)

| Ref | Part | Notes |
|---|---|---|
| U1 | **ATtiny85** (DIP-8) | ATtiny13A / ATtiny202 also fine. Internal reset pull-up used (no external R) |
| U2 | **78L05** (TO-92) | 12 V → 5 V; rated to 30 V input |
| Q1 | **2N7000** N-ch MOSFET (TO-92) | The button switch. Low-side: drain=ISG signal, source=GND, gate=PB0 |
| D1 | Schottky **SS34** (SMA) | Reverse-polarity protection (series in +12 V) |
| C1 | 100 µF / 35 V electrolytic | Bulk; rides through the cranking voltage dip |
| C2 | 100 nF | ATtiny VCC decoupling |
| R1 | 100 kΩ | Gate pull-down — holds Q1 off during the ~0.1 s boot |
| J1 | 3-pin header / screw terminal | Car: +12V_IGN, GND, ISG_SIGNAL |
| F1 | 1 A inline fuse | **Off-board**, in the +12 V tap wire |

Quiescent draw is a few mA — negligible for the battery.

**Dropped vs. the original (and why it's safe):** PhotoMOS+LED resistor → one MOSFET
(we know the button shorts a 5 V signal to GND, so a plain low-side FET works); TVS
clamp (modern alternators suppress most load dump — optional); reset pull-up (internal);
status LED (cosmetic). To re-add transient protection later, put an **SMBJ26A** TVS
across the 12 V rail.

---

## 3. Connections to the car (only 3 wires)

| Device pin | Connect to | Where on the i30N |
|---|---|---|
| **+12V_IGN** | Switched/ignition 12 V (live in RUN, off when parked) | Fuse box add-a-circuit on an ignition fuse, or a switched wire near the console |
| **GND** | Chassis ground | Body bolt near the console |
| **ISG_SIGNAL** | ISG button **signal** terminal | Multi-way connector **under the gear-lever gaiter** (shared with parking-assist & heated-seat switches) |

The MOSFET Q1 bridges **ISG_SIGNAL → GND**, exactly mimicking a button press.

> ⚠️ **Verify the button pinout with a multimeter before wiring.** Lift the gaiter, find
> the ISG switch connector, and use continuity mode while pressing the button to identify
> the two terminals that close. One is the signal (~5 V to GND at rest), the other is GND.
> Wire Q1's **drain to the signal terminal** and **source to GND**. (If you can't tell
> which terminal is signal vs. ground, swap in an isolated PhotoMOS SSR — it's
> polarity-proof and just bridges the two terminals.)

---

## 4. Schematic (logical — lean design)

```
        D1 (SS34)
 +12V_IGN ──►|──┬──────────────┬──────── U2:78L05 IN
   (fuse in     │              │
    wire)     [C1]          ┌──┴──┐
              100µF/35V     │78L05│ OUT ──┬──── +5V ── U1 VCC (pin 8)
                │           │ GND │       │
 GND ───────────┴───────────┴──┬──┴──── [C2]100nF
                               │           │
 GND ──────────────────────────┴───────────┴── U1 GND (pin 4)

   U1 ATtiny85
   PB0 (pin 5) ──┬──── Gate  Q1 (2N7000)
                 │          Q1 Drain ── ISG_SIGNAL  (to button signal wire)
              [R1 100k]     Q1 Source ─ GND
                 │
                GND          (R1 holds the gate low during the ~0.1 s MCU boot)
```

The MOSFET sits in parallel with the factory button: when PB0 goes high, Q1 pulls the
ISG signal line to GND = one button "press". RESET/PB5 (pin 1) is left unconnected
(ATtiny's internal reset pull-up keeps it inactive).

---

## 5. Firmware (ATtiny85)

> Full compilable firmware lives in [`firmware/`](firmware/) — bare-metal C with a
> Makefile (`autostop-killer.c`) plus an Arduino sketch alternative. Pseudocode below.


```c
#define ISG_PRESS   0   // PB0 -> PhotoMOS/MOSFET
#define STARTUP_MS  6000 // delay after power-on before pressing
#define PRESS_MS    700  // how long to "hold" the button

void setup() {
  pinMode(ISG_PRESS, OUTPUT);
  digitalWrite(ISG_PRESS, LOW);   // switch open

  delay(STARTUP_MS);              // let engine start & BCM wake
  digitalWrite(ISG_PRESS, HIGH);  // press
  delay(PRESS_MS);
  digitalWrite(ISG_PRESS, LOW);   // release
}

void loop() {
  // Optional: deep sleep to cut current until ignition is cycled off.
  // No further action needed this cycle.
}
```

Fuse / config notes:
- Enable **Brown-Out Detection (~2.7 V)** so a crank-induced voltage dip cleanly resets
  the chip; the 6 s timer then re-runs from end-of-crank — actually *improves* timing.
- Internal 1 MHz clock is plenty (low power, no crystal needed).
- `STARTUP_MS` and `PRESS_MS` are the two knobs to tune if a press is ever missed.

### Caveats / refinements
- **Edge case:** if you manually press the ISG button within the first 6 s, the device's
  press will toggle it back ON. Mitigation: keep the delay short, or (advanced) sense the
  button's indicator LED on a spare ATtiny input and only press if ISG is still ON.
- A single press is correct because ISG always boots to ON. No state tracking needed.

---

## 6. PCB notes
- Tiny 2-layer board, ~25 × 20 mm. Through-hole is fine for a one-off; SMD (SOIC-8 +
  SOT-23) if you want it to disappear behind the trim.
- Keep the TVS (D2) and C1 right at the 12 V input.
- 3-pin terminal/JST on one edge for the car harness; add a 1–2 A inline fuse on +12V_IGN.
- Conformal-coat or pot it — it lives in a car (heat, vibration, humidity).

---

## 7. Safety / legal
- Disabling start-stop is generally legal for personal use in the EU/UK and does not affect
  roadworthiness tests, but it can slightly raise CO₂ on paper. Use an ignition-switched
  supply so nothing draws current with the car parked.
- Fuse the 12 V tap. Reverse-polarity (D1) and load-dump (D2) protection are mandatory in
  an automotive 12 V environment.
- Fully reversible: unplug the device and the factory button works normally.

---

## Sources
- [N-cars.net — How To: Permanently disable Start/Stop](https://n-cars.net/forums/threads/how-to-permanently-disable-start-stop.12766/)
- [N-cars.net — Turn off start/stop (one way to do it)](https://n-cars.net/forums/threads/how-to-turn-off-the-start-stop-one-way-to-do-it.8140/)
- [N-cars.net — Solved: Disable Auto Stop/Start](https://n-cars.net/forums/threads/solved-disable-auto-stop-start.5822/)
- [Autostop Eliminator — How to disable ISG on a Hyundai](https://www.autostopeliminator.com/blogs/autostop-eliminator-blog/how-to-disable-the-auto-start-stop-on-a-hyundai)
</content>
</invoke>
