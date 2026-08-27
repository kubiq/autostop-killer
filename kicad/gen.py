#!/usr/bin/env python3
"""Generate a validated KiCad 10 schematic + PCB for the autostop-killer.
Parses exact symbol/pin geometry from installed libs so connectivity is real.
One shared netlist drives both the schematic (global labels on pins) and the
PCB (nets assigned to pads by pin number)."""
import os, re, uuid, sys

SYM_DIR = "/usr/share/kicad/symbols"
FP_DIR  = "/usr/share/kicad/footprints"
OUT     = os.path.dirname(os.path.abspath(__file__))
PROJECT = "autostop-killer"
ROOT_UUID = "00000000-0000-0000-0000-000000000001"

def uid():
    return str(uuid.uuid4())

# ---------- balanced-paren sexpr block extractor ----------
def extract_block(text, start_idx):
    """Return substring of one balanced (...) block starting at '(' at start_idx."""
    depth = 0; i = start_idx
    while i < len(text):
        c = text[i]
        if c == '(': depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0:
                return text[start_idx:i+1]
        i += 1
    raise ValueError("unbalanced")

def find_symbol_block(text, name):
    m = re.search(r'\(symbol\s+"%s"' % re.escape(name), text)
    if not m: raise ValueError("symbol %s not found" % name)
    return extract_block(text, m.start())

def parse_pins(block, lib_text):
    """Return list of dicts: number, name, x, y, rot. Follows (extends ...)."""
    ext = re.search(r'\(extends\s+"([^"]+)"', block)
    if ext:
        base = find_symbol_block(lib_text, ext.group(1))
        return parse_pins(base, lib_text)
    pins = []
    for m in re.finditer(r'\(pin\s', block):
        pb = extract_block(block, m.start())
        at = re.search(r'\(at\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\)', pb)
        num = re.search(r'\(number\s+"([^"]+)"', pb)
        nm  = re.search(r'\(name\s+"([^"]*)"', pb)
        if at and num:
            pins.append({"number": num.group(1), "name": nm.group(1) if nm else "",
                         "x": float(at.group(1)), "y": float(at.group(2)),
                         "rot": int(float(at.group(3)))})
    return pins

# ---------- component table ----------
# lib, symbol, ref, value, footprint, (x,y) sch pos, nets keyed by number OR @name
def C(lib, sym, ref, val, fp, pos, nets):
    return dict(lib=lib, sym=sym, ref=ref, val=val, fp=fp, pos=pos, nets=nets)

def pick_resistor_fp():
    d = os.path.join(FP_DIR, "Resistor_THT.pretty")
    cands = [f[:-10] for f in os.listdir(d) if f.startswith("R_Axial") and f.endswith(".kicad_mod")]
    for c in cands:
        if "DIN0207" in c and "P7.62mm" in c and "Horizontal" not in c: return "Resistor_THT:" + c
    for c in cands:
        if "DIN0207" in c and "P7.62mm" in c: return "Resistor_THT:" + c
    return "Resistor_THT:" + sorted(cands)[0]

RES_FP = pick_resistor_fp()

