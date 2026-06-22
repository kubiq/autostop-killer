# Installation / wiring — autostop-killer (Hyundai i30N 2023 FL)

Install the device as a **plug-in module**, not hardwired — so you can unplug it any time
to restore 100% stock behaviour (e.g. for a dealer/warranty visit). The board (J1) carries
a 3-pin connector; a short pigtail harness runs to three tap points in the car.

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
For a car (vibration, heat) use a **locking 3-pin connector** rather than bare pins:
- **JST-XH (2.5 mm)** — cheap, common, semi-locking. Fine for interior trim.
- **Molex Micro-Fit 3.0** — positive lock, a bit bigger; nicer if you want it bulletproof.

(The board currently has a plain 2.54 mm pin header — works with a Dupont plug but doesn't
lock. A right-angle locking connector exiting the board edge is better buried in trim.)

## Final tips
- Keep the **1 A inline fuse** on the +12 V leg (or rely on the add-a-fuse tap).
- Leave a few cm of slack so the module tucks behind the trim.
- Program/flash the ATtiny **before** install (PB0 doubles as the ISP MOSI line) — see
  [`firmware/README.md`](firmware/README.md).
- Behaviour: each key-on the device waits ~6 s, then "presses" the ISG button once to turn
  Auto Stop/Start off. Unplug it to go back to stock.

See [`PLAN.md`](PLAN.md) for the full design and [`kicad/`](kicad/) for the board.
