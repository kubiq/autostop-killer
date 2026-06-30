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

## Flashing with an Arduino Uno/Nano (recommended) — "Arduino as ISP"
Reliable and needs no extra hardware beyond the Arduino.

1. **Upload the ArduinoISP sketch** to the Uno: Arduino IDE → File → Examples →
   *11.ArduinoISP → ArduinoISP* → Upload.
2. **Wire Uno → ATtiny85:**
   | Uno | ATtiny85 pin |
   |---|---|
   | D13 (SCK) | 7 (PB2) |
   | D12 (MISO) | 6 (PB1) |
   | D11 (MOSI) | 5 (PB0) |
   | D10 | 1 (RESET) |
   | 5V | 8 (VCC) |
   | GND | 4 (GND) |
   | **10 µF cap: Uno RESET → GND** (+ on RESET) | — keeps the Uno from auto-resetting |
3. **Find the port:** `ls /dev/ttyACM* /dev/ttyUSB*` (genuine Uno = `ttyACM0`,
   CH340 clone = `ttyUSB0`).
4. **Flash:**
   ```bash
   make
   make fuses PROGRAMMER=stk500v1 PORT=/dev/ttyACM0    # one-time: 1 MHz + BOD 2.7 V
   make flash PROGRAMMER=stk500v1 PORT=/dev/ttyACM0
   ```
   (The `10 µF cap` is essential — add it *after* uploading ArduinoISP; remove it if you
   ever need to re-upload a sketch to the Uno.)

## Flashing with a SparkFun "Beefy 3" (FT231X) — ⚠️ does NOT work
> **Tested and failed.** avrdude's FTDI bit-bang is built for the **FT232R**; the
> **FT231X** (FT-X series) in the Beefy 3 won't initialise ("device not responding to
> program enable") even with confirmed-good wiring and both reset polarities. Use the
> Arduino-as-ISP method above (or a USBasp) instead. The `ftdi.conf` + `*-ftdi` make
> targets below are kept only for reference / a possible future avrdude FT-X fix.

FTDI chips can bit-bang ISP, so in principle the Beefy 3 alone could program the ATtiny.

**Wiring — Beefy 3 6-pin header → ATtiny85:**
| Beefy 3 | ATtiny85 pin |
|---|---|
| DTR | 1 (RESET) |
| TXO | 7 (SCK) |
| RXI | 5 (MOSI) |
| CTS | 6 (MISO) |
| VCC | 8 (VCC) |
| GND | 4 (GND) |

**Steps:**
```bash
cd firmware
sudo modprobe -r ftdi_sio          # free the FTDI so libftdi can claim it (once)
make
sudo make fuses-ftdi               # one-time: 1 MHz + BOD 2.7 V
sudo make flash-ftdi
```

**Gotchas (these bite everyone):**
- The `ftdi_sio` kernel driver grabs the FTDI (creates `/dev/ttyUSB*`); avrdude can't
  use it until you unload it (`modprobe -r ftdi_sio`), hence `sudo`.
- If avrdude errors on `sdo`/`sdi` in `ftdi.conf`, your avrdude is 6.x → change those
  to `mosi = 1;` / `miso = 3;`.
- Bit-bang is slow and FT-X support varies by avrdude version — if it won't sync,
  recheck wiring and that `ftdi_sio` is unloaded. (Untested on this machine.)
- If it fights you, **Arduino-as-ISP** (any Uno/Nano) via `PROGRAMMER=stk500v1` is the
  reliable fallback.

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