COMPS = [
    # Lean car-grade design: reverse-polarity diode + bulk/decoupling caps,
    # one N-MOSFET as the button switch. 1A inline fuse is OFF-BOARD (in the wire).
    C("Connector_Generic", "Conn_01x03", "J1", "12V/GND/ISG",
      # KLS 300-5.00-03P screw terminal (5mm pitch, 3-pole, 90deg wire entry).
      # Generic match = MaiXu MX126-5.0-03P: 1.3mm drills, 2.8mm pads, 15.5x7.8mm body.
      "TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-03P_1x03_P5.00mm", (0,0),
      {"1": "+12V_IGN", "2": "GND", "3": "ISG_SIGNAL"}),
    C("Device", "D", "D1", "SS34", "Diode_SMD:D_SMB", (0,0),
      {"@A": "+12V_IGN", "@K": "V12"}),
    C("Regulator_Linear", "L78L05_TO92", "U2", "L78L05", "Package_TO_SOT_THT:TO-92_Inline", (0,0),
      {"@VI": "V12", "@GND": "GND", "@VO": "+5V"}),
    C("Device", "C_Polarized", "C1", "100uF/35V", "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm", (0,0),
      {"1": "V12", "2": "GND"}),
    C("Device", "C", "C2", "100nF", "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm", (0,0),
      {"1": "+5V", "2": "GND"}),
    C("MCU_Microchip_ATtiny", "ATtiny85-20P", "U1", "ATtiny85-20PU",
      "Package_DIP:DIP-8_W7.62mm", (0,0),
      {"8": "+5V", "4": "GND", "5": "ISG_DRIVE"}),
    C("Transistor_FET", "BS170", "Q1", "BS170", "Package_TO_SOT_THT:TO-92_Inline", (0,0),
      {"@G": "ISG_DRIVE", "@D": "ISG_SIGNAL", "@S": "GND"}),
    C("Device", "R", "R1", "100k", RES_FP, (0,0),
      {"1": "ISG_DRIVE", "2": "GND"}),
]

# spread symbols on a wide grid so no pin/stub from one symbol touches another
# (only same-named global labels should connect — geometric overlap would short nets)
for i, c in enumerate(COMPS):
    col = i % 4; row = i // 4
    c["pos"] = (50 + col * 70, 50 + row * 60)

# ---------- load symbol libs, resolve pins ----------
libcache = {}
def lib_text(lib):
    if lib not in libcache:
        with open(os.path.join(SYM_DIR, lib + ".kicad_sym")) as f:
            libcache[lib] = f.read()
    return libcache[lib]

for c in COMPS:
    lt = lib_text(c["lib"])
    block = find_symbol_block(lt, c["sym"])
    c["block"] = block
    c["pins"] = parse_pins(block, lt)
    byname = {p["name"]: p for p in c["pins"]}
    bynum  = {p["number"]: p for p in c["pins"]}
    resolved = {}   # number -> (net, pin dict)
    for key, net in c["nets"].items():
        if key.startswith("@"):
            p = byname.get(key[1:])
            if not p: sys.exit("!! %s pin name %s not found. names=%s" % (c["ref"], key, list(byname)))
        else:
            p = bynum.get(key)
            if not p: sys.exit("!! %s pin number %s not found. nums=%s" % (c["ref"], key, list(bynum)))
        resolved[p["number"]] = (net, p)
    c["resolved"] = resolved

# ---------- build schematic ----------
OUT_DIR_DIR = "outward direction per pin rot in schematic coords (rot0->+x)"
def outward(rot):
    return {0:(1,0), 90:(0,-1), 180:(-1,0), 270:(0,1)}.get(rot % 360, (1,0))

def resolve_block_with_pins(lib, name):
    """Follow (extends ...) chains until we reach the block that actually
    defines pins/graphics. Returns (block_text, source_symbol_name)."""
    lt = lib_text(lib)
    block = find_symbol_block(lt, name)
    ext = re.search(r'\(extends\s+"([^"]+)"', block)
    if ext:
        return resolve_block_with_pins(lib, ext.group(1))
    return block, name

def lib_symbol_entry(c):
    # KiCad caches derived symbols FLATTENED in a schematic's lib_symbols.
    # Embed the base (pin-bearing) block, renamed to the derived lib_id.
    full = "%s:%s" % (c["lib"], c["sym"])
    block, srcname = resolve_block_with_pins(c["lib"], c["sym"])
    # rename child sub-units  BASE_x_y -> SYM_x_y  (KiCad matches units by the
    # name after the colon, so base-named children would be dropped)
    block = re.sub(r'\(symbol\s+"%s_' % re.escape(srcname),
                   '(symbol "%s_' % c["sym"], block)
    # rename top-level  BASE -> LIB:SYM
    block = re.sub(r'\(symbol\s+"%s"' % re.escape(srcname),
                   '(symbol "%s"' % full, block, count=1)
    return block

def fmt(v):
    return ("%f" % v).rstrip("0").rstrip(".")

