v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {Xicon 42IF106-RC: linear equivalent circuit, OFF CHIP} 40 -130 0 0 0.4 0.4 {}
T {Primary sections 103 + 50 turns; secondary 27 turns. First node of each L is dotted.
Series losses reproduce nominal open-secondary Q at 455 kHz; they are NOT measured DC resistance.
KP and KS are assumptions. Tuning capacitance is external and appears on the parent sheet.} 40 -75 0 0 0.25 0.25 {}
C {devices/iopin.sym} 100 40 0 0 {name=p1 lab=P1}
N 100 40 200 40 {}
N 200 40 200 70 {}
C {devices/res.sym} 200 100 0 0 {name=RA value=\{RFULL*103/153\} m=1}
N 200 130 200 150 {}
C {devices/ind.sym} 200 180 0 0 {name=LA value=\{LBASE*10609\} m=1}
N 200 210 200 250 {}
N 100 250 200 250 {}
C {devices/iopin.sym} 100 250 0 0 {name=p2 lab=P2}
N 200 250 200 280 {}
C {devices/res.sym} 200 310 0 0 {name=RB value=\{RFULL*50/153\} m=1}
N 200 340 200 360 {}
C {devices/ind.sym} 200 390 0 0 {name=LB value=\{LBASE*2500\} m=1}
N 200 420 200 460 {}
N 100 460 200 460 {}
C {devices/iopin.sym} 100 460 0 0 {name=p3 lab=P3}
C {devices/iopin.sym} 1050 100 0 0 {name=p4 lab=S4}
N 900 100 1050 100 {}
N 900 100 900 150 {}
C {devices/res.sym} 900 180 0 0 {name=RS value=\{RFULL*(27/153)^2*RS_SCALE\} m=1}
N 900 210 900 280 {}
C {devices/ind.sym} 900 310 0 0 {name=LS value=\{LBASE*729\} m=1}
N 900 340 900 400 {}
N 900 400 1050 400 {}
C {devices/iopin.sym} 1050 400 0 0 {name=p5 lab=S6}
C {devices/capa.sym} 650 210 0 0 {name=CPS value=\{CPS\} m=1}
C {devices/lab_pin.sym} 650 180 0 0 {name=l1 lab=P1}
C {devices/lab_pin.sym} 650 240 0 0 {name=l2 lab=S4}
C {mutual.sym} 500 510 0 0 {name=KAB L1=LA L2=LB value=\{KP\}}
C {mutual.sym} 500 570 0 0 {name=KAS L1=LA L2=LS value=\{KS\}}
C {mutual.sym} 500 630 0 0 {name=KBS L1=LB L2=LS value=\{KS\}}
C {devices/code_shown.sym} 40 730 0 0 {name=PARAMETERS only_toplevel=false value=".param LBASE=\{L106/(13109+2*KP*5150)\}
.param RFULL=\{(2*3.141592653589793*F0*L106/(Q106*Q_SCALE))\}"}
