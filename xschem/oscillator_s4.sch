v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {Self-biased CMOS oscillator and mixer drive} 30 -340 0 0 0.42 0.42 {}
T {CIN blocks the tank DC level. RBIAS biases the first inverter at its switching point.
Two inversions return current through RFB. The output RC softens the mixer clock edges.} 30 -280 0 0 0.26 0.26 {}
C {devices/iopin.sym} 30 0 0 0 {name=p1 lab=TANK}
N 30 0 170 0 {}
C {stage03_cap.sym} 200 0 1 0 {name=CIN value=\{COSC\}}
N 230 0 350 0 {}
C {devices/lab_pin.sym} 270 0 0 0 {name=l2 lab=gate}
C {lo_buffer.sym} 410 0 0 0 {name=X1 }
C {devices/lab_pin.sym} 410 -60 0 1 {name=l3 lab=VDD}
C {devices/lab_pin.sym} 410 60 0 1 {name=l4 lab=VGND}
C {lo_buffer.sym} 680 0 0 0 {name=X2 }
C {devices/lab_pin.sym} 680 -60 0 1 {name=l5 lab=VDD}
C {devices/lab_pin.sym} 680 60 0 1 {name=l6 lab=VGND}
N 470 0 620 0 {}
C {devices/lab_pin.sym} 550 0 0 1 {name=linv lab=inv}
N 290 0 290 -180 {}
N 290 -180 380 -180 {}
C {stage03_res.sym} 410 -180 1 0 {name=RBIAS value=\{RSELF\}}
N 410 -140 410 -110 {}
C {devices/lab_pin.sym} 410 -110 0 1 {name=l7 lab=VGND}
N 440 -180 550 -180 {}
N 550 -180 550 0 {}
N 740 0 910 0 {}
C {devices/lab_pin.sym} 820 0 0 0 {name=l8 lab=drive}
N 90 0 90 200 {}
N 90 200 460 200 {}
C {stage03_res.sym} 490 200 1 0 {name=RFB value=\{RINJECT\}}
N 490 240 490 270 {}
C {devices/lab_pin.sym} 490 270 0 1 {name=l9 lab=VGND}
N 520 200 820 200 {}
N 820 200 820 0 {}
C {stage03_res.sym} 940 0 1 0 {name=RISO value=\{REDGE\}}
N 940 40 940 70 {}
C {devices/lab_pin.sym} 940 70 0 1 {name=l10 lab=VGND}
N 970 0 1150 0 {}
C {devices/opin.sym} 1150 0 0 0 {name=p11 lab=LO}
N 1050 0 1050 100 {}
C {stage03_cap.sym} 1050 130 0 0 {name=CEDGE value=\{CEDGE\}}
N 1050 160 1050 200 {}
C {devices/iopin.sym} 1050 200 0 0 {name=p12 lab=VGND}
C {devices/iopin.sym} 680 -160 0 0 {name=p13 lab=VDD}
N 680 -160 680 -60 {}
