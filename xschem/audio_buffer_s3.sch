v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {Audio buffer: differential input + Miller-compensated common-source output} 20 -350 0 0 0.4 0.4 {}
T {Negative input feedback is wired by the parent. Output goes through the existing pad RC.
Parallel output fingers stay within the SKY130 model geometry bins.} 20 -290 0 0 0.27 0.27 {}
N 100 -200 1600 -200 {}
C {devices/iopin.sym} 800 -200 0 0 {name=p1 lab=VDD}
N 100 550 1600 550 {}
C {devices/iopin.sym} 800 550 0 0 {name=p2 lab=VGND}
C {devices/lab_pin.sym} 140 -90 0 0 {name=bulk_s3_0 lab=VGND}
C {stage03_res.sym} 100 -90 0 0 {name=RREF value=\{RBUF\} m=1}
N 100 -200 100 -120 {}
N 100 -60 100 150 {}
C {devices/nmos4.sym} 80 180 0 0 {name=BN spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=4 l=2 m=1 extra="ad=1.16 as=1.16 pd=8.58 ps=8.58 nf=1"}
N 60 180 30 180 {}
N 30 180 30 20 {}
N 30 20 100 20 {}
C {devices/lab_pin.sym} 100 20 0 0 {name=l3 lab=nb}
N 100 210 100 550 {}
C {devices/lab_pin.sym} 100 180 0 1 {name=l4 lab=VGND}
C {devices/pmos4.sym} 300 -90 0 0 {name=BP spiceprefix=X model=sky130_fd_pr__pfet_01v8 w=4 l=2 m=1 extra="ad=1.16 as=1.16 pd=8.58 ps=8.58 nf=1"}
N 320 -120 320 -200 {}
N 320 -60 320 150 {}
N 280 -90 250 -90 {}
N 250 -90 250 20 {}
N 250 20 320 20 {}
C {devices/lab_pin.sym} 320 20 0 0 {name=l5 lab=pb}
C {devices/lab_pin.sym} 320 -90 0 1 {name=l6 lab=VDD}
C {devices/nmos4.sym} 300 180 0 0 {name=BPULL spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=4 l=2 m=1 extra="ad=1.16 as=1.16 pd=8.58 ps=8.58 nf=1"}
C {devices/lab_pin.sym} 280 180 0 0 {name=l7 lab=nb}
C {devices/lab_pin.sym} 320 180 0 1 {name=l8 lab=VGND}
N 320 210 320 550 {}
C {devices/nmos4.sym} 600 200 0 0 {name=I1 spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=20 l=2 m=1 extra="ad=5.8 as=5.8 pd=40.58 ps=40.58 nf=1"}
C {devices/nmos4.sym} 1000 200 0 1 {name=I2 spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=20 l=2 m=1 extra="ad=5.8 as=5.8 pd=40.58 ps=40.58 nf=1"}
C {devices/ipin.sym} 500 200 0 0 {name=p9 lab=INM}
N 500 200 580 200 {}
C {devices/ipin.sym} 1120 200 0 0 {name=p10 lab=INP}
N 1020 200 1120 200 {}
C {devices/lab_pin.sym} 620 200 0 1 {name=l11 lab=VGND}
C {devices/lab_pin.sym} 980 200 0 0 {name=l12 lab=VGND}
N 620 230 620 350 {}
N 620 350 980 350 {}
N 980 350 980 230 {}
N 800 350 800 400 {}
C {devices/nmos4.sym} 780 430 0 0 {name=TAIL spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=8 l=2 m=1 extra="ad=2.32 as=2.32 pd=16.58 ps=16.58 nf=1"}
C {devices/lab_pin.sym} 760 430 0 0 {name=l13 lab=nb}
C {devices/lab_pin.sym} 800 430 0 1 {name=l14 lab=VGND}
N 800 460 800 550 {}
C {devices/pmos4.sym} 600 -90 0 0 {name=L1 spiceprefix=X model=sky130_fd_pr__pfet_01v8 w=20 l=2 m=1 extra="ad=5.8 as=5.8 pd=40.58 ps=40.58 nf=1"}
C {devices/pmos4.sym} 1000 -90 0 1 {name=L2 spiceprefix=X model=sky130_fd_pr__pfet_01v8 w=20 l=2 m=1 extra="ad=5.8 as=5.8 pd=40.58 ps=40.58 nf=1"}
N 620 -120 620 -200 {}
N 620 -60 620 170 {}
C {devices/lab_pin.sym} 620 -90 0 0 {name=l15 lab=VDD}
N 980 -120 980 -200 {}
N 980 -60 980 170 {}
C {devices/lab_pin.sym} 980 -90 0 0 {name=l16 lab=VDD}
N 580 -90 540 -90 {}
N 540 -90 540 30 {}
N 540 30 620 30 {}
N 540 30 540 90 {}
N 540 90 1060 90 {}
N 1060 90 1060 -90 {}
N 1060 -90 1020 -90 {}
C {devices/lab_pin.sym} 620 30 0 0 {name=l17 lab=n1}
C {devices/lab_pin.sym} 980 30 0 0 {name=l18 lab=n2}
C {devices/pmos4.sym} 1480 -90 0 0 {name=OUTP spiceprefix=X model=sky130_fd_pr__pfet_01v8 w=20 l=2 m=7 extra="ad=5.8 as=5.8 pd=40.58 ps=40.58 nf=1"}
C {devices/lab_pin.sym} 1460 -90 0 0 {name=l19 lab=pb}
C {devices/lab_pin.sym} 1500 -90 0 1 {name=l20 lab=VDD}
N 1500 -120 1500 -200 {}
C {devices/nmos4.sym} 1480 430 0 0 {name=OUTN spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=20 l=1 m=5 extra="ad=5.8 as=5.8 pd=40.58 ps=40.58 nf=1"}
C {devices/lab_pin.sym} 1500 430 0 1 {name=l21 lab=VGND}
N 1500 460 1500 550 {}
N 1460 430 1300 430 {}
N 1300 430 1300 130 {}
N 1300 130 980 130 {}
N 1500 -60 1500 400 {}
N 1500 200 1700 200 {}
C {devices/opin.sym} 1700 200 0 0 {name=p22 lab=OUT}
C {devices/lab_pin.sym} 1180 40 0 0 {name=bulk_s3_1 lab=VGND}
C {stage03_res.sym} 1180 0 1 0 {name=RCOMP value=\{RZ\} m=1}
N 980 0 1150 0 {}
N 1210 0 1290 0 {}
C {stage03_cap.sym} 1320 0 1 0 {name=CCOMP value=\{CCOMP\} m=1}
N 1350 0 1500 0 {}
