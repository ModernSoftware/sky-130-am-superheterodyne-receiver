v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {Quasi-synchronous AM detector: single carrier control × linear IF, then audio low-pass and buffer} 20 -340 0 0 0.4 0.4 {}
C {if_product_s3.sym} 250 0 0 0 {name=XPRODUCT }
C {devices/ipin.sym} 20 -40 0 0 {name=p1 lab=SIG}
N 20 -40 110 -40 {}
C {devices/ipin.sym} 20 90 0 0 {name=p2 lab=CARRIER}
N 20 90 110 90 {}
C {devices/lab_pin.sym} 20 50 0 0 {name=static_a lab=VDD}
N 20 50 110 50 {}
C {devices/iopin.sym} 250 -130 0 0 {name=p4 lab=VDD}
C {devices/iopin.sym} 250 150 0 0 {name=p5 lab=VGND}
N 390 0 470 0 {}
C {devices/lab_pin.sym} 420 0 0 0 {name=l6 lab=raw}
C {devices/lab_pin.sym} 500 40 0 0 {name=bulk_s3_0 lab=VGND}
C {stage03_res.sym} 500 0 1 0 {name=RLP1 value=\{RDLP\} m=1}
N 530 0 750 0 {}
C {devices/lab_pin.sym} 780 40 0 0 {name=bulk_s3_1 lab=VGND}
C {stage03_res.sym} 780 0 1 0 {name=RLP2 value=\{RDLP\} m=1}
N 810 0 1080 0 {}
C {stage03_cap.sym} 620 130 0 0 {name=CLP1 value=\{CDLP\} m=1}
N 620 0 620 100 {}
N 620 160 620 280 {}
C {devices/lab_pin.sym} 620 0 0 0 {name=l7 lab=lp1}
C {stage03_cap.sym} 880 130 0 0 {name=CLP2 value=\{CDLP\} m=1}
N 880 0 880 100 {}
N 880 160 880 280 {}
C {devices/lab_pin.sym} 880 0 0 0 {name=l8 lab=lp2}
N 620 280 1000 280 {}
C {devices/lab_pin.sym} 620 280 0 0 {name=l9 lab=VGND}
C {devices/lab_pin.sym} 1040 130 0 0 {name=bulk_s3_2 lab=VGND}
C {stage03_res.sym} 1000 130 0 0 {name=RSHUNT value=\{2*RDLP\} m=1}
N 1000 0 1000 100 {}
N 1000 160 1000 280 {}
C {audio_buffer_s3.sym} 1200 40 0 0 {name=XBUF }
C {devices/lab_pin.sym} 1200 -60 0 0 {name=l10 lab=VDD}
C {devices/lab_pin.sym} 1200 140 0 0 {name=l11 lab=VGND}
N 1320 40 1480 40 {}
C {devices/opin.sym} 1480 40 0 0 {name=p12 lab=AUDIO}
N 1080 80 1100 80 {}
N 1100 80 1100 340 {}
N 1100 340 1380 340 {}
N 1380 340 1380 40 {}

T {A = VDD reference; B = restored carrier.
The weak analog first limiter output does not drive the switch quad.} 20 -250 0 0 .27 .27 {}
