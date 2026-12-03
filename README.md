# autostop-killer

A tiny ATtiny85 module that automatically defeats the **ISG** (Idle Stop & Go) auto
start-stop system on a **Hyundai i30N (2023 FL / PD facelift)**. Each time you start the
car it waits a few seconds, then electronically "presses" the factory ISG OFF button once —
so start-stop defaults to **off** every drive, with no button pressing.

Unplug the module and the car behaves 100% stock.

| Top (silkscreen) | Bottom (ground pour) |
|:---:|:---:|
| ![PCB top](docs/pcb-3d.png) | ![PCB bottom](docs/pcb-3d-bottom.png) |

*38.9 × 34 mm, 2-layer, 1.0 mm traces, 3-pole screw terminal for the car harness.*

> ⚠️ **Disclaimer**
> This is an auto start-stop **defeat device** for personal use on your own vehicle.
> It changes how your car's ISG system behaves and may affect emissions behaviour, fuel
> economy figures, or warranty. You install and use it **entirely at your own risk** — check
> your local regulations first. The authors accept no liability (see [LICENSE](LICENSE)).
>
> **Status: built and road-tested.** The board has been assembled, the ATtiny flashed, and
> the module installed in the i30N and confirmed working. The schematic and PCB pass KiCad
> DRC (0 violations) and the firmware builds against standard avr-libc. If you build your
> own, verify the ISG button wiring with a multimeter before connecting anything.

## How it works
The i30N's ISG button is a momentary switch that pulls a ~5 V signal line to ground, and the
car resets ISG to **on** every start. The device is powered from ignition-switched 12 V, so
each key-on = one boot: wait ~6 s, pulse a MOSFET to ground the ISG signal for ~0.7 s (= one
button press), then sleep until the key is turned off.

## What's here
| Path | Contents |
|---|---|
| [`PLAN.md`](PLAN.md) | Full design: approach, BOM, schematic, theory |
| [`INSTALL.md`](INSTALL.md) | How to wire it into the car (tap points, connectors) |
| [`firmware/`](firmware/) | ATtiny85 firmware — bare-metal C + Makefile, and an Arduino sketch |
| [`kicad/`](kicad/) | KiCad 10 schematic + routed PCB (38.9×34 mm, 2-layer), BOM, generator |
| [`docs/protoboard.md`](docs/protoboard.md) | Hand-build on a perfboard — wiring schematic + placement layout |

## Quick specs
- **MCU:** ATtiny85 @ 1 MHz (internal RC)
- **Board:** 38.9 × 34 mm, 2-layer, mostly through-hole (one SMB diode), 1.0 mm traces
- **Parts:** ATtiny85, 78L05, BS170, SS34, caps + resistor, 3-pole screw terminal (8 parts on board) + an inline 1 A fuse
- Reverse-polarity protected; runs off switched 12 V

## Building it
- **PCB/Gerbers:** open `kicad/autostop-killer.kicad_pcb`. Gerbers are build artifacts
  (`kicad/gerbers/` is gitignored) — export them with
  `kicad-cli pcb export gerbers -o kicad/gerbers/ kicad/autostop-killer.kicad_pcb` (+ `export
  drill`) and zip for the fab. The PCB was finished interactively in KiCad, so **don't**
  rebuild it with `gen.py` (that would clobber the routing — see `kicad/README.md`); `gen.py`
  is still for regenerating the schematic/BOM.
- **Firmware:** `cd firmware && make` (needs `avr-gcc`/`avrdude`). See
  [`firmware/README.md`](firmware/README.md) for flashing and fuses.
- **No PCB? Hand-solder it:** [`docs/protoboard.md`](docs/protoboard.md) has a crossing-free
  wiring schematic and a hole-by-hole perfboard placement layout (also crossing-free) — the
  whole circuit fits a ~58 × 25 mm corner of any perfboard.

## License
[MIT](LICENSE) © Kubiq
</content>
