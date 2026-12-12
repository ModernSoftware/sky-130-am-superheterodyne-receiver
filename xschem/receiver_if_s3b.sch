v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {Stage 03b IF: three external transformer nodes, linear IF gain, single-control product detector} 20 -300 0 0 0.4 0.4 {}
C {devices/ipin.sym} 20 0 0 0 {name=p1 lab=RF_TEST}
N 20 0 70 0 {}
C {stage03_cap.sym} 100 0 1 0 {name=CIN value=\{CINT\} m=1}
N 130 0 240 0 {}
C {cmos_gain_s3.sym} 300 0 0 0 {name=XGAIN1 }
N 360 0 500 0 {}
C {devices/opin.sym} 500 0 0 0 {name=p2 lab=IF_DRIVE}
N 180 0 180 -150 {}
N 180 -150 270 -150 {}
C {devices/lab_pin.sym} 300 -110 0 0 {name=bulk_s3_0 lab=VGND}
C {stage03_res.sym} 300 -150 1 0 {name=RFB1 value=\{RFEED\} m=1}
N 330 -150 430 -150 {}
N 430 -150 430 0 {}
C {devices/iopin.sym} 300 -60 0 0 {name=p3 lab=VDD}
C {devices/iopin.sym} 300 60 0 0 {name=p4 lab=VGND}
C {devices/iopin.sym} 650 0 0 0 {name=p5 lab=LO_RESERVED}
N 650 0 710 0 {}
C {devices/noconn.sym} 710 0 0 0 {name=nc6 }
C {devices/ipin.sym} 20 500 0 0 {name=p7 lab=IF_RETURN}
N 20 500 240 500 {}
C {pin_gain_s3.sym} 300 500 0 0 {name=XGAIN2 }
N 360 500 570 500 {}
C {devices/iopin.sym} 460 500 0 0 {name=p8 lab=IF_OUT}
N 180 500 180 320 {}
N 180 320 270 320 {}
C {devices/lab_pin.sym} 300 360 0 0 {name=bulk_s3_1 lab=VGND}
C {stage03_res.sym} 300 320 1 0 {name=RFB2 value=\{RFEED\} m=1}
N 330 320 460 320 {}
N 460 320 460 500 {}
C {stage03_cap.sym} 600 500 1 0 {name=CIF value=\{CI\} m=1}
N 630 500 740 500 {}
C {if_booster.sym} 800 500 0 0 {name=XBOOST1 }
N 860 500 1070 500 {}
C {devices/lab_pin.sym} 920 500 0 0 {name=l9 lab=boost1}
N 680 500 680 320 {}
N 680 320 770 320 {}
C {devices/lab_pin.sym} 800 360 0 0 {name=bulk_s3_2 lab=VGND}
C {stage03_res.sym} 800 320 1 0 {name=RBOOST1 value=\{RG\} m=1}
N 830 320 960 320 {}
N 960 320 960 500 {}
C {stage03_cap.sym} 1100 500 1 0 {name=CGAIN value=\{CI\} m=1}
N 1130 500 1170 500 {}
C {devices/lab_pin.sym} 1200 540 0 0 {name=bulk_s3_3 lab=VGND}
C {stage03_res.sym} 1200 500 1 0 {name=RGAIN value=\{RGAIN\} m=1}
N 1230 500 1340 500 {}
C {if_booster.sym} 1400 500 0 0 {name=XBOOST2 }
N 1460 500 2170 500 {}
C {devices/lab_pin.sym} 1540 500 0 0 {name=l10 lab=det_in}
N 1280 500 1280 320 {}
N 1280 320 1370 320 {}
C {devices/lab_pin.sym} 1400 360 0 0 {name=bulk_s3_4 lab=VGND}
C {stage03_res.sym} 1400 320 1 0 {name=RBOOST2 value=\{RGBACK\} m=1}
N 1430 320 1560 320 {}
N 1560 320 1560 500 {}
C {devices/lab_pin.sym} 300 440 0 0 {name=l11 lab=VDD}
C {devices/lab_pin.sym} 300 560 0 0 {name=l12 lab=VGND}
C {devices/lab_pin.sym} 800 440 0 0 {name=l13 lab=VDD}
C {devices/lab_pin.sym} 800 560 0 0 {name=l14 lab=VGND}
C {devices/lab_pin.sym} 1400 440 0 0 {name=l15 lab=VDD}
C {devices/lab_pin.sym} 1400 560 0 0 {name=l16 lab=VGND}
N 1600 500 1600 800 {}
N 1600 800 1710 800 {}
C {carrier_limiter_s3.sym} 1810 800 0 0 {name=XLIMIT}
N 1910 800 2080 800 {}
N 2080 800 2080 580 {}
N 2080 580 2170 580 {}
C {devices/noconn.sym} 1910 835 0 0 {name=nc_first}
C {product_detector_s3b.sym} 2300 540 0 0 {name=XDET}
N 2430 540 2570 540 {}
C {devices/opin.sym} 2570 540 0 0 {name=audio_out lab=AUDIO}
C {devices/lab_pin.sym} 1810 730 0 0 {name=lim_vdd lab=VDD}
C {devices/lab_pin.sym} 1810 870 0 0 {name=lim_gnd lab=VGND}
C {devices/lab_pin.sym} 2080 800 0 0 {name=carrier lab=limited}
C {devices/lab_pin.sym} 2300 420 0 0 {name=det_vdd lab=VDD}
C {devices/lab_pin.sym} 2300 660 0 0 {name=det_gnd lab=VGND}
T {The first limiter output is driven but intentionally unused.
The restored output alone controls the detector; no extra package pin.} 1540 1000 0 0 .26 .26 {}
