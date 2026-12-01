v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {Balanced MOS IF product detector: RF pair, switching quad, self-contained bias and complementary LO drive} 30 -600 0 0 0.43 0.43 {}
T {No ideal multiplier or external bias source. LO source is a test fixture at the chip pin.
Crossed output wires connect only where a junction is drawn; LO phase labels avoid long crossing gate wires.} 30 -540 0 0 0.27 0.27 {}
N 300 -360 2100 -360 {}
C {devices/iopin.sym} 1600 -360 0 0 {name=p1 lab=VDD}
C {devices/lab_pin.sym} 340 -230 0 0 {name=bulk_s3_0 lab=VGND}
C {stage03_res.sym} 300 -230 0 0 {name=RLP value=\{RDMIX\} m=1}
N 300 -360 300 -260 {}
N 300 -200 300 -60 {}
N 300 -60 1320 -60 {}
N 1320 -60 1320 170 {}
N 470 170 470 -60 {}
N 300 -60 100 -60 {}
C {devices/opin.sym} 100 -60 0 0 {name=p2 lab=OUT}
C {devices/lab_pin.sym} 940 -240 0 0 {name=bulk_s3_1 lab=VGND}
C {stage03_res.sym} 900 -240 0 0 {name=RLN value=\{RDMIX\} m=1}
N 900 -360 900 -270 {}
N 900 -210 900 -140 {}
N 900 -140 770 -140 {}
N 770 -140 770 170 {}
N 900 -140 1020 -140 {}
N 1020 -140 1020 170 {}
C {devices/lab_pin.sym} 900 -140 0 0 {name=l3 lab=mix_neg}
C {devices/nmos4.sym} 450 200 0 0 {name=S1 spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=\{WSW\} l=\{LSW\} m=1 extra="ad=\{WSW*.29\} as=\{WSW*.29\} pd=\{2*(WSW+.29)\} ps=\{2*(WSW+.29)\} nf=1"}
N 430 200 400 200 {}
C {devices/lab_pin.sym} 400 200 0 0 {name=l4 lab=lo_a}
N 470 200 495 200 {}
N 495 200 495 240 {}
C {devices/lab_pin.sym} 495 240 0 0 {name=l5 lab=VGND}
C {devices/nmos4.sym} 750 200 0 0 {name=S2 spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=\{WSW\} l=\{LSW\} m=1 extra="ad=\{WSW*.29\} as=\{WSW*.29\} pd=\{2*(WSW+.29)\} ps=\{2*(WSW+.29)\} nf=1"}
N 730 200 700 200 {}
C {devices/lab_pin.sym} 700 200 0 0 {name=l6 lab=lo_b}
N 770 200 795 200 {}
N 795 200 795 240 {}
C {devices/lab_pin.sym} 795 240 0 0 {name=l7 lab=VGND}
C {devices/nmos4.sym} 1000 200 0 0 {name=S3 spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=\{WSW\} l=\{LSW\} m=1 extra="ad=\{WSW*.29\} as=\{WSW*.29\} pd=\{2*(WSW+.29)\} ps=\{2*(WSW+.29)\} nf=1"}
N 980 200 950 200 {}
C {devices/lab_pin.sym} 950 200 0 0 {name=l8 lab=lo_a}
N 1020 200 1045 200 {}
N 1045 200 1045 240 {}
C {devices/lab_pin.sym} 1045 240 0 0 {name=l9 lab=VGND}
C {devices/nmos4.sym} 1300 200 0 0 {name=S4 spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=\{WSW\} l=\{LSW\} m=1 extra="ad=\{WSW*.29\} as=\{WSW*.29\} pd=\{2*(WSW+.29)\} ps=\{2*(WSW+.29)\} nf=1"}
N 1280 200 1250 200 {}
C {devices/lab_pin.sym} 1250 200 0 0 {name=l10 lab=lo_b}
N 1320 200 1345 200 {}
N 1345 200 1345 240 {}
C {devices/lab_pin.sym} 1345 240 0 0 {name=l11 lab=VGND}
N 470 230 470 360 {}
N 470 360 770 360 {}
N 770 360 770 230 {}
N 620 360 620 470 {}
C {devices/lab_pin.sym} 620 400 0 0 {name=l12 lab=rf_d1}
N 1020 230 1020 360 {}
N 1020 360 1320 360 {}
N 1320 360 1320 230 {}
N 1120 360 1120 470 {}
C {devices/lab_pin.sym} 1120 400 0 0 {name=l13 lab=rf_d2}
C {devices/nmos4.sym} 600 500 0 0 {name=RF1 spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=\{WRF\} l=\{LRF\} m=1 extra="ad=\{WRF*.29\} as=\{WRF*.29\} pd=\{2*(WRF+.29)\} ps=\{2*(WRF+.29)\} nf=1"}
C {devices/nmos4.sym} 1140 500 0 1 {name=RF2 spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=\{WRF\} l=\{LRF\} m=1 extra="ad=\{WRF*.29\} as=\{WRF*.29\} pd=\{2*(WRF+.29)\} ps=\{2*(WRF+.29)\} nf=1"}
N 620 500 660 500 {}
C {devices/lab_pin.sym} 660 500 0 1 {name=l14 lab=VGND}
N 1120 500 1080 500 {}
C {devices/lab_pin.sym} 1080 500 0 0 {name=l15 lab=VGND}
N 620 530 620 650 {}
N 620 650 1120 650 {}
N 1120 650 1120 530 {}
N 870 650 870 770 {}
C {devices/lab_pin.sym} 870 650 0 0 {name=l16 lab=tail}
C {devices/ipin.sym} 40 500 0 0 {name=p17 lab=RF}
N 40 500 270 500 {}
C {stage03_cap.sym} 300 500 1 0 {name=CRF value=\{CDMIXIN\} m=1}
N 330 500 580 500 {}
C {devices/lab_pin.sym} 460 500 0 0 {name=l18 lab=rf_gate}
N 400 500 400 580 {}
C {devices/lab_pin.sym} 440 610 0 0 {name=bulk_s3_2 lab=VGND}
C {stage03_res.sym} 400 610 0 0 {name=RGB value=\{RGMIX\} m=1}
N 400 640 400 670 {}
C {devices/lab_pin.sym} 400 670 0 0 {name=l19 lab=vb}
N 1160 500 1700 500 {}
N 1700 500 1700 600 {}
N 1700 600 1900 600 {}
C {devices/lab_pin.sym} 1900 600 0 0 {name=l20 lab=vb}
C {devices/lab_pin.sym} 1940 530 0 0 {name=bulk_s3_3 lab=VGND}
C {stage03_res.sym} 1900 530 0 0 {name=RVP value=\{RVMIX\} m=1}
N 1900 500 1900 460 {}
C {devices/lab_pin.sym} 1900 460 0 0 {name=l21 lab=VDD}
N 1900 560 1900 640 {}
C {devices/lab_pin.sym} 1940 670 0 0 {name=bulk_s3_4 lab=VGND}
C {stage03_res.sym} 1900 670 0 0 {name=RVN value=\{RVMIX\} m=1}
N 1900 700 1900 980 {}
N 1900 600 2100 600 {}
N 2100 600 2100 720 {}
C {stage03_cap.sym} 2100 750 0 0 {name=CVB value=\{CDVMIX\} m=1}
N 2100 780 2100 980 {}
C {devices/lab_pin.sym} 140 650 0 0 {name=bulk_s3_5 lab=VGND}
C {stage03_res.sym} 100 650 0 0 {name=RBIAS value=\{RBIASMIX\} m=1}
C {devices/lab_pin.sym} 100 620 0 0 {name=l22 lab=VDD}
N 100 680 100 770 {}
C {devices/nmos4.sym} 80 800 0 0 {name=BIAS spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=\{WBIASMIX\} l=\{LBIASMIX\} m=1 extra="ad=\{WBIASMIX*.29\} as=\{WBIASMIX*.29\} pd=\{2*(WBIASMIX+.29)\} ps=\{2*(WBIASMIX+.29)\} nf=1"}
N 60 800 20 800 {}
N 20 800 20 720 {}
N 20 720 100 720 {}
C {devices/lab_pin.sym} 100 720 0 0 {name=l23 lab=nb}
N 100 800 140 800 {}
C {devices/lab_pin.sym} 140 800 0 1 {name=l24 lab=VGND}
C {devices/nmos4.sym} 850 800 0 0 {name=TAIL spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=\{WTAILMIX\} l=\{LBIASMIX\} m=1 extra="ad=\{WTAILMIX*.29\} as=\{WTAILMIX*.29\} pd=\{2*(WTAILMIX+.29)\} ps=\{2*(WTAILMIX+.29)\} nf=1"}
N 100 720 320 720 {}
N 320 720 320 800 {}
N 320 800 830 800 {}
N 870 800 930 800 {}
C {devices/lab_pin.sym} 930 800 0 1 {name=l25 lab=VGND}
N 100 830 100 980 {}
N 100 980 2100 980 {}
N 870 830 870 980 {}
C {devices/iopin.sym} 1500 980 0 0 {name=p26 lab=VGND}
C {devices/ipin.sym} 1720 100 0 0 {name=p27 lab=LO}
N 1720 100 1840 100 {}
C {lo_buffer.sym} 1900 100 0 0 {name=XLO1 }
N 1960 100 2140 100 {}
C {devices/lab_pin.sym} 2030 100 0 0 {name=l28 lab=lo_a}
C {lo_buffer.sym} 2200 100 0 0 {name=XLO2 }
N 2260 100 2380 100 {}
C {devices/lab_pin.sym} 2380 100 0 1 {name=l29 lab=lo_b}
C {devices/lab_pin.sym} 1900 40 0 0 {name=l30 lab=VDD}
C {devices/lab_pin.sym} 1900 160 0 0 {name=l31 lab=VGND}
C {devices/lab_pin.sym} 2200 40 0 0 {name=l32 lab=VDD}
C {devices/lab_pin.sym} 2200 160 0 0 {name=l33 lab=VGND}
T {OUT is one loaded mixer output; mix_neg remains internally terminated. Only RF and LO cross the chip boundary.
R/C use SKY130 MIM and poly models; geometry is provisional. Matched MOS instances do not imply measured LO isolation or mismatch tolerance.} 30 1080 0 0 0.28 0.28 {}

C {stage03_cap.sym} 500 720 0 0 {name=CSH value=\{CDSH\} m=1}
N 500 500 500 690 {}
N 500 750 500 980 {}
