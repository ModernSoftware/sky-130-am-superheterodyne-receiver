v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {IC1: all six analog pad/switch RC models + the RF/oscillator/mixer/IF/audio core} 30 -330 0 0 0.42 0.42 {}
T {The RC paths model the TinyTapeout connection; they are not six extra RC networks to fabricate.
Descend into XCORE for the silicon circuit, then into gain/detector blocks for transistor wiring.} 30 -270 0 0 0.27 0.27 {}
C {receiver_stage05d_core.sym} 850 0 0 0 {name=XCORE }
C {devices/iopin.sym} 60 0 0 0 {name=p1 lab=io_a0}
N 60 0 240 0 {}
C {tt_analog_path.sym} 300 0 0 0 {name=XP0 }
N 360 0 630 0 {}
C {devices/lab_pin.sym} 500 0 0 0 {name=l2 lab=rf_in}
C {devices/lab_pin.sym} 300 60 0 0 {name=l3 lab=VGND}
C {devices/iopin.sym} 60 160 0 0 {name=p4 lab=io_a1}
N 60 160 240 160 {}
C {tt_analog_path.sym} 300 160 0 0 {name=XP1 }
N 360 160 630 160 {}
C {devices/lab_pin.sym} 500 160 0 0 {name=l5 lab=tank}
C {devices/lab_pin.sym} 300 220 0 0 {name=l6 lab=VGND}
C {devices/iopin.sym} 60 320 0 0 {name=p7 lab=io_a2}
N 60 320 240 320 {}
C {tt_analog_path.sym} 300 320 0 0 {name=XP2 }
N 360 320 630 320 {}
C {devices/lab_pin.sym} 500 320 0 0 {name=l8 lab=audio_core}
C {devices/lab_pin.sym} 300 380 0 0 {name=l9 lab=VGND}
C {devices/iopin.sym} 60 480 0 0 {name=p10 lab=io_a3}
N 60 480 240 480 {}
C {tt_analog_path.sym} 300 480 0 0 {name=XP3 }
N 360 480 630 480 {}
C {devices/lab_pin.sym} 500 480 0 0 {name=l11 lab=if_drive}
C {devices/lab_pin.sym} 300 540 0 0 {name=l12 lab=VGND}
C {devices/iopin.sym} 60 640 0 0 {name=p13 lab=io_a4}
N 60 640 240 640 {}
C {tt_analog_path.sym} 300 640 0 0 {name=XP4 }
N 360 640 630 640 {}
C {devices/lab_pin.sym} 500 640 0 0 {name=l14 lab=if_return}
C {devices/lab_pin.sym} 300 700 0 0 {name=l15 lab=VGND}
C {devices/iopin.sym} 60 800 0 0 {name=p16 lab=io_a5}
N 60 800 240 800 {}
C {tt_analog_path.sym} 300 800 0 0 {name=XP5 }
N 360 800 630 800 {}
C {devices/lab_pin.sym} 500 800 0 0 {name=l17 lab=if_out}
C {devices/lab_pin.sym} 300 860 0 0 {name=l18 lab=VGND}
C {devices/iopin.sym} 1100 -140 0 0 {name=p19 lab=VDD}
N 850 -140 1100 -140 {}
C {devices/iopin.sym} 1100 940 0 0 {name=p20 lab=VGND}
N 850 940 1100 940 {}
