v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {Carrier-only branch: self-biased limiter, then restoring inverter} 30 -240 0 0 0.4 0.4 {}
C {devices/ipin.sym} 20 0 0 0 {name=p1 lab=IN}
N 20 0 70 0 {}
C {stage03_cap.sym} 100 0 1 0 {name=CLIM value=\{CLIM\} m=1}
N 130 0 240 0 {}
C {lo_buffer.sym} 300 0 0 0 {name=XL1 }
N 360 0 540 0 {}
C {lo_buffer.sym} 600 0 0 0 {name=XL2 }
N 660 0 800 0 {}
C {devices/opin.sym} 800 0 0 0 {name=p2 lab=OUT}
N 420 0 420 100 {}
N 420 100 800 100 {}
C {devices/opin.sym} 800 100 0 0 {name=p3 lab=FIRST}
N 180 0 180 -150 {}
N 180 -150 270 -150 {}
C {devices/lab_pin.sym} 300 -110 0 0 {name=bulk_s3_0 lab=VGND}
C {stage03_res.sym} 300 -150 1 0 {name=RFB value=\{RLIM\} m=1}
N 330 -150 420 -150 {}
N 420 -150 420 0 {}
C {devices/iopin.sym} 300 -60 0 0 {name=p4 lab=VDD}
C {devices/lab_pin.sym} 600 -60 0 0 {name=l5 lab=VDD}
C {devices/iopin.sym} 300 60 0 0 {name=p6 lab=VGND}
C {devices/lab_pin.sym} 600 60 0 0 {name=l7 lab=VGND}
T {The AM amplitude follows a separate path to the product detector.
Limiting here does not replace the linear IF signal path.} 30 150 0 0 0.28 0.28 {}
