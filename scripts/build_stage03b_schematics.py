"""Author Stage 03b drawings only; preserve the earlier Stage 03 experiment."""
from pathlib import Path
import re,json
from schematic_utils import XD,symbol

def write(name,t,ext='sch'):(XD/(name+'.'+ext)).write_text(t)
def clone(old,new,replacements):
 for ext in ['sch','sym']:
  p=XD/(old+'.'+ext)
  if not p.exists():continue
  t=p.read_text()
  for a,b in replacements:t=t.replace(a,b)
  write(new,t,ext)

# The RF gate receives its DC bias internally; AC coupling is now before the pad.
clone('rf_mixer_s3','rf_mixer_s3b',[])
t=(XD/'rf_mixer_s3b.sch').read_text()
t=re.sub(r'(?m)^C \{stage03_cap.sym\} 300 500 .*\n','N 270 500 330 500 {}\n',t)
t=re.sub(r'(?m)^C .*lab=rf_gate.*\n','',t)
t+='\nT {RF coupling capacitor is external, before io_a0.\nThe existing resistor biases the gate and pad internally.} 30 1100 0 0 .28 .28 {}\n';write('rf_mixer_s3b',t)
# Balanced product cell reused. A is tied to VDD; only B is switched.
t=(XD/'product_detector_s3.sch').read_text().replace('limited carrier × linear IF','single carrier control × linear IF')
t=t.replace('C {devices/ipin.sym} 20 50 0 0 {name=p3 lab=FIRST}', 'C {devices/lab_pin.sym} 20 50 0 0 {name=static_a lab=VDD}')
# Match by label rather than relying on the auto-generated pin number.
t=re.sub(r'C \{devices/ipin.sym\} 20 50 0 0 \{name=\S+ lab=FIRST\}', 'C {devices/lab_pin.sym} 20 50 0 0 {name=static_a lab=VDD}',t)
t+='\nT {A = VDD reference; B = restored carrier.\nThe weak analog first limiter output does not drive the switch quad.} 20 -250 0 0 .27 .27 {}\n';write('product_detector_s3b',t)
symbol('product_detector_s3b',[('SIG',-130,-40,'in'),('CARRIER',-130,40,'in'),('AUDIO',130,0,'out'),('VDD',0,-120,'inout'),('VGND',0,120,'inout')],['B 4 -100 -90 100 90 {}','L 4 -130 -40 -100 -40 {}','L 4 -130 40 -100 40 {}','L 4 100 0 130 0 {}','L 4 0 -120 0 -90 {}','L 4 0 90 0 120 {}','T {@name} -90 -155 0 0 .25 .25 {}','T {IF} -90 -55 0 0 .23 .23 {}','T {Carrier} -90 25 0 0 .23 .23 {}','T {Gated\nproduct\n+ audio} -25 -25 0 0 .24 .24 {}'])
# Remove the isolation amplifier and its feedback resistors, with an explicit wire.
t=(XD/'receiver_if_s3.sch').read_text()
a=t.index('C {devices/lab_pin.sym} 1740 460');t=t[:a]
t=t.replace('N 1460 500 1710 500 {}','N 1460 500 2170 500 {}')
t=t.replace('Stage 03 IF:','Stage 03b IF:').replace('carrier-derived product detector','single-control product detector')
t+='''N 1600 500 1600 800 {}
N 1600 800 1710 800 {}
C {carrier_limiter_s3.sym} 1810 800 0 0 {name=XLIMIT}
N 1910 800 2080 800 {}
N 2080 800 2080 580 {}
N 2080 580 2170 580 {}
C {devices/noconn.sym} 1910 835 0 0 {name=nc_first}
C {product_detector_s3b.sym} 2300 540 0 0 {name=XDET}
N 2430 540 2570 540 {}
C {devices/opin.sym} 2570 540 0 0 {name=audio_out lab=AUDIO}
C {devices/lab_pin.sym} 1810 730 0 0 {name=lim_vdd lab=VDD}
C {devices/lab_pin.sym} 1810 870 0 0 {name=lim_gnd lab=VGND}
C {devices/lab_pin.sym} 2080 800 0 0 {name=carrier lab=limited}
C {devices/lab_pin.sym} 2300 420 0 0 {name=det_vdd lab=VDD}
C {devices/lab_pin.sym} 2300 660 0 0 {name=det_gnd lab=VGND}
T {The first limiter output is driven but intentionally unused.\nThe restored output alone controls the detector; no extra package pin.} 1540 1000 0 0 .26 .26 {}
'''
write('receiver_if_s3b',t);write('receiver_if_s3b',(XD/'receiver_if_s3.sym').read_text(),'sym')
for old,new,repls in [
 ('receiver_stage03_core','receiver_stage03b_core',[('rf_mixer_s3.sym','rf_mixer_s3b.sym'),('receiver_if_s3.sym','receiver_if_s3b.sym'),('Stage 03 silicon','Stage 03b silicon')]),
 ('receiver_stage03_chip','receiver_stage03b_chip',[('receiver_stage03_core.sym','receiver_stage03b_core.sym')]),
 ('receiver_stage03_tb','receiver_stage03b_tb',[('receiver_stage03_chip.sym','receiver_stage03b_chip.sym'),('stage03_','stage03b_'),('run_stage03.py','run_stage03b.py'),('Stage 03','Stage 03b')])]:clone(old,new,repls)
t=(XD/'receiver_stage03b_tb.sch').read_text().replace('VDDVAL/2+amwave','amwave')
t=t.replace('N 280 350 400 350 {}','N 280 350 310 350 {}\nC {devices/capa.sym} 340 350 1 0 {name=CRFEXT value=\\{CRFEXT\\} m=1}\nN 370 350 400 350 {}')
t=t.replace('DC bias = VDD/2','Zero-mean RF; external AC coupling')
t=t.replace('.temp \\{TEMP_C\\}', '.temp \\{TEMP_C\\}\n.nodeset v(audio)=.7 v(xic1.audio_core)=.7 v(xic1.xcore.xif.xdet.lp2)=.7 v(xic1.xcore.xif.xdet.lp1)=1.05 v(xic1.xcore.xif.xdet.raw)=1.4')
write('receiver_stage03b_tb',t)
p=json.loads((XD.parent/'config/stage03.json').read_text())
p.update(CRFEXT=10e-9,CLIM=4e-12,RDLP=2e6,CDLP=4e-12)
for k in ['CMIXIN','RISO']:p.pop(k)
(XD.parent/'config/stage03b.json').write_text(json.dumps(p,indent=2)+'\n')
print('Stage 03b drawings written; earlier circuits unchanged.')
