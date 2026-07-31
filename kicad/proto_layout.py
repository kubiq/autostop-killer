#!/usr/bin/env python3
"""Precise, crossing-free perfboard placement layout for autostop-killer.
Verified planar: +5V bare-wire rail (top), GND bare-wire rail (middle),
ISG insulated jumper as a bus along the bottom; every other net dodges the
rail ends so NO two wires cross."""

P = 54
COLS, ROWS = 24, 13
ML, MT = 78, 66
W = ML*2 + (COLS-1)*P
H = MT + (ROWS-1)*P + 96          # + legend band

def x(c): return ML + (c-1)*P
def y(r): return MT + (r-1)*P

C_GND="#141414"; C_12V="#e8820c"; C_VBAT="#8a5a2b"; C_5V="#d11d1d"; C_SIG="#1560d0"; C_GATE="#159b3b"

svg=[]; add=svg.append
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="monospace">')
add(f'<rect width="{W}" height="{H}" fill="#f6f6f0"/>')
# board
add(f'<rect x="{x(1)-30}" y="{y(1)-30}" width="{(COLS-1)*P+60}" height="{(ROWS-1)*P+60}" rx="16" '
    f'fill="#12703a" opacity="0.12" stroke="#12703a" stroke-width="2"/>')
for c in range(1,COLS+1):
    for r in range(1,ROWS+1):
        add(f'<circle cx="{x(c)}" cy="{y(r)}" r="7.5" fill="#fbfbf6" stroke="#b7b7ab" stroke-width="2"/>')

