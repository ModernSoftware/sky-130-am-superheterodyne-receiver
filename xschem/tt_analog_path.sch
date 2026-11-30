v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {ASSUMED linear pi-model, not a characterized pad or switch.
RPAD series resistance; CPAD split equally between both ends.} 20 -200 0 0 0.3 0.3 {}
N 80 -60 170 -60 {lab=PAD}
N 230 -60 320 -60 {lab=CORE}
N 120 -60 120 0 {lab=PAD}
N 280 -60 280 0 {lab=CORE}
N 120 60 120 100 {lab=VGND}
N 280 60 280 100 {lab=VGND}
N 120 100 280 100 {lab=VGND}
C {devices/res.sym} 200 -60 1 0 {name=RPATH value=\{RPAD\} m=1}
C {devices/capa.sym} 120 30 0 0 {name=CP value=\{CPAD/2\} m=1}
C {devices/capa.sym} 280 30 0 0 {name=CC value=\{CPAD/2\} m=1}
C {devices/iopin.sym} 80 -60 0 0 {name=p1 lab=PAD}
C {devices/iopin.sym} 320 -60 0 0 {name=p2 lab=CORE}
C {devices/iopin.sym} 200 100 0 0 {name=p3 lab=VGND}