sch = []
sch.append('(kicad_sch')
sch.append('\t(version 20250114)')
sch.append('\t(generator "autostop-gen")')
sch.append('\t(generator_version "9.0")')
sch.append('\t(uuid "%s")' % ROOT_UUID)
sch.append('\t(paper "A3")')
# lib_symbols (dedupe by full id)
sch.append('\t(lib_symbols')
seen = set()
for c in COMPS:
    full = "%s:%s" % (c["lib"], c["sym"])
    if full in seen: continue
    seen.add(full)
    entry = lib_symbol_entry(c)
    sch.append("\n".join("\t\t" + ln for ln in entry.splitlines()))
sch.append('\t)')

def add_symbol_instance(c):
    px, py = c["pos"]
    full = "%s:%s" % (c["lib"], c["sym"])
    s = []
    s.append('\t(symbol')
    s.append('\t\t(lib_id "%s")' % full)
    s.append('\t\t(at %s %s 0)' % (fmt(px), fmt(py)))
    s.append('\t\t(unit 1)')
    s.append('\t\t(exclude_from_sim no)(in_bom yes)(on_board yes)(dnp no)')
    s.append('\t\t(uuid "%s")' % uid())
    s.append('\t\t(property "Reference" "%s" (at %s %s 0) (effects (font (size 1.27 1.27)) (justify left)))'
             % (c["ref"], fmt(px), fmt(py-12)))
    s.append('\t\t(property "Value" "%s" (at %s %s 0) (effects (font (size 1.27 1.27)) (justify left)))'
             % (c["val"], fmt(px), fmt(py-14)))
    s.append('\t\t(property "Footprint" "%s" (at %s %s 0) (effects (font (size 1.27 1.27)) (hide yes)))'
             % (c["fp"], fmt(px), fmt(py)))
    s.append('\t\t(instances (project "%s" (path "/%s" (reference "%s") (unit 1))))'
             % (PROJECT, ROOT_UUID, c["ref"]))
    s.append('\t)')
    return "\n".join(s)

def add_pin_label(c, net, pin):
    px, py = c["pos"]
    # schematic coord of pin tip (rotation-0 placement): Y flips from lib to sheet
    tx = px + pin["x"]; ty = py - pin["y"]
    dx, dy = outward(pin["rot"])
    ex = tx + dx*2.54; ey = ty + dy*2.54
    out = []
    out.append('\t(wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0)(type default)) (uuid "%s"))'
               % (fmt(tx), fmt(ty), fmt(ex), fmt(ey), uid()))
    ang = 0 if dx>=0 else 180
    if dy<0: ang = 90
    if dy>0: ang = 270
    just = "left" if dx>=0 and dy==0 else ("right" if dx<0 else "left")
    out.append('\t(global_label "%s" (shape bidirectional) (at %s %s %d) '
               '(effects (font (size 1.27 1.27)) (justify %s)) (uuid "%s"))'
               % (net, fmt(ex), fmt(ey), ang, just, uid()))
    return "\n".join(out)

for c in COMPS:
    sch.append(add_symbol_instance(c))
    for num,(net,pin) in c["resolved"].items():
        sch.append(add_pin_label(c, net, pin))

sch.append(')')
with open(os.path.join(OUT, PROJECT + ".kicad_sch"), "w") as f:
    f.write("\n".join(sch) + "\n")
print("wrote schematic; resistor fp =", RES_FP)

# ---------- BOM ----------
with open(os.path.join(OUT, "bom.csv"), "w") as f:
    f.write("Ref,Value,Footprint,Lib:Symbol\n")
    for c in sorted(COMPS, key=lambda x: x["ref"]):
        f.write('%s,%s,%s,%s:%s\n' % (c["ref"], c["val"], c["fp"], c["lib"], c["sym"]))
print("wrote bom.csv")

