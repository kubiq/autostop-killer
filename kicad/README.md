# KiCad project — autostop-killer (lean car-grade)

Generated for **KiCad 10** (schematic format `20250114`). All files were validated by
rendering with `kicad-cli`; the schematic netlist was diffed against the intended netlist
and **matches exactly** (6 nets, 8 components).

## Files
| File | What it is |
|---|---|
| `autostop-killer.kicad_sch` | Schematic — opens in Eeschema |
| `autostop-killer.kicad_pcb` | PCB — **fully routed**, 2-layer, **33×34 mm**, GND pour on B.Cu |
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
- 2 layers: signal tracks on **F.Cu**, full **GND pour on B.Cu**. The ISG_SIGNAL return
  runs on **B.Cu** (both its pads are through-hole) to keep the top side uncongested.
  All parts through-hole except D1 (SMA).
- **Compact: 33×34 mm**, packed to hide behind trim. Reference/value silk text is hidden
  (the board is too small for legible designators); pin-1 / polarity / cathode markers
  remain. Re-enable text per footprint in KiCad if you want it.
- Gerbers + drill are in `gerbers/` — sendable to JLCPCB/PCBWay as-is.

Verify / regenerate:
```bash
kicad-cli pcb drc --refill-zones autostop-killer.kicad_pcb     # re-check DRC
python3 gen.py                                                  # rebuild sch+pcb from netlist
```

Optional polish (in KiCad, not required): tighten placement, tidy schematic label
positions (connectivity is already correct), add mounting holes / silkscreen text.

## Notes / substitutions
- **K1 was dropped**; the button switch is now **Q1 = 2N7000** (low-side N-MOSFET).
- **F1 (1 A fuse) is off-board** — put it inline on the +12 V tap wire, not on the PCB.
- Regenerate everything with `python3 gen.py` after editing the netlist in `gen.py`.
- The `PROPERTY_ENUM` asserts printed by `kicad-cli`/`pcbnew` are a harmless KiCad 10
  console warning, not an error.
</content>
