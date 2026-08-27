# Installation / wiring — autostop-killer (Hyundai i30N 2023 FL)

Install the device as a **removable module**, not hardwired — so you can disconnect it any
time to restore 100% stock behaviour (e.g. for a dealer/warranty visit). The board (J1) is a
**3-pole 5 mm screw terminal**; a short pigtail harness screws into it and runs to three tap
points in the car. For quick unplugging, put an inline connector partway along that pigtail
(so you unplug at the connector rather than unscrewing three wires each time).

## The three connections

| Device pin | Taps into | How |
|---|---|---|
| **ISG_SIGNAL** | the ISG button's **signal wire** | at the switch connector **under the gear-lever gaiter** |
| **GND** | chassis ground | ring terminal under a body/console bolt (or the button's own ground wire) |
| **+12V_IGN** | an **ignition-switched** 12 V fuse | **add-a-fuse** tap in the cabin fuse box |

## Before you connect — verify with a multimeter
- Lift the gaiter, find the ISG switch connector (shared multi-way with parking-assist /
  heated-seat switches). Back-probe the pins: the one sitting at **~5 V that drops to 0 V
  when you press the ISG button** is **ISG_SIGNAL**; find its **ground** too.
- Confirm your chosen fuse is **only live with the key on** (test that it's dead with the
  car parked/off) so nothing drains the battery.

## Two ways to make the tap

**1. Simple / cheap (T-taps)**
- **+12 V:** an *add-a-circuit fuse tap* (Mini/ATO) on an ignition fuse — supplies switched
  12 V *and* fuses it.
- **GND:** ring terminal to a chassis screw.
- **ISG signal:** solder-splice or T-tap onto the button's signal wire.

**2. Cleanest / fully reversible (piggyback)**
- A **T-harness** that unplugs the factory ISG switch connector and sits inline
  (male + female of the OEM connector) — signal/ground taps are plug-in, zero cut wires.
- Catch: needs the matching Hyundai/Kia connector (sometimes sold as a pre-made
  "ISG delete harness"); otherwise harder to source.

## Connector on the device
The board uses a **KLS 300-5.00-03P screw terminal** (5 mm pitch, 3-pole, 90° wire entry,
16 A/250 V) on the left edge — wires clamp under screws, which holds up well to vibration
and heat and needs no crimping. Strip ~6 mm, insert, tighten; give a gentle tug to confirm.
- Pin order at the terminal (top→bottom): **1 = +12 V, 2 = GND, 3 = ISG** — match the
  silkscreen, and see the board render / `bom.csv`.
- Use **ferrules** on stranded wire for the most reliable clamp (optional but nicer).
- For a quick-release, don't rely on unscrewing — put a **locking inline connector**
  (JST-XH / Molex Micro-Fit) partway down the pigtail instead.

## Final tips
- Keep the **1 A inline fuse** on the +12 V leg (or rely on the add-a-fuse tap).
- Leave a few cm of slack so the module tucks behind the trim.
- Program/flash the ATtiny **before** install (PB0 doubles as the ISP MOSI line) — see
  [`firmware/README.md`](firmware/README.md).
- Behaviour: each key-on the device waits ~6 s, then "presses" the ISG button once to turn
  Auto Stop/Start off. Unplug it to go back to stock.

See [`PLAN.md`](PLAN.md) for the full design and [`kicad/`](kicad/) for the board.