# ---------- PCB via pcbnew (placed + routed; GND = B.Cu pour) ----------
# centre mm, rotation deg. Passives vertical so signal pads face the routing
# channel and GND pads face the pour. Signal flow L->R across the top.
# J1 is now a 5mm 3-pole screw terminal (16.5mm courtyard) — it needs a dedicated
# left strip, so the electronics are shifted right by DX and the board grows to suit.
# Final placement/routing is meant to be polished interactively in KiCad.
DX = 13
PLACE = {
    "J1": (6.5, 20, 270),          # screw terminal, LEFT edge, wires exit left (-X)
    "D1": (7.5 + DX, 5,  180),
    "C1": (15  + DX, 5,  270),
    "U2": (22  + DX, 7,  90),
    "C2": (28  + DX, 14, 270),
    "U1": (8   + DX, 15, 0),
    "Q1": (22  + DX, 26, 0),
    "R1": (6   + DX, 30, 0),
}
BOARD = (0, 0, 33 + DX + 1, 34)   # ox, oy, W, H  (grew left strip for the terminal)

# Signal routes as polylines. Each point is a pad ("ref","pad") or ("xy",x,y).
# (net, width_mm, layer "F"/"B", points). Designed from the dumped pad coords.
# NOTE: the two J1 nets (+12V_IGN, ISG_SIGNAL) are intentionally left UNROUTED —
# route them to the terminal block's final position by hand in KiCad. J1.2 (GND)
# connects through the B.Cu pour automatically. All xy waypoints shifted by DX.
ROUTES = [
    # approach U2.3 (V12, top pad) from the left at its own y — +5V/GND sit below
    ("V12",      0.5, "F", [("D1","1"), ("C1","1"), ("xy",15+DX,4.46), ("U2","3")]),
    ("+5V",      0.5, "F", [("U2","1"), ("C2","1"), ("U1","8")]),
    # drop Q1.2 below the parts, then sweep left under R1 to R1.1
    ("ISG_DRIVE",0.4, "F", [("U1","5"), ("xy",23.27+DX,22.62), ("Q1","2"),
                           ("xy",23.27+DX,32), ("xy",6+DX,32), ("R1","1")]),
]

