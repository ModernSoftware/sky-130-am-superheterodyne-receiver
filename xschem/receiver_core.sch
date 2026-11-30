v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {Stage 01 silicon core: IF gain/filter interfaces -> IF gain -> envelope detector -> audio} 30 -390 0 0 0.4 0.4 {}
T {RF_TEST bypasses the future RF mixer in this stage. LO_RESERVED is unused.
No behavioral rectifier, ideal amplifier, external bias generator or extra analog package pin is hidden here.} 30 -330 0 0 0.25 0.25 {}
C {devices/ipin.sym} 70 0 0 0 {name=p1 lab=RF_TEST}
N 70 0 150 0 {}
C {devices/capa.sym} 180 0 1 0 {name=CIN value=\{CINT\} m=1}
N 210 0 290 0 {}
C {cmos_gain_cell.sym} 350 0 0 0 {name=XGAIN1 }
N 410 0 630 0 {}
C {devices/opin.sym} 630 0 0 0 {name=p2 lab=IF_DRIVE}
C {devices/res.sym} 350 -160 1 0 {name=RFB1 value=\{RFEED\} m=1}
N 240 0 240 -160 {}
N 240 -160 320 -160 {}
N 380 -160 500 -160 {}
N 500 -160 500 0 {}
C {devices/lab_pin.sym} 350 -60 0 0 {name=l3 lab=VDD}
C {devices/lab_pin.sym} 350 60 0 0 {name=l4 lab=VGND}
C {devices/iopin.sym} 850 0 0 0 {name=p5 lab=LO_RESERVED}
N 850 0 920 0 {}
C {devices/noconn.sym} 920 0 0 0 {name=nc6 }
C {devices/iopin.sym} 1100 0 0 0 {name=p7 lab=VDD}
C {devices/iopin.sym} 1250 0 0 0 {name=p8 lab=VGND}
C {devices/ipin.sym} 70 500 0 0 {name=p9 lab=IF_RETURN}
N 70 500 290 500 {}
C {pin_gain_cell.sym} 350 500 0 0 {name=XGAIN2 }
N 410 500 620 500 {}
C {devices/iopin.sym} 500 500 0 0 {name=p10 lab=IF_OUT}
C {devices/res.sym} 350 320 1 0 {name=RFB2 value=\{RFEED\} m=1}
N 220 500 220 320 {}
N 220 320 320 320 {}
N 380 320 500 320 {}
N 500 320 500 500 {}
C {devices/lab_pin.sym} 350 440 0 0 {name=l11 lab=VDD}
C {devices/lab_pin.sym} 350 560 0 0 {name=l12 lab=VGND}
C {devices/capa.sym} 650 500 1 0 {name=CIF value=\{CI\} m=1}
N 680 500 790 500 {}
C {if_booster.sym} 850 500 0 0 {name=XBOOST1 }
N 910 500 1070 500 {}
C {devices/lab_pin.sym} 960 500 0 0 {name=l13 lab=boost1}
C {devices/res.sym} 850 320 1 0 {name=RBOOST1 value=\{RG\} m=1}
N 740 500 740 320 {}
N 740 320 820 320 {}
N 880 320 980 320 {}
N 980 320 980 500 {}
C {devices/lab_pin.sym} 850 440 0 0 {name=l14 lab=VDD}
C {devices/lab_pin.sym} 850 560 0 0 {name=l15 lab=VGND}
C {devices/capa.sym} 1100 500 1 0 {name=CGAIN value=\{CI\} m=1}
N 1130 500 1240 500 {}
C {if_booster.sym} 1300 500 0 0 {name=XBOOST2 }
N 1360 500 1530 500 {}
C {devices/lab_pin.sym} 1420 500 0 0 {name=l16 lab=det_in}
C {devices/res.sym} 1300 320 1 0 {name=RBOOST2 value=\{RG\} m=1}
N 1190 500 1190 320 {}
N 1190 320 1270 320 {}
N 1330 320 1440 320 {}
N 1440 320 1440 500 {}
C {devices/lab_pin.sym} 1300 440 0 0 {name=l17 lab=VDD}
C {devices/lab_pin.sym} 1300 560 0 0 {name=l18 lab=VGND}
C {envelope_detector.sym} 1630 500 0 0 {name=XDET }
N 1730 500 1870 500 {}
C {devices/opin.sym} 1870 500 0 0 {name=p19 lab=AUDIO}
C {devices/lab_pin.sym} 1630 420 0 0 {name=l20 lab=VDD}
C {devices/lab_pin.sym} 1630 580 0 0 {name=l21 lab=VGND}
T {The two additional IF gain cells provide sufficient swing for the MOS envelope detector.
Their input loading and the detector nonlinearity are included in the complete transistor simulation.
RFEED, RG, CIN, CI and the detector/audio R/C are intended silicon components; PDK layouts remain future work.} 70 690 0 0 0.28 0.28 {}
