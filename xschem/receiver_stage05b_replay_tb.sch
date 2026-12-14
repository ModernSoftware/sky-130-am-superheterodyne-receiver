v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {Stages 05B / 05C   /   Replay the measured audio pad} 0 -290 0 0 .51 .51 {}
T {Fast filter bench    |    Open XLP to inspect both Sallen-Key sections and the follower models.
BREPLAY reconstructs the pad bias and 40 complex audio bins from a saved switched run.
The source holds the pad voltage fixed. Use the full receiver for loading, startup and RF changes.} 0 -200 0 0 .28 .28 {}
C {devices/bsource.sym} 80 100 0 0 {name=BREPLAY VAR=V FUNC="af_replay(time)" hide_texts=true}
T {BREPLAY} -28 94 0 0 .24 .24 {}
N 80 70 80 0 {}
N 80 0 290 0 {}
C {devices/lab_pin.sym} 170 0 0 0 {name=l1 lab=audio}
N 80 130 80 180 {}
C {devices/gnd.sym} 80 180 0 0 {name=g1 lab=0}
C {audio_lpf_s5b.sym} 420 0 0 0 {name=XLP}
C {devices/gnd.sym} 420 80 0 0 {name=g2 lab=0}
N 550 0 960 0 {}
C {devices/lab_pin.sym} 960 0 0 1 {name=l2 lab=filtered}
N 650 0 650 70 {}
C {devices/res.sym} 650 100 0 0 {name=RLOAD value=\{AUDIOLOAD\} m=1}
N 650 130 650 180 {}
C {devices/gnd.sym} 650 180 0 0 {name=g3 lab=0}
N 840 0 840 70 {}
C {devices/capa.sym} 840 100 0 0 {name=CLINE value=\{CLINE\} m=1}
N 840 130 840 180 {}
C {devices/gnd.sym} 840 180 0 0 {name=g4 lab=0}
C {devices/code_shown.sym} 0 300 0 0 {name=REPLAY only_toplevel=false value=".include stage05b_replay.inc"}
T {python scripts/replay_stage05b.py --stage 05c --scene plus9 --prepare-only   (or use --stage 05b)
Simulate in Xschem to compare both traces and spectra over the final 2 ms.} 0 390 0 0 .28 .28 {}
