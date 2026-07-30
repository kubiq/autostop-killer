#!/usr/bin/env python3
"""Clean, crossing-free wiring schematic for the autostop-killer perfboard build.
Net colours match docs/protoboard-layout.png so the two read as a pair.
Planar layout: +5V rail across the top, GND rail across the middle-bottom,
and the ISG return runs as its own bus along the very bottom (crosses nothing)."""

W, H = 1200, 700
C_GND="#111111"; C_12V="#e8820c"; C_VBAT="#8a5a2b"; C_5V="#d11d1d"; C_SIG="#1560d0"; C_GATE="#1a9e3b"
INK="#222"

svg=[]; add=svg.append
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="monospace">')
add(f'<rect width="{W}" height="{H}" fill="#f7f7f2"/>')

def line(x1,y1,x2,y2,color,w=4):
    add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>')
def poly(pts,color,w=4):
    s=" ".join(f"{px},{py}" for px,py in pts)
    add(f'<polyline points="{s}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
def dot(x,y,color=INK):
    add(f'<circle cx="{x}" cy="{y}" r="6" fill="{color}"/>')
def txt(x,y,t,size=15,color=INK,anchor="start",weight="normal"):
    add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{t}</text>')

RAIL_Y=560     # GND rail
V5_Y=90        # +5V rail
ISG_Y=630      # ISG return bus (below everything)
RX=1110        # right return column
CHAIN=200      # top power-chain row

# ---- rails ----
line(150,RAIL_Y,1040,RAIL_Y,C_GND,6); txt(1036,RAIL_Y+26,"GND",15,C_GND,"end","bold")
line(560,V5_Y,900,V5_Y,C_5V,6);       txt(560,V5_Y-12,"+5 V",15,C_5V,"start","bold")

# ================= J1 connector (left) — pins spread to their net levels =================
JX=150
j_pins=[(200,"+12V",C_12V),(410,"GND",C_GND),(ISG_Y,"ISG",C_SIG)]
add(f'<rect x="{JX-46}" y="184" width="20" height="{ISG_Y-200+16}" rx="5" fill="none" stroke="#999" stroke-width="2"/>')
txt(JX-58,170,"J1",16,INK,"start","bold"); txt(JX-58,262,"to car",11,"#666")
for (jy,lab,col) in j_pins:
    add(f'<rect x="{JX-26}" y="{jy-16}" width="30" height="32" rx="3" fill="#fff" stroke="{INK}" stroke-width="2"/>')
    add(f'<circle cx="{JX}" cy="{jy}" r="5" fill="{col}"/>')
    if lab=="GND": txt(JX+14,jy+5,lab,12,col,"start","bold")   # GND wire drops down -> right side clear
    else:          txt(JX+2,jy-22,lab,12,col,"middle","bold")  # +12V/ISG wires exit right -> label above

# ================= +12V -> D1 -> VBAT =================
line(JX,200,250,CHAIN,C_12V)
add(f'<polygon points="250,188 250,212 274,200" fill="{INK}"/>')   # diode body (anode left)
line(274,186,274,214,INK,4)                                        # cathode bar
line(274,CHAIN,330,CHAIN,C_VBAT)
txt(262,180,"D1",13,INK,"middle"); txt(262,236,"SS34",11,"#666","middle")
VBAT_X=330; dot(VBAT_X,CHAIN,C_VBAT)

# ---- C1 bulk cap ----
line(VBAT_X,CHAIN,VBAT_X,290,C_VBAT)
line(VBAT_X-22,290,VBAT_X+22,290,C_VBAT,4)
add(f'<path d="M {VBAT_X-22} 310 A 40 18 0 0 0 {VBAT_X+22} 310" fill="none" stroke="{C_GND}" stroke-width="4"/>')
line(VBAT_X,310,VBAT_X,RAIL_Y,C_GND)
txt(VBAT_X+30,292,"C1 100µF",12,"#555"); txt(VBAT_X-30,288,"+",13,C_VBAT,"end","bold")

# ---- VBAT -> U2 IN ----
U2X=420
line(VBAT_X,CHAIN,U2X,CHAIN,C_VBAT)

# ================= U2 78L05 =================
add(f'<rect x="{U2X}" y="160" width="120" height="80" rx="6" fill="#fff" stroke="{INK}" stroke-width="2"/>')
txt(U2X+60,196,"78L05",15,INK,"middle","bold"); txt(U2X+60,220,"regulator",11,"#666","middle")
txt(U2X+6,180,"IN",11,"#666"); txt(U2X+114,180,"OUT",11,"#666","end"); txt(U2X+60,154,"GND",11,"#666","middle")
line(U2X+60,240,U2X+60,RAIL_Y,C_GND)          # U2 GND -> rail
OUT_X=U2X+120
line(OUT_X,CHAIN,600,CHAIN,C_5V); line(600,CHAIN,600,V5_Y,C_5V); dot(600,V5_Y,C_5V)  # OUT -> +5V rail

# ================= C2 decoupling from +5V rail =================
C2X=680; dot(C2X,V5_Y,C_5V)
line(C2X,V5_Y,C2X,300,C_5V)
line(C2X-20,300,C2X+20,300,C_5V,4); line(C2X-20,316,C2X+20,316,C_GND,4)
line(C2X,316,C2X,RAIL_Y,C_GND)
txt(C2X+28,312,"C2 100nF",12,"#555")

# ================= U1 ATtiny85 =================
UX,UY,UW,UH=770,250,150,180
add(f'<rect x="{UX}" y="{UY}" width="{UW}" height="{UH}" rx="6" fill="#fff" stroke="{INK}" stroke-width="2"/>')
txt(UX+UW/2,UY+80,"ATtiny85",16,INK,"middle","bold"); txt(UX+UW/2,UY+102,"U1",12,"#666","middle")
VCCX=UX+UW/2
line(VCCX,UY,VCCX,V5_Y,C_5V); dot(VCCX,V5_Y,C_5V); txt(VCCX+8,UY+16,"8 VCC",11,"#666")   # VCC -> +5V
line(VCCX,UY+UH,VCCX,RAIL_Y,C_GND); txt(VCCX+8,UY+UH-6,"4 GND",11,"#666")                 # GND -> rail
PB0Y=UY+90
line(UX+UW,PB0Y,1000,PB0Y,C_GATE); txt(UX+UW+6,PB0Y-8,"5 PB0",11,"#666","start")          # PB0 -> gate

# ================= R1 gate pulldown (taps the gate net) =================
R1X=955; dot(R1X,PB0Y,C_GATE)
line(R1X,PB0Y,R1X,PB0Y+40,C_GATE)
add(f'<rect x="{R1X-12}" y="{PB0Y+40}" width="24" height="60" rx="4" fill="#fff" stroke="{INK}" stroke-width="2"/>')
txt(R1X+18,PB0Y+76,"R1 100k",12,"#555")
line(R1X,PB0Y+100,R1X,RAIL_Y,C_GND)

# ================= Q1 BS170 (N-MOSFET) =================
GATEBAR_X=1000; CH_X=1018
line(GATEBAR_X,PB0Y-30,GATEBAR_X,PB0Y+30,INK,4)     # gate plate
line(CH_X,PB0Y-40,CH_X,PB0Y+40,INK,4)               # channel
line(CH_X,PB0Y-32,CH_X+37,PB0Y-32,INK,4)            # drain stub
line(CH_X,PB0Y+32,CH_X,RAIL_Y,C_GND,4)              # source -> GND
txt(CH_X+60,PB0Y+6,"Q1 BS170",13,INK); txt(CH_X+60,PB0Y+24,"D↑ G← S↓",11,"#666")
DRAIN_X=CH_X+37

# ================= ISG return bus — Q1 drain -> right column -> bottom -> J1 ISG =================
poly([(DRAIN_X,PB0Y-32),(RX,PB0Y-32),(RX,ISG_Y),(JX,ISG_Y)],C_SIG,4)
dot(DRAIN_X,PB0Y-32,C_SIG)

# ================= title + legend =================
txt(30,36,"autostop-killer — perfboard wiring schematic (no crossing wires)",20,INK,"start","bold")
txt(30,58,"Q1 ON (PB0 high) shorts ISG → GND = one press of the factory ISG button",13,"#555")

lx=30; ly=H-22
for t,c in [("+12V",C_12V),("+12V after D1",C_VBAT),("+5V",C_5V),("GND",C_GND),("PB0→gate",C_GATE),("ISG",C_SIG)]:
    line(lx,ly,lx+26,ly,c,6); txt(lx+32,ly+5,t,13,INK)
    lx+=len(t)*8.6+60

add('</svg>')
open("/tmp/proto_schematic.svg","w").write("\n".join(svg))
print("ok")
