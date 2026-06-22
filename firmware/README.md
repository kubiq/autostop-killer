# Firmware — autostop-killer (ATtiny85)

Each ignition cycle the chip waits ~6 s, then pulses **PB0** high for ~0.7 s to "press"
the factory ISG OFF button through the MOSFET, then sleeps until power is removed.
Because the device runs off ignition-switched power, every key-on = one press.

Two equivalent versions — pick one:
| File | Toolchain | Notes |
|---|---|---|
| `autostop-killer.c` + `Makefile` | avr-gcc / avrdude | bare-metal, tiny, sleeps (µA idle) — **recommended** |
| `autostop-killer.ino` | Arduino IDE + ATTinyCore | easiest; spins in `loop()` (~1 mA, fine on switched power) |

> Not compiled in this repo (no AVR toolchain on the build machine). It's standard
> avr-libc; build it with the Makefile below.

## Build & flash (bare-metal C)
Install `avr-gcc avr-libc avrdude`, then:
```bash
cd firmware
make                       # builds autostop-killer.hex (+ size report)
make fuses PROGRAMMER=usbasp   # one-time: 1 MHz internal + BOD 2.7 V
make flash  PROGRAMMER=usbasp
```
Programmers: `usbasp`, `usbtiny`, or `stk500v1` for Arduino-as-ISP
(`make flash PROGRAMMER=stk500v1 PORT=/dev/ttyUSB0`).

## ISP wiring (ATtiny85 DIP-8 → programmer)
| ATtiny pin | Signal | Programmer |
|---|---|---|
| 1 | RESET | RESET |
| 8 | VCC | VCC (5 V) |
| 4 | GND | GND |
| 5 (PB0) | MOSI | MOSI |
| 6 (PB1) | MISO | MISO |
| 7 (PB2) | SCK | SCK |

⚠️ **Program the chip before installing it in the car** (or unplug the ISG signal
wire while programming). PB0 doubles as MOSI, so during ISP it toggles — harmless on
the bench, but in-circuit it would wiggle the MOSFET gate.

## Fuses
| Fuse | Value | Meaning |
|---|---|---|
| lfuse | `0x62` | internal 8 MHz RC ÷8 = **1 MHz** (factory default — matches `F_CPU`) |
| hfuse | `0xDD` | ISP enabled, RESET pin kept, **BOD = 2.7 V** |
| efuse | `0xFF` | default |

BOD (brown-out detect) makes the cranking voltage dip reset the chip cleanly; the
6 s timer then restarts from end-of-crank, so the press lands a few seconds after the
engine is actually running. For BOD 4.3 V use hfuse `0xDC`; to disable BOD use `0xDF`.

## Tuning
`STARTUP_MS` (6000) and `PRESS_MS` (700) at the top of the source are the only knobs.
If a press is ever missed, increase `STARTUP_MS` first.
