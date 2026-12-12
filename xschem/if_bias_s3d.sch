v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {Resistor-fed current reference and PMOS mirror bias} 20 -200 0 0 0.4 0.4 {}
T {Finite resistor starts current from VDD; no self-biased zero-current state.
Not a bandgap or a constant-gm reference. Verify supply-ramp settling.} 20 -145 0 0 0.25 0.25 {}
C {devices/iopin.sym} 300 -80 0 0 {name=p1 lab=VDD}
N 100 -80 550 -80 {}
C {devices/iopin.sym} 300 400 0 0 {name=p2 lab=VGND}
N 100 400 550 400 {}
C {stage03_res.sym} 100 20 0 0 {name=REF value=\{RIFREF\}}
N 140 20 210 20 {}
C {devices/lab_pin.sym} 210 20 0 1 {name=l3 lab=VGND}
N 100 -80 100 -10 {}
N 100 50 100 170 {}
C {devices/nmos4.sym} 80 200 0 0 {name=N spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=4 l=2 m=1 extra="ad=1.16 as=1.16 pd=8.58 ps=8.58 nf=1"}
N 60 200 30 200 {}
N 30 200 30 100 {}
N 30 100 100 100 {}
N 100 230 100 400 {}
C {devices/lab_pin.sym} 100 200 0 1 {name=l4 lab=VGND}
C {devices/pmos4.sym} 530 20 0 0 {name=P spiceprefix=X model=sky130_fd_pr__pfet_01v8 w=4 l=2 m=1 extra="ad=1.16 as=1.16 pd=8.58 ps=8.58 nf=1"}
N 550 -10 550 -80 {}
C {devices/lab_pin.sym} 550 20 0 1 {name=l5 lab=VDD}
N 550 50 550 170 {}
N 510 20 470 20 {}
N 470 20 470 100 {}
N 470 100 550 100 {}
C {devices/nmos4.sym} 530 200 0 0 {name=S spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=4 l=2 m=1 extra="ad=1.16 as=1.16 pd=8.58 ps=8.58 nf=1"}
N 100 100 230 100 {}
N 230 100 230 200 {}
N 230 200 510 200 {}
N 550 230 550 400 {}
C {devices/lab_pin.sym} 550 200 0 1 {name=l6 lab=VGND}
N 550 100 700 100 {}
C {devices/opin.sym} 700 100 0 0 {name=p7 lab=BP}
