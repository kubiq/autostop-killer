#!/usr/bin/env python3
"""Compact perfboard soldering layout for autostop-killer (15x8 holes, 2.54mm)."""

P = 46
COLS, ROWS = 15, 8
MARGIN = 62
W = MARGIN*2 + (COLS-1)*P
H = MARGIN*2 + (ROWS-1)*P + 60

def x(c): return MARGIN + (c-1)*P
def y(r): return MARGIN + (r-1)*P

C_GND="#111111"; C_12V="#e8820c"; C_VBAT="#8a5a2b"; C_5V="#d11d1d"; C_SIG="#1560d0"; C_GATE="#1a9e3b"

J1_12V=(1,2); J1_GND=(1,4); J1_SIG=(1,6)
D1_A=(2,2); D1_K=(4,2)
C1_P=(3,3); C1_N=(3,4)
U2_OUT=(5,2); U2_GND=(6,2); U2_IN=(7,2)
P1=(8,3);P2=(8,4);P3=(8,5);P4=(8,6)
P8=(11,3);P7=(11,4);P6=(11,5);P5=(11,6)
C2_P=(12,3); C2_N=(12,4)
Q_D=(13,6); Q_G=(14,6); Q_S=(15,6)
R1_T=(14,7); R1_B=(14,8)

svg=[]; add=svg.append
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="monospace">')
add(f'<rect width="{W}" height="{H}" fill="#f7f7f2"/>')
add(f'<rect x="{x(1)-24}" y="{y(1)-24}" width="{(COLS-1)*P+48}" height="{(ROWS-1)*P+48}" rx="14" fill="#1f7a3d" opacity="0.12" stroke="#1f7a3d" stroke-width="2"/>')
for c in range(1,COLS+1):
    for r in range(1,ROWS+1):
        add(f'<circle cx="{x(c)}" cy="{y(r)}" r="7" fill="#fff" stroke="#b9b9ad" stroke-width="2"/>')

def wire(a,b,color,w=6):
    add(f'<line x1="{x(a[0])}" y1="{y(a[1])}" x2="{x(b[0])}" y2="{y(b[1])}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>')
