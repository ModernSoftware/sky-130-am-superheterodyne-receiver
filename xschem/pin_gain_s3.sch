v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {SKY130 source-degenerated inverter; RDEG on-chip (ideal resistor model).
Bodies stay at supply rails. Feedback resistor is in the parent schematic.} 20 -420 0 0 0.3 0.3 {}
C {devices/lab_pin.sym} 340 -300 0 0 {name=bulk_s3_0 lab=VGND}
C {stage03_res.sym} 300 -300 0 0 {name=RP value=\{RDEG\} m=1}
C {devices/lab_pin.sym} 340 40 0 0 {name=bulk_s3_1 lab=VGND}
C {stage03_res.sym} 300 40 0 0 {name=RN value=\{RDEG\} m=1}
C {devices/pmos4.sym} 280 -200 0 0 {name=MP spiceprefix=X model=sky130_fd_pr__pfet_01v8 w=\{WDP\} l=\{LD\} m=1 extra="ad=\{WDP*0.29\} as=\{WDP*0.29\} pd=\{2*(WDP+0.29)\} ps=\{2*(WDP+0.29)\} nf=1"}
C {devices/lab_pin.sym} 300 -200 0 1 {name=bodyp lab=VDD}
N 180 -200 260 -200 {lab=IN}
C {devices/nmos4.sym} 280 -60 0 0 {name=MN spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=\{WDN\} l=\{LD\} m=1 extra="ad=\{WDN*0.29\} as=\{WDN*0.29\} pd=\{2*(WDN+0.29)\} ps=\{2*(WDN+0.29)\} nf=1"}
C {devices/lab_pin.sym} 300 -60 0 1 {name=bodyn lab=VGND}
N 180 -60 260 -60 {lab=IN}
N 300 -270 300 -230 {lab=ps}
N 300 -170 300 -90 {lab=OUT}
N 300 -130 440 -130 {lab=OUT}
N 300 -30 300 10 {lab=ns}
N 180 -200 180 -60 {lab=IN}
N 80 -130 180 -130 {lab=IN}
C {devices/ipin.sym} 80 -130 0 0 {name=p1 lab=IN}
C {devices/opin.sym} 440 -130 0 0 {name=p2 lab=OUT}
C {devices/iopin.sym} 300 -330 0 0 {name=p3 lab=VDD}
C {devices/iopin.sym} 300 70 0 0 {name=p4 lab=VGND}
