v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {Stage 05D IF with AGC, three external transformer nodes, linear IF gain, carrier-derived product detector} 20 -300 0 0 0.4 0.4 {}
C {devices/ipin.sym} 20 0 0 0 {name=p1 lab=RF_TEST}
N 20 0 70 0 {}
C {stage03_cap.sym} 100 0 1 0 {name=CIN value=\{CINT\} m=1}
N 130 0 240 0 {}
C {if_drive_s3d.sym} 300 0 0 0 {name=XGAIN1 }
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
C {if_pin_s3d.sym} 300 500 0 0 {name=XGAIN2 }
N 360 500 570 500 {}
C {devices/iopin.sym} 460 500 0 0 {name=p8 lab=IF_OUT}
N 180 500 180 240 {}
N 180 240 270 240 {}
C {devices/lab_pin.sym} 300 280 0 0 {name=bulk_s3_1 lab=VGND}
C {stage03_res.sym} 300 240 1 0 {name=RFB2 value=\{RFEED\} m=1}
N 330 240 460 240 {}
N 460 240 460 500 {}
C {stage03_cap.sym} 600 500 1 0 {name=CIF value=\{CI\} m=1}
N 630 500 740 500 {}
C {if_boost_s3d.sym} 800 500 0 0 {name=XBOOST1 }
N 860 500 1070 500 {}
C {devices/lab_wire.sym} 1000 500 0 0 {name=l9 lab=boost1}
N 680 500 680 240 {}
N 680 240 770 240 {}
C {devices/lab_pin.sym} 800 280 0 0 {name=bulk_s3_2 lab=VGND}
C {stage03_res.sym} 800 240 1 0 {name=RBOOST1 value=\{RG\} m=1}
N 830 240 960 240 {}
N 960 240 960 500 {}
C {stage03_cap.sym} 1100 500 1 0 {name=CGAIN value=\{CI\} m=1}
N 1130 500 1170 500 {}
C {devices/lab_pin.sym} 1200 540 0 0 {name=bulk_s3_3 lab=VGND}
C {stage03_res.sym} 1200 500 1 0 {name=RGAIN value=\{RGAIN\} m=1}
N 1230 500 1340 500 {}
C {if_boost_s3d.sym} 1400 500 0 0 {name=XBOOST2 }
N 1460 500 1710 500 {}
C {devices/lab_wire.sym} 1590 500 0 0 {name=l10 lab=det_in}
N 1280 500 1280 240 {}
N 1280 240 1370 240 {}
C {devices/lab_pin.sym} 1400 280 0 0 {name=bulk_s3_4 lab=VGND}
C {stage03_res.sym} 1400 240 1 0 {name=RBOOST2 value=\{RGBACK\} m=1}
N 1430 240 1560 240 {}
N 1560 240 1560 500 {}
C {devices/lab_pin.sym} 300 440 0 0 {name=l11 lab=VDD}
C {devices/lab_pin.sym} 300 560 0 0 {name=l12 lab=VGND}
C {devices/lab_pin.sym} 800 440 0 0 {name=l13 lab=VDD}
C {devices/lab_pin.sym} 800 560 0 0 {name=l14 lab=VGND}
C {devices/lab_pin.sym} 1400 440 0 0 {name=l15 lab=VDD}
C {devices/lab_pin.sym} 1400 560 0 0 {name=l16 lab=VGND}
C {devices/lab_pin.sym} 1740 460 0 0 {name=bulk_s3_5 lab=VGND}
C {stage03_res.sym} 1740 500 3 0 {name=RISIN value=\{RISO\} m=1}
N 1770 500 1840 500 {}
C {if_isolate_s3d.sym} 1900 500 0 0 {name=XISOBUF }
N 1960 500 2670 500 {}
C {devices/lab_wire.sym} 2220 500 0 0 {name=l17 lab=isolated}
N 1800 500 1800 240 {}
N 1800 240 1870 240 {}
C {devices/lab_pin.sym} 1900 280 0 0 {name=bulk_s3_6 lab=VGND}
C {stage03_res.sym} 1900 240 1 0 {name=RISFB value=\{RISO\} m=1}
N 1930 240 2020 240 {}
N 2020 240 2020 500 {}
C {devices/lab_pin.sym} 1900 440 0 0 {name=l18 lab=VDD}
C {devices/lab_pin.sym} 1900 560 0 0 {name=l19 lab=VGND}
N 1600 500 1600 800 {}
N 1600 800 1710 800 {}
C {carrier_limiter_s3.sym} 1810 800 0 0 {name=XLIMIT }
N 1910 800 2480 800 {}
N 2480 800 2480 580 {}
N 2480 580 2670 580 {}
C {product_detector_s3b.sym} 2800 540 0 0 {name=XDET }
N 2930 540 3070 540 {}
C {devices/opin.sym} 3070 540 0 0 {name=p20 lab=AUDIO}
C {devices/lab_pin.sym} 1810 730 0 0 {name=l21 lab=VDD}
C {devices/lab_pin.sym} 1810 870 0 0 {name=l22 lab=VGND}
C {devices/lab_wire.sym} 2480 800 0 0 {name=l23 lab=limited}
C {devices/lab_pin.sym} 2800 420 0 0 {name=l25 lab=VDD}
C {devices/lab_pin.sym} 2800 660 0 0 {name=l26 lab=VGND}

C {devices/noconn.sym} 1910 835 0 0 {name=nc_first}
T {Linear IF isolation retained. Only the restored carrier controls the detector.
First limiter output intentionally unused; no extra analog pin.} 1540 1000 0 0 .26 .26 {}

C {if_bias_s3d.sym} 1000 0 0 0 {name=XBIAS}
C {devices/lab_pin.sym} 1000 -70 0 0 {name=bv lab=VDD}
C {devices/lab_pin.sym} 1000 70 0 0 {name=bg lab=VGND}
N 1090 0 1190 0 {}
C {devices/lab_pin.sym} 1190 0 0 1 {name=bp lab=bp}
N 340 -60 370 -60 {}
C {devices/lab_pin.sym} 370 -60 0 1 {name=ibp0 lab=bp}
N 340 440 370 440 {}
C {devices/lab_pin.sym} 370 440 0 1 {name=ibp1 lab=bp}
N 840 440 870 440 {}
C {devices/lab_pin.sym} 870 440 0 1 {name=ibp2 lab=bp}
N 1440 440 1470 440 {}
C {devices/lab_pin.sym} 1470 440 0 1 {name=ibp3 lab=bp}
N 1940 440 1970 440 {}
C {devices/lab_pin.sym} 1970 440 0 1 {name=ibp4 lab=bp}
T {Shared current bias replaces inverter overlap-current bias.
The three tuned-node interfaces remain high impedance.} 850 130 0 0 .28 .28 {}
C {agc_s5d.sym} 810 820 0 0 {name=XAGC }
N 650 500 650 820 {}
N 650 820 690 820 {}
N 930 820 1010 820 {}
N 1010 820 1010 500 {}
N 810 920 810 1160 {}
N 810 1160 2260 1160 {}
N 2260 1160 2260 500 {}
C {devices/lab_pin.sym} 740 720 0 0 {name=l101 lab=bp}
C {devices/lab_pin.sym} 880 720 0 1 {name=l102 lab=VDD}
C {devices/lab_pin.sym} 880 920 0 1 {name=l103 lab=VGND}
T {Sense the isolated IF before detection. Shunt the first feedback resistor as level rises.} 1030 1090 0 0 0.27 0.27 {}
