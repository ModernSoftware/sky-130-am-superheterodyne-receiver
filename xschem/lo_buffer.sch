v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {SKY130 LO inverter (two instances inside the mixer)} 30 -200 0 0 0.4 0.4 {}
C {devices/ipin.sym} 40 0 0 0 {name=p1 lab=IN}
N 40 0 160 0 {}
N 160 0 160 -90 {}
N 160 -90 200 -90 {}
N 160 0 160 90 {}
N 160 90 200 90 {}
C {devices/pmos4.sym} 220 -90 0 0 {name=P spiceprefix=X model=sky130_fd_pr__pfet_01v8 w=\{WLOP\} l=\{LLO\} m=1 extra="ad=\{WLOP*.29\} as=\{WLOP*.29\} pd=\{2*(WLOP+.29)\} ps=\{2*(WLOP+.29)\} nf=1"}
C {devices/nmos4.sym} 220 90 0 0 {name=N spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=\{WLON\} l=\{LLO\} m=1 extra="ad=\{WLON*.29\} as=\{WLON*.29\} pd=\{2*(WLON+.29)\} ps=\{2*(WLON+.29)\} nf=1"}
N 240 -60 240 60 {}
N 240 0 440 0 {}
C {devices/opin.sym} 440 0 0 0 {name=p2 lab=OUT}
N 240 -120 240 -160 {}
C {devices/iopin.sym} 240 -160 0 0 {name=p3 lab=VDD}
N 240 120 240 160 {}
C {devices/iopin.sym} 240 160 0 0 {name=p4 lab=VGND}
N 240 -90 330 -90 {}
C {devices/lab_pin.sym} 330 -90 0 1 {name=l5 lab=VDD}
N 240 90 330 90 {}
C {devices/lab_pin.sym} 330 90 0 1 {name=l6 lab=VGND}
