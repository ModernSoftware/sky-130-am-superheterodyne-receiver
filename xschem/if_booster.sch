v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {Experimental analog CMOS inverter: external DC feedback is REQUIRED.
Generic four-terminal symbols instantiate actual SKY130 PDK subcircuits.
W and L are in micrometres (the model library sets scale=1u).} 40 -350 0 0 0.3 0.3 {}
N 300 -270 300 -230 {lab=VDD}
N 300 -200 350 -200 {lab=VDD}
N 350 -270 350 -200 {lab=VDD}
N 300 -270 350 -270 {lab=VDD}
N 300 -170 300 -90 {lab=OUT}
N 300 -130 420 -130 {lab=OUT}
N 300 -30 300 10 {lab=VGND}
N 300 -60 350 -60 {lab=VGND}
N 350 -60 350 10 {lab=VGND}
N 300 10 350 10 {lab=VGND}
N 180 -200 260 -200 {lab=IN}
N 180 -200 180 -60 {lab=IN}
N 180 -60 260 -60 {lab=IN}
N 80 -130 180 -130 {lab=IN}
C {devices/pmos4.sym} 280 -200 0 0 {name=MP spiceprefix=X model=sky130_fd_pr__pfet_01v8 w=\{WBP\} l=\{LB\} m=1 extra="ad=\{WBP*0.29\} as=\{WBP*0.29\} pd=\{2*(WBP+0.29)\} ps=\{2*(WBP+0.29)\} nf=1"}
C {devices/nmos4.sym} 280 -60 0 0 {name=MN spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=\{WB\} l=\{LB\} m=1 extra="ad=\{WB*0.29\} as=\{WB*0.29\} pd=\{2*(WB+0.29)\} ps=\{2*(WB+0.29)\} nf=1"}
C {devices/ipin.sym} 80 -130 0 0 {name=p1 lab=IN}
C {devices/opin.sym} 420 -130 0 0 {name=p2 lab=OUT}
C {devices/iopin.sym} 300 -270 0 0 {name=p3 lab=VDD}
C {devices/iopin.sym} 300 10 0 0 {name=p4 lab=VGND}
