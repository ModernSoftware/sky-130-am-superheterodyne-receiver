v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {One-pin oscillator tank on the board} 30 -220 0 0 0.43 0.43 {}
T {CTUNE is the variable section plus trim. CBOARD models wiring.
The bypassed divider biases the pad through the coil. RLOSS models series loss at the target frequency.} 30 -160 0 0 0.26 0.26 {}
C {devices/iopin.sym} 30 0 0 0 {name=p1 lab=PAD}
N 30 0 550 0 {}
N 550 0 550 50 {}
N 130 0 130 140 {}
C {devices/capa.sym} 130 170 0 0 {name=CT value=\{CTUNE\} m=1}
N 130 200 130 350 {}
N 330 0 330 140 {}
C {devices/capa.sym} 330 170 0 0 {name=CS value=\{CBOARD\} m=1}
N 330 200 330 350 {}
C {devices/ind.sym} 550 80 0 0 {name=L1 value=\{LTANK\} m=1}
N 550 110 550 150 {}
C {devices/res.sym} 550 180 0 0 {name=RLOSS value=\{6.283185307179586*FTARGET*LTANK/QTANK\} m=1}
N 550 210 550 240 {}
N 550 240 840 240 {}
N 550 240 550 260 {}
C {devices/capa.sym} 550 290 0 0 {name=CBY value=\{CBYPASS\} m=1}
N 550 320 550 350 {}
C {devices/iopin.sym} 840 0 0 0 {name=p2 lab=VDD}
N 840 0 840 100 {}
C {devices/res.sym} 840 130 0 0 {name=RTOP value=\{RDIV\} m=1}
N 840 160 840 260 {}
C {devices/res.sym} 840 290 0 0 {name=RBOT value=\{RDIV\} m=1}
N 840 320 840 350 {}
N 840 350 130 350 {}
C {devices/iopin.sym} 130 350 0 0 {name=p3 lab=VGND}