try:
    import pcbnew
    VEC = pcbnew.VECTOR2I
    MM  = pcbnew.FromMM
    board = pcbnew.CreateEmptyBoard()
    netmap = {}
    def get_net(name):
        if name not in netmap:
            n = pcbnew.NETINFO_ITEM(board, name)
            board.Add(n); netmap[name] = n
        return netmap[name]
    pad_of = {}
    for c in COMPS:
        lib, fpn = c["fp"].split(":")
        fp = pcbnew.FootprintLoad(os.path.join(FP_DIR, lib + ".pretty"), fpn)
        if fp is None:
            print("!! footprint load failed:", c["fp"]); continue
        fp.SetReference(c["ref"]); fp.SetValue(c["val"])
        fp.Value().SetVisible(False)        # hide value + ref text — silk is tight
        fp.Reference().SetVisible(False)    # on this small board; pin-1/polarity
                                            # silk markers stay for assembly
        x, y, rot = PLACE[c["ref"]]
        fp.SetPosition(VEC(MM(x), MM(y)))
        if rot: fp.SetOrientationDegrees(rot)
        board.Add(fp)
        for pad in fp.Pads():
            num = pad.GetNumber()
            pad_of[(c["ref"], num)] = pad
            if num in c["resolved"]:
                pad.SetNet(get_net(c["resolved"][num][0]))

    def point(p):
        return pad_of[(p[0], p[1])].GetPosition() if p[0] != "xy" else VEC(MM(p[1]), MM(p[2]))

    def track(net, p1, p2, layer, w_mm):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(p1); t.SetEnd(p2); t.SetWidth(MM(w_mm))
        t.SetLayer(layer); t.SetNet(net); board.Add(t)

    if os.environ.get("DUMP"):
        for fp in board.GetFootprints():
            for p in fp.Pads():
                pp = p.GetPosition()
                print("%s.%s %-11s (%5.2f,%5.2f)" % (fp.GetReference(), p.GetNumber(),
                      p.GetNetname(), pcbnew.ToMM(pp.x), pcbnew.ToMM(pp.y)))
        sys.exit(0)

    # ----- signal routes (orthogonal, point-to-point with waypoints) -----
    for netname, w, lyr, poly in ROUTES:
        net = get_net(netname)
        layer = pcbnew.F_Cu if lyr == "F" else pcbnew.B_Cu
        pts = [point(p) for p in poly]
        for a, b in zip(pts, pts[1:]):
            elbow = VEC(b.x, a.y)              # horizontal-first L
            if a.x != b.x: track(net, a, elbow, layer, w)
            if elbow.y != b.y: track(net, elbow, b, layer, w)

    # ----- board outline -----
    ox, oy, W, H = BOARD
    pts = [(ox,oy),(ox+W,oy),(ox+W,oy+H),(ox,oy+H),(ox,oy)]
    for a,b in zip(pts, pts[1:]):
        seg = pcbnew.PCB_SHAPE(board)
        seg.SetShape(pcbnew.SHAPE_T_SEGMENT)
        seg.SetStart(VEC(MM(a[0]), MM(a[1]))); seg.SetEnd(VEC(MM(b[0]), MM(b[1])))
        seg.SetLayer(pcbnew.Edge_Cuts); seg.SetWidth(MM(0.15)); board.Add(seg)

    # ----- silkscreen art: a little car in the clear band above U1 -----
    def silk_line(x1, y1, x2, y2, w=0.2):
        s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(VEC(MM(x1), MM(y1))); s.SetEnd(VEC(MM(x2), MM(y2)))
        s.SetLayer(pcbnew.F_SilkS); s.SetWidth(MM(w)); board.Add(s)

    def silk_circle(cx, cy, r, w=0.2):
        s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_CIRCLE)
        s.SetCenter(VEC(MM(cx), MM(cy))); s.SetEnd(VEC(MM(cx + r), MM(cy)))
        s.SetLayer(pcbnew.F_SilkS); s.SetWidth(MM(w)); board.Add(s)

    cox, coy = 5.0 + DX, 8.2     # car origin (top-left of its 13.5 x 3.9 box)
    body = [(0,3.0),(0,2.3),(1.5,2.3),(3.0,0.8),(6.5,0.8),
            (8.5,2.3),(13.5,2.3),(13.5,3.0),(0,3.0)]
    for a, b in zip(body, body[1:]):
        silk_line(cox+a[0], coy+a[1], cox+b[0], coy+b[1])
    silk_circle(cox+3.0,  coy+3.0, 0.85)   # rear wheel
    silk_circle(cox+10.5, coy+3.0, 0.85)   # front wheel

    # signature in the open bottom-right area (right of Q1)
    sig = pcbnew.PCB_TEXT(board)
    sig.SetText("by Kubiq")
    sig.SetLayer(pcbnew.F_SilkS)
    sig.SetPosition(VEC(MM(33.0), MM(31.5)))
    sig.SetTextSize(VEC(MM(0.9), MM(0.9)))
    sig.SetTextThickness(MM(0.15))
    board.Add(sig)

    # ----- GND pour on B.Cu (saved UNFILLED; KiCad/`drc --refill-zones` fills it).
    #       In-script ZONE_FILLER.Fill segfaults standalone, so we skip it. -----
    gnd = get_net("GND")
    zone = pcbnew.ZONE(board)
    zone.SetLayer(pcbnew.B_Cu); zone.SetNet(gnd); zone.SetAssignedPriority(0)
    sps = pcbnew.SHAPE_POLY_SET(); sps.NewOutline()
    m = 0.4
    for x,y in [(ox+m,oy+m),(ox+W-m,oy+m),(ox+W-m,oy+H-m),(ox+m,oy+H-m)]:
        sps.Append(MM(x), MM(y))
    zone.SetOutline(sps)
    board.Add(zone)

    pcbnew.SaveBoard(os.path.join(OUT, PROJECT + ".kicad_pcb"), board)
    print("wrote pcb")
except Exception as e:
    import traceback; traceback.print_exc()
    print("!! PCB generation failed:", e)
