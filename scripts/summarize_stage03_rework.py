"""Summarize every completed rework run; never infer a missing test passed."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
plt.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'stage03-rework'})
from summarize_stage03 import functional
from check_stage02 import compare
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/stage03/rework'
def main():
 summaries={}
 for folder in ['receiver','isolated_receiver']:
  records={}
  for p in sorted((OUT/folder).rglob('*.json')):
   r=json.loads(p.read_text())
   if isinstance(r,dict) and 'audio_tone_hz' in r:records[str(p.relative_to(OUT/folder))]=r
  rows=[]
  lines=['# '+folder.replace('_',' ')+' measurements','','All completed cases are included. Missing cases are not passes. Project screens are engineering choices, not broadcast receiver standards.','','| Case / profile | Tone (Hz) | Audio (mV peak) | DC (V) | H2–5 (%) | Current (µA) | Screen |','|---|---:|---:|---:|---:|---:|---|']
  for path,r in records.items():
   check=functional(r);thd=r['harmonic_ratio_2_to_5_percent'];label='—' if thd is None else f'{thd:.3f}'
   row={'file':folder+'/'+path,'audio_mv_peak':1e3*r['audio_peak_v'],'dc_v':r['audio_dc_v'],'thd_2_to_5_percent':thd,'current_ua':1e6*r['supply_average_a'],'screen':check,'runtime_s':r['provenance']['simulator_elapsed_seconds']};rows.append(row)
   status='pass' if check['pass'] else '**FAIL**'
   lines.append(f"| [{path}]({folder}/{path}) | {r['audio_tone_hz']:g} | {row['audio_mv_peak']:.4f} | {row['dc_v']:.4f} | {label} | {row['current_ua']:.1f} | {status} |")
  lines += ['','H2–5 is THD only for single-tone reception. With multiple stations it can include other tones/beat products. Negative controls check all 500 Hz bins from 500 Hz to 20 kHz below 1 µV peak; their harmonic ratios do not describe a recovered tone. FFT/fit agreement checks measurement consistency, not timestep convergence.','', 'Typical R/C and zero mismatch are used at all MOS process corners. No transient thermal/flicker noise is simulated.']
  summaries[folder]=rows;(OUT/(folder+'_results.md')).write_text('\n'.join(lines)+'\n')
 (OUT/'summary.json').write_text(json.dumps(summaries,indent=2)+'\n')
 rec={str(p.relative_to(OUT/'isolated_receiver')):json.loads(p.read_text()) for p in (OUT/'isolated_receiver').glob('*/*.json')}
 pairs=[('quick_vs_reference','nominal/quick.json','nominal_reference/reference.json'),('quick_vs_precision','nominal/quick.json','nominal_precision/precision.json'),('low_supply_quick_vs_precision','low_supply/quick.json','low_supply_precision/precision.json'),('combined_corner_quick_vs_reference','ss_low_cold/quick.json','ss_low_cold_reference/reference.json'),('precision_trap_vs_gear','nominal_precision/precision.json','nominal_gear_precision/gear_precision.json')]
 comparisons={name:compare(rec[a],rec[b]) for name,a,b in pairs if a in rec and b in rec}
 (OUT/'numerical_comparisons.json').write_text(json.dumps(comparisons,indent=2)+'\n')
 labels=['Typical','1.71 V','1.89 V','−20 °C','85 °C','Slow','Slow / −20 °C']
 names=['nominal','tt_low','tt_high','tt_cold','tt_hot','ss_room','ss_cold'];ys=[[],[]]
 for n in names:
  for k,variant in enumerate(['current','supply_phase']):
   file=(variant+'_0.006_seeded' if n=='nominal' else n+'_'+variant)+'.json'
   ys[k].append(json.loads((OUT/'detector'/file).read_text())['thd_2_to_5_percent'])
 fig,ax=plt.subplots(figsize=(9,4.5));x=np.arange(len(labels));ax.bar(x-.18,ys[0],.36,label='Original carrier drive');ax.bar(x+.18,ys[1],.36,label='One restored control; A = VDD');ax.axhline(5,color='black',ls='--',lw=1,label='Chosen 5% screen');ax.set_xticks(x,labels,rotation=15);ax.set_ylabel('THD harmonics 2–5 (%)');ax.set_title('Detector-only comparison: 6 mV peak IF, 50% AM, 1 kHz tone');ax.legend(fontsize=8);fig.tight_layout();fig.savefig(OUT/'detector_comparison.svg',metadata={'Date':None});plt.close(fig)
 print('Summarized',sum(map(len,summaries.values())),'completed receiver cases;',len(comparisons),'numerical comparisons')
if __name__=='__main__':main()
