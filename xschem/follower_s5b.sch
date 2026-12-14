v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {Board follower    /    linear model for small signals} 0 -210 0 0 .46 .46 {}
T {The differential input drives one dominant pole. Feedback senses VO after ROUT.
AOL = 100,000     GBW = 3 MHz     ROUT = 50 ohms     CINAMP = 4 pF
The board amplifier must support the audio bias. Supply limits, noise and slew are outside this model.} 0 -140 0 0 .28 .28 {}
C {devices/ipin.sym} 0 100 0 0 {name=p1 lab=VIN}
C {devices/opin.sym} 1060 0 0 0 {name=p2 lab=VO}
C {devices/iopin.sym} 0 260 0 0 {name=p3 lab=VGND}
N 0 100 220 100 {}
N 80 100 80 160 {}
C {devices/capa.sym} 80 190 0 0 {name=CIN value=\{CINAMP\} m=1}
N 80 220 80 260 {}
C {devices/vccs.sym} 260 80 0 0 {name=GERR value=\{AOL/1e6\}}
N 220 60 190 60 {}
N 190 60 190 -40 {}
N 190 -40 1020 -40 {}
N 1020 -40 1020 0 {}
N 260 110 260 260 {}
N 260 50 260 0 {}
N 260 0 760 0 {}
C {devices/lab_pin.sym} 420 0 0 0 {name=lp lab=pole}
N 420 0 420 110 {}
C {devices/res.sym} 420 140 0 0 {name=RP value=1meg m=1}
N 420 170 420 260 {}
N 540 0 540 110 {}
C {devices/capa.sym} 540 140 0 0 {name=CP value=\{AOL/(6.283185307179586*GBW*1e6)\} m=1 hide_texts=true}
T {CP} 565 116 0 0 .22 .22 {}
T {AOL / (2 pi GBW RP)} 565 150 0 0 .2 .2 {}
N 540 170 540 260 {}
N 760 0 760 60 {}
C {devices/vcvs.sym} 800 80 0 0 {name=EBUF value=1}
N 760 100 760 260 {}
N 800 110 800 260 {}
N 0 260 800 260 {}
N 800 50 800 0 {}
N 800 0 890 0 {}
C {devices/res.sym} 920 0 1 0 {name=RO value=\{ROUT\} m=1}
N 950 0 1060 0 {}
