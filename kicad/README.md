# KiCad project — autostop-killer (lean car-grade)

Generated for **KiCad 10** (schematic format `20250114`). All files were validated by
rendering with `kicad-cli`; the schematic netlist was diffed against the intended netlist
and **matches exactly** (6 nets, 8 components).

## Files
| File | What it is |
|---|---|
| `autostop-killer.kicad_sch` | Schematic — opens in Eeschema |
| `autostop-killer.kicad_pcb` | PCB — **fully routed**, 2-layer, **38.9×34 mm**, GND pour on B.Cu |
| `autostop-killer.net` | Netlist (KiCad format) |
| `bom.csv` | Bill of materials |
| `gerbers/` | **Fab outputs** — Gerbers + `.drl` drill file (ready to send to a fab) |
| `sch_svg/autostop-killer.svg`, `pcb.svg`, `pcb_top.png` | Rendered previews |
| `gen.py` | The generator script (parses symbol geometry from the installed libs) |

## Open it
```bash
kicad autostop-killer.kicad_sch     # or: eeschema autostop-killer.kicad_sch
pcbnew autostop-killer.kicad_pcb
```

## Netlist (verified)
```
+12V_IGN   J1.1  D1.2(anode)
V12        D1.1(cathode)  C1.1  U2.IN
+5V        U2.OUT  C2.1  U1.8(VCC)
GND        J1.2  C1.2  C2.2  U2.GND  U1.4  Q1.S  R1.2
ISG_DRIVE  U1.5(PB0)  Q1.G  R1.1
ISG_SIGNAL J1.3  Q1.D
```

## PCB status
- **Routed and DRC-clean: 0 violations, 0 unconnected** (verified with
  `kicad-cli pcb drc --refill-zones`).
- 2 layers: signal/power tracks on **F.Cu**, full **GND pour on B.Cu**. GND is carried
  entirely by the pour (no separate ground traces — pads tie in via thermal spokes).
  All parts through-hole except D1 (SMA).
- **Trace width 1.0 mm** on all signal/power nets — well beyond the mA-level currents,
  chosen for mechanical durability in a car (vibration/handling), not ampacity.
- **J1 = KLS 300-5.00-03P screw terminal** (5 mm pitch, 3-pole, 90° wire entry) on the
  **left edge**, wires exiting off-board. Footprint: `TerminalBlock_MaiXu_MX126-5.0-03P`.
- **38.9 × 34 mm.** Reference/value silk text is hidden (small board); pin-1 / polarity /
  cathode markers remain. Re-enable text per footprint in KiCad if you want it.
- Gerbers + drill export to `gerbers/` (**gitignored** — build artifacts, not committed).
  Regenerate with `kicad-cli pcb export gerbers -o gerbers/ …` (+ `export drill`) and zip
  them (`autostop-killer-gerbers.zip`) to send to JLCPCB/PCBWay.

> ⚠️ **The PCB was finished interactively in KiCad** (placement compacted, J1 swapped to
> the screw terminal, traces widened to 1.0 mm, GND re-poured). The `.kicad_pcb` is now the
> **source of truth for the board** — it no longer matches what `gen.py` would emit.
> **Do not re-run `python3 gen.py` to rebuild the PCB** — it would regenerate a fresh,
> loosely-placed board and clobber this one. `gen.py` is still fine for regenerating the
> **schematic / netlist / BOM**; just don't let it overwrite the routed PCB.

Verify:
```bash
kicad-cli pcb drc --refill-zones autostop-killer.kicad_pcb     # re-check DRC
```

## Notes / substitutions
- **K1 was dropped**; the button switch is now **Q1 = BS170** (low-side N-MOSFET).
- **F1 (1 A fuse) is off-board** — put it inline on the +12 V tap wire, not on the PCB.
- `gen.py` regenerates the schematic/netlist/BOM from its netlist table; the **routed PCB is
  now maintained in KiCad** and must not be regenerated from it (see the ⚠️ note above).
- The `PROPERTY_ENUM` asserts printed by `kicad-cli`/`pcbnew` are a harmless KiCad 10
  console warning, not an error.
</content>
