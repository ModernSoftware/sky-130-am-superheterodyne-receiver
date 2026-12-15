v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {Stage 05E   |   Testing the AGC bias and feedback range at 455 kHz} 80 -285 0 0 0.53 0.53 {}
T {Drive IF_OUT directly. Follow the return wire from isolated to XAGC, then open XAGC to see the detector and variable feedback.
This fixture omits the front end, tuned nodes, limiter and product detector. Use the receiver board for audio.} 80 -185 0 0 0.31 0.31 {}
C {devices/vsource.sym} 180 20 0 0 {name=VSUPPLY value=\{VDDVAL\} hide_texts=true}
C {devices/lab_pin.sym} 180 -10 0 0 {name=l201 lab=VDD}
C {devices/gnd.sym} 180 50 0 0 {name=g202 lab=0}
C {devices/bsource.sym} 370 620 0 0 {name=BIF VAR=V FUNC="0.65+v(amp)*(1+MODDEPTH*cos(2*pi*1000*time))*sin(2*pi*F0*time)" hide_texts=true}
N 370 590 370 500 {}
N 370 500 570 500 {}
C {devices/lab_pin.sym} 370 500 0 0 {name=l203 lab=if_out}
T {455 kHz source} 85 596 0 0 0.31 0.31 {}
C {devices/gnd.sym} 370 650 0 0 {name=g204 lab=0}
C {stage03_cap.sym} 600 500 1 0 {name=CIF value=\{CI\} m=1}
N 630 500 740 500 {}
C {if_boost_s3d.sym} 800 500 0 0 {name=XBOOST1 }
N 860 500 1070 500 {}
C {devices/lab_wire.sym} 1000 500 0 0 {name=l9 lab=boost1}
N 680 500 680 240 {}
N 680 240 770 240 {}
C {devices/lab_pin.sym} 800 280 0 0 {name=bulk_s3_2 lab=0}
C {stage03_res.sym} 800 240 1 0 {name=RBOOST1 value=\{RG\} m=1}
N 830 240 960 240 {}
N 960 240 960 500 {}
C {stage03_cap.sym} 1100 500 1 0 {name=CGAIN value=\{CI\} m=1}
N 1130 500 1170 500 {}
C {devices/lab_pin.sym} 1200 540 0 0 {name=bulk_s3_3 lab=0}
C {stage03_res.sym} 1200 500 1 0 {name=RGAIN value=\{RGAIN\} m=1}
N 1230 500 1340 500 {}
C {if_boost_s3d.sym} 1400 500 0 0 {name=XBOOST2 }
N 1460 500 1710 500 {}
C {devices/lab_wire.sym} 1590 500 0 0 {name=l10 lab=det_in}
N 1280 500 1280 240 {}
N 1280 240 1370 240 {}
C {devices/lab_pin.sym} 1400 280 0 0 {name=bulk_s3_4 lab=0}
C {stage03_res.sym} 1400 240 1 0 {name=RBOOST2 value=\{RGBACK\} m=1}
N 1430 240 1560 240 {}
N 1560 240 1560 500 {}
C {devices/lab_pin.sym} 800 440 0 0 {name=l13 lab=VDD}
C {devices/lab_pin.sym} 800 560 0 0 {name=l14 lab=0}
C {devices/lab_pin.sym} 1400 440 0 0 {name=l15 lab=VDD}
C {devices/lab_pin.sym} 1400 560 0 0 {name=l16 lab=0}
C {devices/lab_pin.sym} 1740 460 0 0 {name=bulk_s3_5 lab=0}
C {stage03_res.sym} 1740 500 3 0 {name=RISIN value=\{RISO\} m=1}
N 1770 500 1840 500 {}
C {if_isolate_s3d.sym} 1900 500 0 0 {name=XISOBUF }
N 1960 500 2260 500 {}
C {devices/lab_wire.sym} 2220 500 0 0 {name=l17 lab=isolated}
N 1800 500 1800 240 {}
N 1800 240 1870 240 {}
C {devices/lab_pin.sym} 1900 280 0 0 {name=bulk_s3_6 lab=0}
C {stage03_res.sym} 1900 240 1 0 {name=RISFB value=\{RISO\} m=1}
N 1930 240 2020 240 {}
N 2020 240 2020 500 {}
C {devices/lab_pin.sym} 1900 440 0 0 {name=l18 lab=VDD}
C {devices/lab_pin.sym} 1900 560 0 0 {name=l19 lab=0}
C {if_bias_s3d.sym} 1000 0 0 0 {name=XBIAS}
C {devices/lab_pin.sym} 1000 -70 0 0 {name=bv lab=VDD}
C {devices/lab_pin.sym} 1000 70 0 0 {name=bg lab=0}
N 840 440 870 440 {}
C {devices/lab_pin.sym} 870 440 0 1 {name=ibp2 lab=bp}
N 1440 440 1470 440 {}
C {devices/lab_pin.sym} 1470 440 0 1 {name=ibp3 lab=bp}
N 1940 440 1970 440 {}
C {devices/lab_pin.sym} 1970 440 0 1 {name=ibp4 lab=bp}
C {agc_s5e.sym} 810 820 0 0 {name=XAGC }
N 650 500 650 820 {}
N 650 820 690 820 {}
N 930 820 1010 820 {}
N 1010 820 1010 500 {}
N 810 920 810 1160 {}
N 810 1160 2260 1160 {}
N 2260 1160 2260 500 {}
C {devices/lab_pin.sym} 740 720 0 0 {name=l101 lab=bp}
C {devices/lab_pin.sym} 880 720 0 1 {name=l102 lab=VDD}
C {devices/lab_pin.sym} 880 920 0 1 {name=l103 lab=0}
N 1090 0 1190 0 {}
C {devices/lab_pin.sym} 1190 0 0 1 {name=l205 lab=bp}
T {Gain control senses IF amplitude before detection.} 1130 1080 0 0 0.32 0.32 {}
C {devices/code_shown.sym} 60 920 0 0 {name=SETUP only_toplevel=false value=".include stage05e_step_params.inc
.include stage05e_step_models.inc
.temp \{TEMP_C\}
.include stage05e_step_control.inc"}
