v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {Stage 05E   |   LC oscillator, RF mixer and gain-controlled IF chain} 30 -300 0 0 0.42 0.42 {}
T {The oscillator drives both existing mixer clock buffers through the LO input.} 30 -240 0 0 0.27 0.27 {}
C {devices/ipin.sym} 50 -40 0 0 {name=p1 lab=RF_IN}
N 50 -40 210 -40 {}
C {devices/iopin.sym} -370 60 0 0 {name=p2 lab=TANK}
N -370 60 -240 60 {}
C {oscillator_s4.sym} -120 60 0 0 {name=XOSC}
C {devices/lab_pin.sym} -120 -20 0 0 {name=ov lab=VDD}
C {devices/lab_pin.sym} -120 140 0 0 {name=og lab=VGND}
N 0 60 210 60 {}
C {devices/lab_pin.sym} 100 60 0 0 {name=ol lab=lo_drive}
C {rf_mixer_s3b.sym} 350 0 0 0 {name=XMIX }
C {devices/lab_pin.sym} 350 -130 0 0 {name=l3 lab=VDD}
C {devices/lab_pin.sym} 350 130 0 0 {name=l4 lab=VGND}
N 490 0 730 0 {}
C {devices/lab_pin.sym} 590 0 0 0 {name=l5 lab=mix_out}
C {receiver_if_s5e.sym} 950 0 0 0 {name=XIF }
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