def polyc(cells,color,w=7):
    s=" ".join(f"{x(c)},{y(r)}" for c,r in cells)
    add(f'<polyline points="{s}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
def rail(c1,c2,r,color):
    add(f'<line x1="{x(c1)}" y1="{y(r)}" x2="{x(c2)}" y2="{y(r)}" stroke="{color}" stroke-width="11" stroke-linecap="round"/>')
def pad(c,r,color):
    add(f'<circle cx="{x(c)}" cy="{y(r)}" r="11" fill="{color}"/><circle cx="{x(c)}" cy="{y(r)}" r="4.5" fill="#fff"/>')
def npad(c,r):  # unconnected socket pad
    add(f'<circle cx="{x(c)}" cy="{y(r)}" r="9" fill="#8b8b80"/><circle cx="{x(c)}" cy="{y(r)}" r="3.5" fill="#fff"/>')
def lbl(c,r,t,dx=0,dy=0,size=12,color="#111",anchor="start",weight="bold"):
    add(f'<text x="{x(c)+dx}" y="{y(r)+dy}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{t}</text>')

# ---------- bare-wire rails ----------
rail(11,18,3,C_5V);  add(f'<text x="{x(11)}" y="{y(3)-16}" font-size="14" fill="{C_5V}" font-weight="bold">+5&#8202;V rail — bare wire</text>')
rail(2,22,10,C_GND); add(f'<text x="{x(2)}" y="{y(10)+30}" font-size="14" fill="{C_GND}" font-weight="bold">GND rail — bare wire</text>')

# ---------- net jumpers (drawn under component bodies) ----------
# +12V
polyc([(2,5),(4,5)],C_12V)
# VBAT  (D1 cathode -> C1+ -> U2 IN, all on row5 — IN is U2's left pin, no crossing)
polyc([(5,5),(9,5)],C_VBAT)
# +5V risers
polyc([(11,5),(11,3)],C_5V); polyc([(13,4),(13,3)],C_5V); polyc([(18,5),(18,3)],C_5V)
# GND drops
for cells in [[(2,7),(2,10)],[(7,7),(7,10)],[(10,5),(10,10)],[(13,6),(13,10)],[(15,8),(15,10)],[(22,8),(22,10)]]:
    polyc(cells,C_GND)
# GATE : PB0(18,8) -> (19,8)->(19,7)-> gate(22,7);  R1 tap (20,7)->(20,8)
polyc([(18,8),(19,8),(19,7),(22,7)],C_GATE)
polyc([(20,7),(20,8)],C_GATE)
# ISG : J1(2,6)->around left col1 -> bottom row12 -> up col23 -> drain(22,6)
polyc([(2,6),(1,6),(1,12),(23,12),(23,6),(22,6)],C_SIG)

# ---------- component bodies (semi-transparent so wiring shows) ----------
def to92_up(cc,rr,rad=1.05):  # horizontal TO-92, flat at bottom (legs down to pads)
    cx,cy=x(cc),y(rr)
    add(f'<path d="M {cx-rad*P} {cy} A {rad*P} {rad*P} 0 0 1 {cx+rad*P} {cy} Z" fill="#3b3b3b" opacity="0.82"/>')
def to92_left(cc,rr,rad=1.0):  # vertical TO-92, flat at right (legs right to pads)
    cx,cy=x(cc),y(rr)
    add(f'<path d="M {cx} {cy-rad*P} A {rad*P} {rad*P} 0 0 0 {cx} {cy+rad*P} Z" fill="#3b3b3b" opacity="0.82"/>')

# J1 header
add(f'<rect x="{x(2)-20}" y="{y(5)-20}" width="40" height="{2*P+40}" rx="6" fill="#2b2b2b" opacity="0.8"/>')
lbl(2,5,"J1",-46,-26,15,"#111")
# D1 SMB (bridges cols4-5)
add(f'<rect x="{x(4)-14}" y="{y(5)-15}" width="{P+28}" height="30" rx="4" fill="#232323" opacity="0.9"/>')
add(f'<rect x="{x(5)-9}" y="{y(5)-15}" width="10" height="30" fill="#cfcfcf"/>')  # cathode band
lbl(4,5,"D1 SS34",-8,-24,12,"#333")
# C1 electrolytic (pads 7,5 + / 7,7 -)
cx,cy=x(7),(y(5)+y(7))/2
add(f'<line x1="{cx}" y1="{y(5)}" x2="{cx}" y2="{y(7)}" stroke="#555" stroke-width="3"/>')  # legs
add(f'<circle cx="{cx}" cy="{cy}" r="{0.86*P}" fill="#26408f" opacity="0.9"/>')
add(f'<path d="M {cx-0.86*P} {cy} A {0.86*P} {0.86*P} 0 0 0 {cx+0.86*P} {cy} Z" fill="#16266a" opacity="0.92"/>')  # - half
lbl(7,5,"+",-4,-15,15,"#dfe6ff","middle"); lbl(7,7,"C1 100µF",-6,44,12,"#26408f","middle")
# U2 78L05 TO-92 seen from top — round body, FLAT edge marked on the far (up) side
cxu,cyu=x(10),y(5)-0.30*P
add(f'<circle cx="{cxu}" cy="{cyu}" r="{0.78*P}" fill="#3b3b3b" opacity="0.82"/>')
add(f'<rect x="{cxu-0.72*P}" y="{cyu-0.78*P}" width="{1.44*P}" height="7" rx="2" fill="#0c0c0c"/>')  # flat edge = faces away
lbl(10,4,"U2 78L05",0,-20,12,"#333","middle")
# C2 ceramic (pads 13,4 / 13,6)
add(f'<line x1="{x(13)}" y1="{y(4)}" x2="{x(13)}" y2="{y(6)}" stroke="#555" stroke-width="3"/>')  # legs
add(f'<rect x="{x(13)-17}" y="{y(5)-20}" width="34" height="40" rx="10" fill="#caa23a" opacity="0.92"/>')
lbl(13,4,"C2 100nF",22,-10,12,"#7a5f10")
# ATtiny DIP-8 (cols15/18, rows5-8)
add(f'<rect x="{x(15)-14}" y="{y(5)-16}" width="{3*P+28}" height="{3*P+32}" rx="7" fill="#191919" opacity="0.88"/>')
add(f'<path d="M {(x(15)+x(18))/2-14} {y(5)-16} a 14 14 0 0 0 28 0" fill="#f6f6f0"/>')  # notch
add(f'<circle cx="{x(15)-4}" cy="{y(5)-4}" r="4" fill="#fff"/>')  # pin1 dot
lbl(15,7,"ATtiny85",int(1.5*P),4,15,"#fff","middle")
# Q1 BS170 vertical TO-92 (pads col22 rows6,7,8) — body bulges left
to92_left(22,7); lbl(22,6,"Q1 BS170",int(0.5*P),-int(1.2*P),12,"#333")
# R1 vertical (pads 20,8 top / 20,10 bottom)
add(f'<rect x="{x(20)-11}" y="{y(8)+6}" width="22" height="{2*P-12}" rx="5" fill="#d8c48a" stroke="#8a6d20" stroke-width="1.5"/>')
for by in (0.55,0.95,1.35): add(f'<line x1="{x(20)-11}" y1="{y(8)+6+by*P*0.62}" x2="{x(20)+11}" y2="{y(8)+6+by*P*0.62}" stroke="#7a4a1a" stroke-width="3"/>')
lbl(20,9,"R1 100k",18,4,12,"#7a5c10")

# ---------- connected pads ----------
for c,r,col in [(2,5,C_12V),(4,5,C_12V),
                (5,5,C_VBAT),(7,5,C_VBAT),(9,5,C_VBAT),
                (11,5,C_5V),(13,4,C_5V),(18,5,C_5V),
                (2,7,C_GND),(7,7,C_GND),(10,5,C_GND),(13,6,C_GND),(15,8,C_GND),(20,10,C_GND),(22,8,C_GND),
                (18,8,C_GATE),(20,8,C_GATE),(22,7,C_GATE),
                (2,6,C_SIG),(22,6,C_SIG)]:
    pad(c,r,col)
# unconnected DIP socket pads
for c,r in [(15,5),(15,6),(15,7),(18,6),(18,7)]: npad(c,r)

# ---------- pin labels ----------
lbl(2,5,"+12V",16,-10,11,C_12V); lbl(2,6,"ISG",16,-10,11,C_SIG); lbl(2,7,"GND",16,16,11,C_GND)
lbl(9,5,"IN",0,34,10,"#333","middle"); lbl(10,5,"GND",0,34,10,"#333","middle"); lbl(11,5,"OUT",0,34,10,"#333","middle")
add(f'<text x="{x(10)}" y="{y(5)+54}" font-size="10.5" fill="#b00000" text-anchor="middle" font-weight="bold">78L05 — flat side AWAY</text>')
lbl(18,5,"8·VCC",16,-10,10,C_5V); lbl(15,8,"4·GND",-16,18,10,C_GND,"end"); lbl(18,8,"5·PB0",16,18,10,C_GATE)
lbl(22,6,"D",int(0.35*P),4,11,C_SIG); lbl(22,7,"G",int(0.35*P),4,11,C_GATE); lbl(22,8,"S",int(0.35*P),4,11,C_GND)

# ---------- legend ----------
lx=ML; ly=H-30
for t,c in [("+12V",C_12V),("+12V after D1",C_VBAT),("+5V",C_5V),("GND",C_GND),("PB0→gate",C_GATE),("ISG",C_SIG)]:
    add(f'<line x1="{lx}" y1="{ly}" x2="{lx+26}" y2="{ly}" stroke="{c}" stroke-width="8" stroke-linecap="round"/>')
    add(f'<text x="{lx+32}" y="{ly+5}" font-size="14" fill="#222">{t}</text>')
    lx+=len(t)*8.7+62

add('</svg>')
open("/tmp/proto_layout.svg","w").write("\n".join(svg))
print("ok")
