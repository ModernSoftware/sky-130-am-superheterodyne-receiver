v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {Stage 03d silicon: RF mixer -> IF gain -> product detector -> buffered audio} 30 -300 0 0 0.42 0.42 {}
T {The controlled LO enters at LO_IN for this experiment. No physical oscillator, AGC or RF preselector is implemented here.} 30 -240 0 0 0.27 0.27 {}
C {devices/ipin.sym} 50 -40 0 0 {name=p1 lab=RF_IN}
N 50 -40 210 -40 {}
C {devices/ipin.sym} 50 60 0 0 {name=p2 lab=LO_IN}
N 50 60 210 60 {}
C {rf_mixer_s3b.sym} 350 0 0 0 {name=XMIX }
C {devices/lab_pin.sym} 350 -130 0 0 {name=l3 lab=VDD}
C {devices/lab_pin.sym} 350 130 0 0 {name=l4 lab=VGND}
N 490 0 730 0 {}
C {devices/lab_pin.sym} 590 0 0 0 {name=l5 lab=mix_out}
C {receiver_if_s3d.sym} 950 0 0 0 {name=XIF }
N 730 160 670 160 {}
C {devices/lab_pin.sym} 670 160 0 0 {name=l6 lab=VGND}
N 730 320 520 320 {}
C {devices/opin.sym} 520 320 0 0 {name=p7 lab=AUDIO}
N 730 480 520 480 {}
C {devices/opin.sym} 520 480 0 0 {name=p8 lab=IF_DRIVE}
N 730 640 520 640 {}
C {devices/ipin.sym} 520 640 0 0 {name=p9 lab=IF_RETURN}
N 730 800 520 800 {}
C {devices/iopin.sym} 520 800 0 0 {name=p10 lab=IF_OUT}
C {devices/iopin.sym} 1260 -140 0 0 {name=p11 lab=VDD}
N 950 -140 1260 -140 {}
C {devices/iopin.sym} 1260 940 0 0 {name=p12 lab=VGND}
N 950 940 1260 940 {}
