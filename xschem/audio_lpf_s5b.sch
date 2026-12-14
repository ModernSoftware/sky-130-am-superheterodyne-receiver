v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {External audio filter   /   fourth-order Sallen-Key low-pass} 0 -280 0 0 .48 .48 {}
T {A    Low Q first       RA1, RA2 / CFA / CGA} 0 -200 0 0 .3 .3 {}
T {B    High Q second       RB1, RB2 / CFB / CGB} 650 -200 0 0 .3 .3 {}
C {devices/ipin.sym} 0 0 0 0 {name=p1 lab=VIN}
C {devices/opin.sym} 1300 0 0 0 {name=p2 lab=OUT}
C {devices/iopin.sym} 0 200 0 0 {name=p3 lab=VGND}
N 0 0 80 0 {}
C {devices/res.sym} 110 0 1 0 {name=RA1 value=\{RA1\} m=1}
N 140 0 260 0 {}
C {devices/res.sym} 290 0 1 0 {name=RA2 value=\{RA2\} m=1}
N 320 0 420 0 {}
N 200 0 200 -120 {}
N 200 -120 350 -120 {}
C {devices/capa.sym} 380 -120 1 0 {name=CFA value=\{CFA\} m=1}
N 410 -120 610 -120 {}
N 610 -120 610 0 {}
N 370 0 370 80 {}
C {devices/capa.sym} 370 110 0 0 {name=CGA value=\{CGA\} m=1}
N 370 140 370 200 {}
C {follower_s5b.sym} 500 0 0 0 {name=XFA}
N 500 70 500 200 {}
N 580 0 650 0 {}
C {devices/lab_pin.sym} 630 0 0 1 {name=lmid lab=mid}
N 650 0 730 0 {}
C {devices/res.sym} 760 0 1 0 {name=RB1 value=\{RB1\} m=1}
N 790 0 910 0 {}
C {devices/res.sym} 940 0 1 0 {name=RB2 value=\{RB2\} m=1}
N 970 0 1070 0 {}
N 850 0 850 -120 {}
N 850 -120 1000 -120 {}
C {devices/capa.sym} 1030 -120 1 0 {name=CFB value=\{CFB\} m=1}
N 1060 -120 1260 -120 {}
N 1260 -120 1260 0 {}
N 1020 0 1020 80 {}
C {devices/capa.sym} 1020 110 0 0 {name=CGB value=\{CGB\} m=1}
N 1020 140 1020 200 {}
C {follower_s5b.sym} 1150 0 0 0 {name=XFB}
N 1150 70 1150 200 {}
N 1230 0 1300 0 {}
N 0 200 1150 200 {}
