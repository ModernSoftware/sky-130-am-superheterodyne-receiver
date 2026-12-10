"""Recompute the isolated rework's planning estimate from its physical hierarchy."""
import json,csv
from area_stage03 import ROOT,inventory,report
if __name__=='__main__':
 p=json.loads((ROOT/'config/stage03d.json').read_text())
 rows=inventory((ROOT/'xschem/simulation/receiver_stage03d_tb.spice').read_text(),p,root='receiver_stage03d_core')
 out=ROOT/'docs/stage03/bias';out.mkdir(parents=True,exist_ok=True)
 (out/'area.json').write_text(json.dumps(report(rows),indent=2)+'\n')
 with (out/'device_inventory.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 print(json.dumps(report(rows),indent=2))
