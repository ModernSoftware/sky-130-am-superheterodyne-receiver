"""Stage 03c keeps linear-path isolation and the Stage 03b carrier/area changes."""
from pathlib import Path
import json,re
ROOT=Path(__file__).resolve().parents[1];XD=ROOT/'xschem'
t=(XD/'receiver_if_s3.sch').read_text().replace('Stage 03 IF:','Stage 03c IF:')
t=t.replace('product_detector_s3.sym','product_detector_s3b.sym')
for line in ['N 1910 835 2540 835 {}','N 2540 835 2540 620 {}','N 2540 620 2670 620 {}']:
 t=t.replace(line+'\n','')
t=re.sub(r'(?m)^C .*lab=limiter_first.*\n','',t)
t+='\nC {devices/noconn.sym} 1910 835 0 0 {name=nc_first}\nT {Linear IF isolation retained. Only the restored carrier controls the detector.\nFirst limiter output intentionally unused; no extra analog pin.} 1540 1000 0 0 .26 .26 {}\n'
(XD/'receiver_if_s3c.sch').write_text(t)
(XD/'receiver_if_s3c.sym').write_text((XD/'receiver_if_s3.sym').read_text())
for name in ['receiver_stage03b_core','receiver_stage03b_chip','receiver_stage03b_tb']:
 for ext in ['sch','sym']:
  p=XD/(name+'.'+ext)
  if not p.exists():continue
  t=p.read_text().replace('stage03b','stage03c').replace('receiver_if_s3b','receiver_if_s3c').replace('Stage 03b','Stage 03c')
  (XD/(name.replace('stage03b','stage03c')+'.'+ext)).write_text(t)
p=json.loads((ROOT/'config/stage03b.json').read_text())|{'RISO':100000}
(ROOT/'config/stage03c.json').write_text(json.dumps(p,indent=2)+'\n')
print('Stage 03c drawings written; earlier experiments preserved.')
