v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {Stage 05E   |   IF level detector, loop storage and variable feedback} 20 -300 0 0 0.5 0.5 {}
T {1   Scale the shared bias} 20 -210 0 0 0.34 0.34 {}
T {2   Rectify IF around the replica bias} 400 -210 0 0 0.34 0.34 {}
T {3   Bias FLOOR below VDD and hold charge} 1120 -210 0 0 0.34 0.34 {}
T {4   Shunt RBOOST1} 2160 -210 0 0 0.34 0.34 {}
C {devices/iopin.sym} 140 -100 0 0 {name=p1 lab=VDD}
N 140 -100 1820 -100 {}
C {devices/iopin.sym} 140 680 0 0 {name=p2 lab=VGND}
N 140 680 2060 680 {}
C {devices/pmos4.sym} 120 90 0 0 {name=FEED spiceprefix=X model=sky130_fd_pr__pfet_01v8 w=0.7 l=18 m=1 extra="ad=0.203 as=0.203 pd=1.98 ps=1.98 nf=1"}
C {devices/lab_pin.sym} 140 90 0 1 {name=l3 lab=VDD}
N 140 -100 140 60 {}
C {devices/pmos4.sym} 490 90 0 0 {name=PR spiceprefix=X model=sky130_fd_pr__pfet_01v8 w=2 l=1.5 m=1 extra="ad=0.58 as=0.58 pd=4.58 ps=4.58 nf=1"}
C {devices/lab_pin.sym} 510 90 0 1 {name=l4 lab=VDD}
N 510 -100 510 60 {}
C {devices/pmos4.sym} 1010 90 0 0 {name=PS spiceprefix=X model=sky130_fd_pr__pfet_01v8 w=2 l=1.5 m=1 extra="ad=0.58 as=0.58 pd=4.58 ps=4.58 nf=1"}
C {devices/lab_pin.sym} 1030 90 0 1 {name=l5 lab=VDD}
N 1030 -100 1030 60 {}
C {devices/ipin.sym} 20 90 0 0 {name=p6 lab=BP}
N 20 90 100 90 {}
C {devices/nmos4.sym} 120 500 0 0 {name=MIRROR spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=20 l=0.5 m=8 extra="ad=5.8 as=5.8 pd=40.58 ps=40.58 nf=1"}
C {devices/lab_pin.sym} 140 500 0 1 {name=l7 lab=VGND}
N 140 120 140 470 {}
N 140 530 140 680 {}
C {devices/nmos4.sym} 490 500 0 0 {name=REF spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=0.5 l=5 m=5 extra="ad=0.145 as=0.145 pd=1.58 ps=1.58 nf=1"}
C {devices/lab_pin.sym} 510 500 0 1 {name=l8 lab=VGND}
N 510 120 510 470 {}
N 510 530 510 680 {}
C {devices/nmos4.sym} 1010 500 0 0 {name=SINK spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=0.5 l=5 m=6 extra="ad=0.145 as=0.145 pd=1.58 ps=1.58 nf=1"}
C {devices/lab_pin.sym} 1030 500 0 1 {name=l9 lab=VGND}
N 1030 120 1030 470 {}
N 1030 530 1030 680 {}
N 100 500 60 500 {}
N 60 500 60 380 {}
N 60 380 140 380 {}
N 140 380 380 380 {}
N 380 380 380 500 {}
N 380 500 470 500 {}
N 380 380 900 380 {}
N 900 380 900 500 {}
N 900 500 990 500 {}
C {devices/lab_wire.sym} 270 380 0 0 {name=l10 lab=nb}
N 470 90 400 90 {}
N 400 90 400 260 {}
N 400 260 510 260 {}
N 510 260 680 260 {}
C {devices/lab_wire.sym} 620 260 0 0 {name=l11 lab=pb}
C {stage03_res.sym} 710 260 1 0 {name=R value=1e7}
C {devices/lab_pin.sym} 710 300 0 0 {name=l12 lab=VGND}
N 740 260 900 260 {}
N 900 260 900 90 {}
N 900 90 990 90 {}
C {devices/lab_pin.sym} 900 260 0 1 {name=l13 lab=tap}
C {stage03_cap.sym} 760 90 1 0 {name=C value=1e-12}
C {devices/ipin.sym} 710 90 0 0 {name=p14 lab=SENSE}
N 710 90 730 90 {}
N 790 90 900 90 {}
C {devices/nmos4.sym} 1800 90 0 0 {name=FLOOR spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=0.5 l=10 m=1 extra="ad=0.145 as=0.145 pd=1.58 ps=1.58 nf=1"}
C {devices/lab_pin.sym} 1820 90 0 1 {name=l15 lab=VGND}
N 1820 -100 1820 60 {}
C {devices/pmos4.sym} 1320 -10 0 0 {name=TOP spiceprefix=X model=sky130_fd_pr__pfet_01v8 w=1 l=4 m=1 extra="ad=0.29 as=0.29 pd=2.58 ps=2.58 nf=1"}
C {devices/pmos4.sym} 1320 190 0 0 {name=BOT spiceprefix=X model=sky130_fd_pr__pfet_01v8 w=0.5 l=6 m=1 extra="ad=0.145 as=0.145 pd=1.58 ps=1.58 nf=1"}
C {devices/lab_pin.sym} 1340 -10 0 1 {name=l20 lab=VDD}
C {devices/lab_pin.sym} 1340 190 0 1 {name=l21 lab=VDD}
N 1340 -100 1340 -40 {}
N 1340 20 1340 160 {}
N 1340 90 1780 90 {}
C {devices/lab_wire.sym} 1610 90 0 0 {name=l22 lab=floor_bias}
N 1300 -10 1240 -10 {}
N 1240 -10 1240 260 {}
N 1240 190 1300 190 {}
N 1240 260 1340 260 {}
N 1340 220 1340 260 {}
C {devices/lab_pin.sym} 1240 260 0 0 {name=l23 lab=VGND}
N 1820 120 1820 300 {}
N 1030 300 2310 300 {}
C {devices/lab_wire.sym} 1740 300 0 0 {name=l16 lab=ctrl}
C {stage03_cap.sym} 2060 500 0 0 {name=H value=12e-12}
N 2060 300 2060 470 {}
N 2060 530 2060 680 {}
C {devices/nmos4.sym} 2330 300 0 0 {name=FB spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=0.5 l=3 m=1 extra="ad=0.145 as=0.145 pd=1.58 ps=1.58 nf=1"}
C {devices/lab_pin.sym} 2350 300 0 1 {name=l17 lab=VGND}
C {devices/iopin.sym} 2350 70 0 0 {name=p18 lab=OP}
C {devices/iopin.sym} 2350 520 0 0 {name=p19 lab=IP}
N 2350 70 2350 270 {}
N 2350 330 2350 520 {}
T {SENSE samples the isolated IF. IP and OP span the first booster. All three are internal nodes.} 20 790 0 0 0.31 0.31 {}
T {TOP and BOT set the floor gate bias. FB spans the first booster with W = 0.5 um and L = 3 um.} 20 860 0 0 0.31 0.31 {}
