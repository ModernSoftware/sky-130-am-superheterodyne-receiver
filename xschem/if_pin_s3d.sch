v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {Current-biased NMOS gain stage; PMOS mirror load} 20 -180 0 0 0.38 0.38 {}
C {devices/iopin.sym} 300 -100 0 0 {name=p1 lab=VDD}
C {devices/iopin.sym} 300 430 0 0 {name=p2 lab=VGND}
N 300 -100 300 -30 {}
N 300 300 300 430 {}
C {devices/pmos4.sym} 280 0 0 0 {name=P spiceprefix=X model=sky130_fd_pr__pfet_01v8 w=4 l=2 m=1 extra="ad=1.16 as=1.16 pd=8.58 ps=8.58 nf=1"}
C {devices/lab_pin.sym} 300 0 0 1 {name=l3 lab=VDD}
C {devices/ipin.sym} 60 0 0 0 {name=p4 lab=BP}
N 60 0 260 0 {}
N 300 30 300 170 {}
C {devices/nmos4.sym} 280 200 0 0 {name=N spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=20 l=2 m=1 extra="ad=5.8 as=5.8 pd=40.58 ps=40.58 nf=1"}
C {devices/lab_pin.sym} 300 200 0 1 {name=l5 lab=VGND}
C {devices/ipin.sym} 60 200 0 0 {name=p6 lab=IN}
N 60 200 260 200 {}
N 300 100 520 100 {}
C {devices/opin.sym} 520 100 0 0 {name=p7 lab=OUT}
N 300 230 300 240 {}
C {stage03_res.sym} 300 270 0 0 {name=DEG value=\{RDEGD\}}
N 340 270 410 270 {}
C {devices/lab_pin.sym} 410 270 0 1 {name=l8 lab=VGND}
T {DC output-to-input feedback is wired in the parent.
BP is generated inside the chip; no additional pad.
This is a current-output stage, not a low-impedance tank driver.} 20 490 0 0 0.25 0.25 {}
