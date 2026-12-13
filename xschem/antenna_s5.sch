v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {Ferrite loop   |   series induced voltage model} 20 -190 0 0 .43 .43 {}
T {EMF is the open-circuit voltage induced in the winding. RCOIL sets Q at the dial frequency.
CT is the RF section of the tuning capacitor. CS includes winding and board stray.
RATT is an external shunt for manual gain control. The coupling capacitor and pad are on the parent sheet.} 20 -125 0 0 .26 .26 {}
C {devices/ipin.sym} 20 0 0 0 {name=p1 lab=EMF}
N 20 0 110 0 {}
C {devices/res.sym} 140 0 1 0 {name=RCOIL value=\{RANT\} m=1}
N 170 0 290 0 {}
C {devices/ind.sym} 320 0 1 0 {name=L1 value=\{LANT\} m=1}
N 350 0 970 0 {}
C {devices/iopin.sym} 970 0 0 0 {name=p2 lab=ANT}
N 460 0 460 130 {}
C {devices/capa.sym} 460 160 0 0 {name=CT value=\{CANT\} m=1}
N 460 190 460 310 {}
N 670 0 670 130 {}
C {devices/capa.sym} 670 160 0 0 {name=CS value=\{CANTSTRAY\} m=1}
N 670 190 670 310 {}
N 880 0 880 130 {}
C {devices/res.sym} 880 160 0 0 {name=RATT value=\{RSHUNT\} m=1}
N 880 190 880 310 {}
N 880 310 460 310 {}
C {devices/iopin.sym} 460 310 0 0 {name=p3 lab=VGND}