def polyp(pts,color,w=6):
    s=" ".join(f"{px},{py}" for px,py in pts)
    add(f'<polyline points="{s}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
def pad(p,color):
    add(f'<circle cx="{x(p[0])}" cy="{y(p[1])}" r="10" fill="{color}"/>')
    add(f'<circle cx="{x(p[0])}" cy="{y(p[1])}" r="4" fill="#fff"/>')

# rails
add(f'<line x1="{x(1)}" y1="{y(8)}" x2="{x(15)}" y2="{y(8)}" stroke="{C_GND}" stroke-width="10" stroke-linecap="round"/>')
add(f'<text x="{x(1)}" y="{y(8)+34}" fill="{C_GND}" font-size="17" font-weight="bold">GND rail — bare wire along bottom row</text>')
add(f'<line x1="{x(5)}" y1="{y(1)}" x2="{x(11)}" y2="{y(1)}" stroke="{C_5V}" stroke-width="10" stroke-linecap="round"/>')
add(f'<text x="{x(5)}" y="{y(1)-16}" fill="{C_5V}" font-size="17" font-weight="bold">+5V rail — bare wire</text>')

# nets
wire(J1_12V,D1_A,C_12V)
wire(D1_K,C1_P,C_VBAT); wire(D1_K,U2_IN,C_VBAT)
wire(U2_OUT,(5,1),C_5V); wire(P8,(11,1),C_5V); wire(C2_P,P8,C_5V)
for p in [J1_GND,C1_N,U2_GND,P4,C2_N,Q_S]:
    wire(p,(p[0],8),C_GND)
# gate: PB0 -> row7 -> R1 top(=gate node); Q gate -> R1 top
polyp([(x(11),y(6)),(x(11),y(7)),(x(14),y(7))],C_GATE)
wire(Q_G,R1_T,C_GATE)
# ISG signal: drain -> mid-channel (below row7) -> across -> up to J1
yc=y(7)+16
polyp([(x(13),y(6)),(x(13),yc),(x(1),yc),(x(1),y(6))],C_SIG)

# bodies
add(f'<rect x="{x(1)-17}" y="{y(2)-17}" width="34" height="{4*P}" rx="6" fill="none" stroke="#444" stroke-width="2"/>')
add(f'<text x="{x(1)-40}" y="{y(2)-24}" font-size="15" fill="#333">J1</text>')
add(f'<rect x="{x(2)-8}" y="{y(2)-17}" width="{2*P+16}" height="34" rx="4" fill="#222"/>')
add(f'<rect x="{x(4)-7}" y="{y(2)-17}" width="9" height="34" fill="#ccc"/>')
add(f'<text x="{x(2)-4}" y="{y(2)-26}" font-size="14" fill="#222">D1 SS34</text>')
add(f'<circle cx="{x(3)}" cy="{(y(3)+y(4))/2}" r="28" fill="#2a3a8a" opacity="0.85"/>')
add(f'<text x="{x(3)-22}" y="{(y(3)+y(4))/2+50}" font-size="13" fill="#2a3a8a">C1 100µF</text>')
add(f'<path d="M {x(5)-16} {y(2)} A 34 34 0 0 1 {x(7)+16} {y(2)} Z" fill="#333" opacity="0.85"/>')
add(f'<text x="{x(5)-6}" y="{y(2)-26}" font-size="14" fill="#333">U2 78L05</text>')
add(f'<text x="{x(5)-8}" y="{y(2)+38}" font-size="12" fill="#333">O   G   I</text>')
add(f'<rect x="{x(8)-16}" y="{y(3)-17}" width="{3*P+32}" height="{3*P+34}" rx="6" fill="#111" opacity="0.85"/>')
add(f'<path d="M {(x(8)+x(11))/2-13} {y(3)-17} a 13 13 0 0 0 26 0" fill="#f7f7f2"/>')
add(f'<circle cx="{x(8)-5}" cy="{y(3)-5}" r="4" fill="#fff"/>')
add(f'<text x="{(x(8)+x(11))/2-30}" y="{(y(4)+y(5))/2+5}" font-size="14" fill="#fff">ATtiny85</text>')
add(f'<rect x="{x(12)-15}" y="{(y(3)+y(4))/2-15}" width="30" height="30" rx="8" fill="#c98a2b"/>')
add(f'<text x="{x(12)+18}" y="{(y(3)+y(4))/2+5}" font-size="13" fill="#a06a10">C2 100nF</text>')
add(f'<path d="M {x(13)-16} {y(6)} A 34 34 0 0 1 {x(15)+16} {y(6)} Z" fill="#333" opacity="0.85"/>')
add(f'<text x="{x(13)-6}" y="{y(6)-26}" font-size="14" fill="#333">Q1 BS170</text>')
add(f'<text x="{x(13)-8}" y="{y(6)+38}" font-size="12" fill="#333">D   G   S</text>')
add(f'<rect x="{x(14)-9}" y="{y(7)-8}" width="18" height="{P+16}" rx="6" fill="#d8c48a" stroke="#8a6d20"/>')
add(f'<text x="{x(14)+16}" y="{(y(7)+y(8))/2+2}" font-size="13" fill="#7a5c10">R1 100k</text>')

for p,col in [(J1_12V,C_12V),(D1_A,C_12V),(D1_K,C_VBAT),(C1_P,C_VBAT),(U2_IN,C_VBAT),
              (U2_OUT,C_5V),(P8,C_5V),(C2_P,C_5V),
              (J1_GND,C_GND),(C1_N,C_GND),(U2_GND,C_GND),(P4,C_GND),(C2_N,C_GND),(Q_S,C_GND),(R1_B,C_GND),
              (P5,C_GATE),(Q_G,C_GATE),(R1_T,C_GATE),(Q_D,C_SIG),(J1_SIG,C_SIG)]:
    pad(p,col)
labels={J1_12V:"+12V",J1_GND:"GND",J1_SIG:"ISG",P4:"4 GND",P5:"5 PB0",P8:"8 VCC",
        Q_D:"D",Q_G:"G",Q_S:"S",U2_IN:"IN",U2_OUT:"OUT"}
for p,t in labels.items():
    add(f'<text x="{x(p[0])+12}" y="{y(p[1])-11}" font-size="11" fill="#000">{t}</text>')

ly=H-26; lx=MARGIN
for t,c in [("+12V",C_12V),("+12V after D1",C_VBAT),("+5V",C_5V),("GND",C_GND),("PB0→gate",C_GATE),("ISG signal",C_SIG)]:
    add(f'<line x1="{lx}" y1="{ly}" x2="{lx+24}" y2="{ly}" stroke="{c}" stroke-width="7" stroke-linecap="round"/>')
    add(f'<text x="{lx+30}" y="{ly+5}" font-size="14" fill="#222">{t}</text>')
    lx+=len(t)*8.5+58
add('</svg>')
open("/tmp/proto_layout.svg","w").write("\n".join(svg))
print("ok")
