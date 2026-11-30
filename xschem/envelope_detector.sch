v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {NMOS envelope detector, RC audio low-pass, PMOS output follower} 40 -250 0 0 0.42 0.42 {}
T {All MOS devices are SKY130. R/C are intended on chip; ideal placeholders until PDK/passive layout stage.
Audio is DC-biased and intended for a high-impedance load, not an 8-ohm speaker.} 40 -200 0 0 0.25 0.25 {}
C {devices/ipin.sym} 80 0 0 0 {name=p1 lab=IN}
N 80 0 260 0 {}
C {devices/nmos4.sym} 280 0 0 0 {name=MDET spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=\{WD\} l=\{LDDET\} m=1 extra="ad=\{WD*.29\} as=\{WD*.29\} pd=\{2*(WD+.29)\} ps=\{2*(WD+.29)\} nf=1"}
N 300 -30 300 -120 {}
N 300 -120 1140 -120 {}
C {devices/iopin.sym} 700 -120 0 0 {name=p2 lab=VDD}
N 300 0 350 0 {}
N 350 0 350 40 {}
C {devices/lab_pin.sym} 350 40 0 0 {name=l3 lab=VGND}
N 300 30 300 160 {}
N 300 160 710 160 {}
C {devices/lab_pin.sym} 390 160 0 0 {name=l4 lab=env}
N 300 160 300 220 {}
C {devices/res.sym} 300 250 0 0 {name=RDET value=\{RDET\} m=1}
N 480 160 480 220 {}
C {devices/capa.sym} 480 250 0 0 {name=CDET value=\{CDET\} m=1}
C {devices/res.sym} 740 160 1 0 {name=RLP value=\{RLP\} m=1}
N 770 160 1100 160 {}
C {devices/lab_pin.sym} 920 160 0 0 {name=l5 lab=lp}
N 920 160 920 220 {}
C {devices/capa.sym} 920 250 0 0 {name=CLP value=\{CLP\} m=1}
C {devices/pmos4.sym} 1120 160 0 0 {name=MAUDIO spiceprefix=X model=sky130_fd_pr__pfet_01v8 w=\{WAUDIO\} l=\{LAUDIO\} m=1 extra="ad=\{WAUDIO*.29\} as=\{WAUDIO*.29\} pd=\{2*(WAUDIO+.29)\} ps=\{2*(WAUDIO+.29)\} nf=1"}
N 1140 160 1240 160 {}
C {devices/lab_pin.sym} 1240 160 0 1 {name=l6 lab=VDD}
C {devices/res.sym} 1140 -90 0 0 {name=RAUD value=\{ROUT\} m=1}
N 1140 -60 1140 130 {}
N 1140 0 1370 0 {}
C {devices/opin.sym} 1370 0 0 0 {name=p7 lab=AUDIO}
N 300 280 300 360 {}
N 300 360 1140 360 {}
N 1140 360 1140 190 {}
N 480 280 480 360 {}
N 920 280 920 360 {}
C {devices/iopin.sym} 700 360 0 0 {name=p8 lab=VGND}
