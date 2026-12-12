"""Measure carrier gain through completed full-chain runs; no new SPICE solves."""
import json
from pathlib import Path
import numpy as np
from run_stage03c import configure
s=configure();OUT=s.ROOT/'docs/stage03/rework'
if __name__=='__main__':
 rows=[]
 for name in ['nominal','low_supply','high_supply','ss_cold','ss_low_cold','ss_low_cold_300u']:
  result=s.OUT/name/'quick.json';wave=s.WORK/name/'quick/time.dat'
  if not (result.exists() and wave.exists()):continue
  r=json.loads(result.read_text());d=np.loadtxt(wave,skiprows=1,usecols=(0,2,3,4,15))
  start=s.PROFILES['quick']['start'];duration=r['fft']['duration_s']
  a=[s.project_tone(d[:,0],d[:,i],455000,start,duration) for i in range(1,5)]
  rows.append({'case':name,'rf_peak_v':r['signals']['A_WANTED'],'mixer_if_peak_v':a[0],'filtered_if_peak_v':a[1],'isolated_if_peak_v':a[2],'before_isolation_if_peak_v':a[3],'active_if_voltage_gain':a[1]/a[0],'booster_voltage_gain':a[3]/a[1],'isolation_voltage_gain':a[2]/a[3],'source_fingerprint':r['provenance']['sha256']})
 s.dump(OUT/'gain_breakdown.json',rows)
 lines=['# Carrier gain breakdown','','These measurements project the 455 kHz carrier from completed adaptive transient traces. They describe the loaded circuit at each operating point, not an isolated component gain. The applied RF carrier is 30 µV peak except where explicitly indicated.','','| Case | Mixer IF (µV pk) | Filtered IF (µV pk) | Before isolation (mV pk) | At detector (mV pk) | Active IF gain | Booster gain |','|---|---:|---:|---:|---:|---:|---:|']
 for r in rows:lines.append(f"| {r['case']} | {r['mixer_if_peak_v']*1e6:.2f} | {r['filtered_if_peak_v']*1e6:.2f} | {r['before_isolation_if_peak_v']*1e3:.4f} | {r['isolated_if_peak_v']*1e3:.4f} | {r['active_if_voltage_gain']:.2f} | {r['booster_voltage_gain']:.2f} |")
 lines += ['','The mixer still translates the RF signal at the combined slow/cold/low-supply corner. Loss of gain in the following active IF and booster chain leaves very little carrier at the detector. Temperature-compensating only the detector would not fix that upstream gain loss. A stronger-input diagnostic checks whether the detector can recover once sufficient IF amplitude is available; it does not qualify the original 30 µV operating point.']
 (OUT/'gain_breakdown.md').write_text('\n'.join(lines)+'\n');print('\n'.join(lines))
