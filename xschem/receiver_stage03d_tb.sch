v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {RF -> MOS mixer -> 455 kHz IF -> audio; controlled LO testbench} 30 -300 0 0 0.43 0.43 {}
T {Stage 03d: RF input at io_a0; controlled LO at io_a1. The actual oscillator and antenna preselector are future stages.
io_a2 = DC-biased audio; io_a3/4 = IF drive/return; io_a5 = tuned load. All silicon is inside IC1.} 30 -240 0 0 0.28 0.28 {}
C {receiver_stage03d_chip.sym} 800 0 0 0 {name=IC1 }
C {devices/vsource.sym} 50 0 0 0 {name=VSUPPLY value=\{VDDVAL\} m=1}
N 50 -30 50 -100 {}
N 50 -100 120 -100 {}
N 50 30 50 100 {}
N 50 100 120 100 {}
C {devices/gnd.sym} 50 100 0 0 {name=g1 lab=0}
C {devices/bsource.sym} 80 500 0 0 {name=BSTIM VAR=V FUNC="amwave(A_LOW,M_LOW,FC_LOW,FM_LOW,time)+amwave(A_WANTED,M_WANTED,FC_WANTED,FM_WANTED,time)+amwave(A_HIGH,M_HIGH,FC_HIGH,FM_HIGH,time)" hide_texts=true}
N 80 470 80 350 {}
N 80 350 220 350 {}
C {devices/res.sym} 250 350 1 0 {name=RSRC value=\{RSOURCE\} m=1}
N 280 350 310 350 {}
C {devices/capa.sym} 340 350 1 0 {name=CRFEXT value=\{CRFEXT\} m=1}
N 370 350 400 350 {}
N 400 350 400 260 {}
C {devices/lab_pin.sym} 80 350 0 0 {name=l2 lab=src}
C {devices/lab_pin.sym} 400 310 0 0 {name=l3 lab=rf_in}
N 80 530 80 570 {}
C {devices/gnd.sym} 80 570 0 0 {name=g4 lab=0}
T {RF test source
Zero-mean RF; external AC coupling} 30 610 0 0 0.24 0.24 {}
N 560 260 560 300 {}
C {devices/vsource.sym} 560 330 0 0 {hide_texts=true name=VLO value="PULSE(0 \{VDDVAL*LO_LEVEL\} 0 \{LO_EDGE\} \{LO_EDGE\} \{0.5/FLO-LO_EDGE\} \{1/FLO\})"}
N 560 360 560 410 {}
C {devices/gnd.sym} 560 410 0 0 {name=g5 lab=0}
T {VLO: controlled LO} 450 450 0 0 .24 .24 {}
N 720 260 720 330 {}
C {devices/res.sym} 720 360 0 0 {name=RLOAD value=\{AUDIOLOAD\} m=1}
N 720 390 720 410 {}
C {devices/gnd.sym} 720 410 0 0 {name=g6 lab=0}
C {devices/lab_pin.sym} 720 300 0 0 {name=l7 lab=audio}
N 880 260 880 480 {}
N 880 480 250 480 {}
N 250 480 250 620 {}
C {devices/capa.sym} 250 650 0 0 {name=CB1 value=\{CBLOCK\} m=1}
N 250 680 250 810 {}
N 250 810 510 810 {}
N 1040 260 1040 430 {}
N 1040 430 1570 430 {}
N 1570 430 1570 570 {}
C {devices/capa.sym} 1570 600 0 0 {name=CLINK value=\{CLINKVAL\} m=1}
N 1570 630 1570 750 {}
N 1570 750 1460 750 {}
N 1200 260 1200 350 {}
N 1200 350 1800 350 {}
N 1800 350 1800 420 {}
C {devices/capa.sym} 1800 450 0 0 {name=CB3 value=\{CBLOCK\} m=1}
N 1800 480 1800 560 {}
N 1800 560 1800 750 {}
N 1800 750 1810 750 {}
C {can_42if104.sym} 650 780 0 0 {name=T1 }
C {can_42if106.sym} 1300 780 0 0 {name=T2 }
C {can_42if104.sym} 1950 780 0 0 {name=T3 }
N 510 750 500 750 {}
N 500 750 500 560 {}
N 500 560 795 560 {}
C {devices/capa.sym} 825 560 1 0 {name=CC1 value=\{CCOUP\} m=1}
N 855 560 1150 560 {}
N 1150 560 1150 750 {}
N 1150 750 1160 750 {}
C {devices/lab_pin.sym} 500 560 0 0 {name=l8 lab=tank_a}
C {devices/lab_pin.sym} 1150 560 0 0 {name=l9 lab=tank_b}
C {devices/lab_pin.sym} 1800 560 0 0 {name=l10 lab=tank_load}
N 350 560 550 560 {}
N 350 560 350 620 {}
C {devices/capa.sym} 350 650 0 0 {name=CTA value=\{CTA1\} m=1}
N 350 680 350 700 {}
C {devices/gnd.sym} 350 700 0 0 {name=g11 lab=0}
N 450 560 450 620 {}
C {devices/capa.sym} 450 650 0 0 {name=CSA value=\{CSTRAY\} m=1}
N 450 680 450 700 {}
C {devices/gnd.sym} 450 700 0 0 {name=g12 lab=0}
N 550 560 550 620 {}
C {devices/res.sym} 550 650 0 0 {name=RDA value=\{RDAMP\} m=1}
N 550 680 550 700 {}
C {devices/gnd.sym} 550 700 0 0 {name=g13 lab=0}
N 980 560 1180 560 {}
N 980 560 980 620 {}
C {devices/capa.sym} 980 650 0 0 {name=CTB value=\{CTB1\} m=1}
N 980 680 980 700 {}
C {devices/gnd.sym} 980 700 0 0 {name=g14 lab=0}
N 1080 560 1080 620 {}
C {devices/capa.sym} 1080 650 0 0 {name=CSB value=\{CSTRAY\} m=1}
N 1080 680 1080 700 {}
C {devices/gnd.sym} 1080 700 0 0 {name=g15 lab=0}
N 1180 560 1180 620 {}
C {devices/res.sym} 1180 650 0 0 {name=RDB value=\{RDAMP\} m=1}
N 1180 680 1180 700 {}
C {devices/gnd.sym} 1180 700 0 0 {name=g16 lab=0}
N 1680 560 1880 560 {}
N 1680 560 1680 620 {}
C {devices/capa.sym} 1680 650 0 0 {name=CTL value=\{CTL\} m=1}
N 1680 680 1680 700 {}
C {devices/gnd.sym} 1680 700 0 0 {name=g17 lab=0}
N 1760 560 1760 620 {}
C {devices/capa.sym} 1760 650 0 0 {name=CSL value=\{CSTRAY\} m=1}
N 1760 680 1760 700 {}
C {devices/gnd.sym} 1760 700 0 0 {name=g18 lab=0}
N 1880 560 1880 620 {}
C {devices/res.sym} 1880 650 0 0 {name=RDL value=\{RDL\} m=1}
N 1880 680 1880 700 {}
C {devices/gnd.sym} 1880 700 0 0 {name=g19 lab=0}
N 510 870 510 920 {}
C {devices/gnd.sym} 510 920 0 0 {name=g20 lab=0}
N 810 870 810 920 {}
C {devices/gnd.sym} 810 920 0 0 {name=g21 lab=0}
N 1160 870 1160 920 {}
C {devices/gnd.sym} 1160 920 0 0 {name=g22 lab=0}
N 1460 870 1460 920 {}
C {devices/gnd.sym} 1460 920 0 0 {name=g23 lab=0}
N 1810 870 1810 920 {}
C {devices/gnd.sym} 1810 920 0 0 {name=g24 lab=0}
N 2110 870 2110 920 {}
C {devices/gnd.sym} 2110 920 0 0 {name=g25 lab=0}
C {devices/noconn.sym} 810 750 0 0 {name=nc26 }
C {devices/noconn.sym} 1160 810 0 0 {name=nc27 }
C {devices/noconn.sym} 1810 810 0 0 {name=nc28 }
C {devices/noconn.sym} 2110 750 0 0 {name=nc29 }
T {External Xicon cans + alignment capacitors + coupling/blocking capacitors. Can drawings are electrical symbols, not footprints.
T1/T3 unused secondaries and T2/T3 unused taps are intentional. T3 supplies the final resonant load through io_a5.} 300 1010 0 0 0.27 0.27 {}
C {devices/code_shown.sym} 40 1150 0 0 {name=SETUP only_toplevel=false value=".include stage03d_params.inc
.include stage03d_signals.inc
.include stage03d_models.inc
.temp \{TEMP_C\}
.nodeset v(audio)=.7 v(xic1.audio_core)=.7 v(xic1.xcore.xif.xdet.lp2)=.7 v(xic1.xcore.xif.xdet.lp1)=1.05 v(xic1.xcore.xif.xdet.raw)=1.4"}
C {devices/code_shown.sym} 900 1150 0 0 {name=CONTROL only_toplevel=false value=".include stage03d_control.inc"}
T {Before netlisting/simulation: python scripts/run_stage03d.py --prepare-only
Default GUI control shows RF/mixer/IF spectra, recovered audio, and audio spectrum after a transient.
The Stage 03d scripts run LO selection, RF/image controls, numerical checks and operating-range screens.} 40 1360 0 0 0.28 0.28 {}
