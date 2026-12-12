"""Summarize only completed Stage 03d simulations and render review plots."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from summarize_stage03 import functional
from check_stage02 import compare
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/stage03/bias'
plt.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'stage03d-current-bias'})

def save(fig,name):fig.savefig(OUT/name,metadata={'Date':None});plt.close(fig)
def main():
 ac=[json.loads(p.read_text()) for p in sorted((OUT/'ac').glob('*.json'))];new=[x for x in ac if x['case'].startswith('link100p_')]
 if new:
  fig,axs=plt.subplots(1,2,figsize=(12,4),layout='constrained')
  for r in new:
   a=np.loadtxt(OUT/'ac'/(r['case']+'.csv'),delimiter=',',skiprows=1);i=np.argmin(abs(a[:,0]-455000))
   axs[0].plot(a[:,0]/1000,20*np.log10(a[:,2]/a[i,2]),color='#4187a8',alpha=.18,lw=.7)
  for name,label,color in [('baseline_tt_1.8_27','03c nominal','#737373'),('baseline_ss_1.71_-20','03c slow/cold/low supply','#d87121'),('link100p_tt_1.8_27','03d nominal, 100 pF link','#087b52'),('link100p_ss_1.71_-20','03d slow/cold/low supply, 100 pF link','#254c9b')]:
   a=np.loadtxt(OUT/'ac'/(name+'.csv'),delimiter=',',skiprows=1);axs[1].plot(a[:,0]/1000,20*np.log10(np.maximum(a[:,5],1e-15)),label=label,color=color,lw=1.4)
  axs[0].set(title=f'Loaded IF filter shape: {len(new)} MOS / supply / temperature points',xlabel='Frequency (kHz)',ylabel='dB relative to each 455 kHz gain',ylim=(-45,3),xlim=(425,485));axs[1].set(title='Gain from IF fixture source to detector input',xlabel='Frequency (kHz)',ylabel='Voltage gain (dB)',xlim=(425,485));axs[1].legend(fontsize=8)
  for ax in axs:ax.grid(alpha=.25);ax.axvline(455,color='black',lw=.5,alpha=.3)
  save(fig,'if_gain_comparison.svg')
  lines=['# Completed IF DC/AC screens','','The mixer is replaced only in this fixture by an AC voltage source with 100 kΩ series resistance. Pads, transformer cans, detector loading and physical passives remain. AC gains are not full RF conversion gain. Typical R/C, zero mismatch.','','| Case | Booster current (µA) | Booster gm (µS) | Filter gain at 455 kHz | Detector-input gain | IF peak (kHz) | −3 dB width (kHz) |','|---|---:|---:|---:|---:|---:|---:|']
  for r in [x for x in ac if x['baseline']]+new:
   lines.append(f"| [{r['case']}](ac/{r['case']}.json) | {r['dc']['xboost1_id']*1e6:.3f} | {r['dc']['xboost1_gm']*1e6:.2f} | {r['gain_455_v_per_v']['xic1.if_out']:.3f} | {r['gain_455_v_per_v']['xic1.xcore.xif.isolated']:.2f} | {r['filtered_if_peak_hz']/1000:.3f} | {r['filtered_if_3db_width_hz']/1000:.3f} |")
  (OUT/'ac-results.md').write_text('\n'.join(lines)+'\n')
 records={str(p.relative_to(OUT)):json.loads(p.read_text()) for folder in ('receiver','receiver_link100p') for p in sorted((OUT/folder).rglob('*.json')) if not p.name.startswith('batch')}
 records={k:v for k,v in records.items() if isinstance(v,dict) and 'audio_tone_hz' in v}
 lines=['# Completed Stage 03d receiver measurements','','Only completed runs are listed. **Selected circuit: `receiver_link100p`, with CLINK=100 pF.** The `receiver` folder preserves the initial 100 nF-link candidate, whose slow startup led to this correction. Do not combine the two variants into one qualification count. All use the physical Xschem circuit and a controlled test LO. No physical LO, noise, mismatch, AGC, antenna tracking or extracted layout is qualified.','','THD2..5 applies to single-tone reception. The harmonic-bin ratio in multi-station tests may include other stations and intermodulation. A clean no-input deterministic result is not a noise-floor measurement.','','| Variant / case / profile | Tone (Hz) | Audio peak (mV) | Harmonic ratio (%) | Supply (µA) | Functional screen |','|---|---:|---:|---:|---:|---|']
 rows=[]
 for path,r in records.items():
  if r['profile']=='audit':r['solver_options']='trapezoidal; reltol=1e-4 vntol=1e-7 abstol=1e-13 chgtol=1e-14; maxstep=10ns';(OUT/path).write_text(json.dumps(r,indent=2)+'\n')
  check=functional(r);thd=r['harmonic_ratio_2_to_5_percent'];has_tone=r['signals']['LO_LEVEL']>0 and any(r['signals']['A_'+n]>0 for n in ('LOW','WANTED','HIGH'));val='—' if thd is None or not has_tone else f'{thd:.4f}'
  lines.append(f"| [{path}]({path}) | {r['audio_tone_hz']:g} | {r['audio_peak_v']*1000:.5f} | {val} | {r['supply_average_a']*1e6:.2f} | {'pass' if check['pass'] else '**FAIL**'} |")
  rows.append({'file':path,'functional_screen':check,'audio_peak_v':r['audio_peak_v'],'harmonic_ratio_percent':thd})
 comparisons={}
 for name in [folder+'/'+case for folder in ('receiver','receiver_link100p') for case in ('nominal','ss_low_cold')]:
  for profile_a,profile_b in [('quick','audit'),('audit','accurate'),('accurate','precision'),('audit','precision'),('precision','fine')]:
   a=records.get(name+'/'+profile_a+'.json');b=records.get(name+'/'+profile_b+'.json')
   if a and b:comparisons[name+'_'+profile_a+'_vs_'+profile_b]=compare(a,b)

 lines+=['','Screens: single-tone audio >100 µV peak and THD2..5 <5%; three-station selected audio >100 µV and >20 dB above each other station-tone bin; no-RF/LO-off every 500 Hz bin from 500 Hz through 20 kHz <1 µV. FFT/projection consistency is also required. These are project screens, not receiver standards.','','Numerical repeat comparisons: <0.15 dB change in audio/mixer/IF amplitude and <0.2 percentage points in harmonic ratio. Quick: reltol=1e-3, 20 ns max step. Audit: reltol=1e-4, vntol=1e-7, abstol=1e-13, chgtol=1e-14, 10 ns max step. Accurate: reltol=3e-5, vntol=3e-8, abstol=3e-14, chgtol=1e-14, 5 ns max step. These three profiles observe the same 2 ms after 0.5 ms. Precision/fine use stricter tolerances; fine also changes step/settling. Interrupted stricter trials do not count as completed checks.']
 for name,r in comparisons.items():lines+=['',f'- {name}: `{json.dumps(r)}`']
 (OUT/'receiver-results.md').write_text('\n'.join(lines)+'\n')
 (OUT/'receiver_summary.json').write_text(json.dumps(rows,indent=2)+'\n');(OUT/'numerical_comparisons.json').write_text(json.dumps(comparisons,indent=2)+'\n')
 startup=[json.loads(p.read_text()) for p in sorted((OUT/'startup').glob('*.json'))]
 if startup:
  lines=['# Supply-startup fixture','','No RF or LO; supply starts at zero. The complete receiver/oscillator startup remains a later integration test. The initial 1.5 ms probe is retained: the 100 nF external coupling capacitors were still charging. This is why a longer observation window is needed.','','| Case | End (ms) | Largest IF DC error (mV) | Settled screen |','|---|---:|---:|---|']
  for r in startup:
   error=r.get('dc_match_max_error_v');error_text='—' if error is None else f'{error*1000:.5f}'
   lines.append(f"| [{r['case']}](startup/{r['case']}.json) | {r['end_seconds']*1000:.2f} | {error_text} | {'pass' if r['settled_screen_pass'] else '**not settled**'} |")
  lines+=['','The long runs use Gear order 2, 1 µs maximum timestep and the stated audit tolerances. This is a low-frequency startup check, not a high-frequency stability proof. The screen requires less than 10 µV peak-to-peak variation over the final 1 ms and less than 1 mV error in the five IF-node means relative to independently solved powered DC.']
  (OUT/'startup-results.md').write_text('\n'.join(lines)+'\n')
  completed=[r for r in startup if r.get('end_seconds',0)>.01]
  if completed:
   fig,axs=plt.subplots(len(completed),1,figsize=(9,3*len(completed)),layout='constrained',squeeze=False)
   for ax,r in zip(axs[:,0],completed):
    a=np.loadtxt(OUT/'startup'/(r['case']+'.csv'),delimiter=',',skiprows=1)
    for col,label in [(1,'VDD'),(2,'PMOS bias'),(4,'Filtered IF DC'),(7,'Isolated IF DC'),(8,'Audio DC')]:ax.plot(a[:,0]*1000,a[:,col],label=label,lw=1)
    ax.set(title=f"{r['corner']}, {r['temp_c']:g} °C, {r['vdd_v']:g} V, {r['ramp_seconds']*1e6:g} µs supply ramp",xlabel='Time (ms)',ylabel='Voltage (V)');ax.grid(alpha=.25);ax.legend(fontsize=8,ncol=3)
   save(fig,'supply_startup.svg')
  paired=[('tt',1.8,27,1e-5,'Nominal'),('ss',1.71,-20,.001,'Slow MOS, cold, low supply')]
  pairs=[]
  for corner,vdd,temp,ramp,title in paired:
   old=f'startup_{corner}_{vdd:g}_{temp:g}_{ramp:g}_settle0.05_audit'
   new_name=f'startup_{corner}_{vdd:g}_{temp:g}_{ramp:g}_settle0.1_link100p_dc_lo'
   if all((OUT/'startup'/(n+'.csv')).exists() for n in (old,new_name)):pairs.append((old,new_name,title))
  if pairs:
   fig,axs=plt.subplots(1,len(pairs),figsize=(11,4),layout='constrained',squeeze=False)
   for ax,(old,new_name,title) in zip(axs[0],pairs):
    for name,label,color in [(old,'Initial: 100 nF link','#b54935'),(new_name,'Selected: 100 pF link','#087b52')]:
     a=np.loadtxt(OUT/'startup'/(name+'.csv'),delimiter=',',skiprows=1);ax.plot(a[:,0]*1000,a[:,4],label=label,color=color)
    ax.set(title=title,xlabel='Time after power-on (ms)',ylabel='Final tuned-stage DC output (V)',xlim=(0,100));ax.grid(alpha=.25);ax.legend(fontsize=8)
   save(fig,'startup_link_comparison.svg')
 print(f'{len(new)} new AC points; {len(records)} completed RF runs; {sum(functional(r)["pass"] for r in records.values())} pass RF screens.')
if __name__=='__main__':main()
