"""AC loop gain, DC tracking, and step response of the actual Stage 03 audio buffer."""
import argparse,json,re,subprocess
from pathlib import Path
import numpy as np
import run_stage03 as s

def check(args,model,p,name,corner='tt',vdd=1.8,temp=27,load=10000,cap=100e-12):
 w=s.ROOT/'build/stage03_audio'/name;w.mkdir(parents=True,exist_ok=True)
 block=re.search(r'(?ms)^\.subckt audio_buffer_s3 .*?^\.ends$',s.BASE.read_text()).group(0)
 text='Stage 03 audio buffer verification\n.include models.inc\n'+s.parameters(p)+f'''
.temp {temp}
VV VDD 0 {vdd}
VIN IN 0 DC .75 PULSE(.73 .77 10u 1n 1n 20u 40u)
XBUF IN FB OUT VDD 0 audio_buffer_s3
VTEST OUT FB DC 0 AC 1
RP OUT PAD 500
CP OUT 0 2.5p
CPP PAD 0 2.5p
RL PAD 0 {load}
CL PAD 0 {cap}
'''+block+'\n'+s.control('''dc VIN .55 1.05 .05
wrdata dc.dat v(IN) v(OUT) v(PAD)
ac dec 80 10 1g
let loop=-v(out)/v(fb)
wrdata loop.dat loop
tran 10n 50u 0 10n
wrdata step.dat v(IN) v(OUT) v(PAD)''')+'\n.end\n'
 files={'models.inc':s.include_text(model,corner)+s.passives_stage03.include_text(model)+s.passives_stage03.WRAPPERS,
 '.spiceinit':'set ngbehavior=hsa\nset ng_nomodcheck\n','circuit.spice':text}
 for n,t in files.items():(w/n).write_text(t)
 rc,log=s.run_logged([args.ngspice,'-b','circuit.spice'],w,timeout=args.timeout_seconds,stop_time=50e-6)
 if rc or re.search(s.BAD,log):raise RuntimeError(w)
 d=np.loadtxt(w/'loop.dat',skiprows=1);f=d[:,0];v=d[:,1]+1j*d[:,2];g=20*np.log10(abs(v));phase=np.unwrap(np.angle(v))*180/np.pi
 crossings=np.flatnonzero((g[:-1]>=0)&(g[1:]<0));margins=[]
 for i in crossings:
  a=-g[i]/(g[i+1]-g[i]);margins.append({'frequency_hz':float(np.exp(np.log(f[i])*(1-a)+np.log(f[i+1])*a)), 'phase_margin_deg':float(180+phase[i]*(1-a)+phase[i+1]*a)})
 dc=np.loadtxt(w/'dc.dat',skiprows=1);step=np.loadtxt(w/'step.dat',skiprows=1)
 result={'provenance':{k:v for k,v in model.items() if k!='path'} | s.passives_stage03.provenance(model), 'parameters':p, 'corner':corner,'vdd':vdd,'temperature_c':temp,'load_ohm':load,'pad_load_f':cap,'unity_crossings':margins,
 'max_dc_tracking_error_v':float(abs(dc[:,1]-dc[:,2]).max()),'dc_input_range_v':[.55,1.05],
 'pad_dc_divider':load/(load+500), 'step_output_range_v':[float(step[:,2].min()),float(step[:,2].max())],
 'final_step_error_v':float(abs(step[-1,2]-step[-1,1])),
 'note':'Local buffer-loop screen, not full receiver stability or extracted-parasitic signoff.'}
 result['screen_pass']=bool(margins and min(x['phase_margin_deg'] for x in margins)>50 and result['max_dc_tracking_error_v']<.015 and result['final_step_error_v']<.003)
 if name=='nominal':
  import matplotlib.pyplot as plt
  fig,ax=plt.subplots(2,1,figsize=(8,6),layout='constrained');ax[0].semilogx(f,g);ax[0].set(ylabel='Loop gain (dB)',xlim=(100,1e8));ax[0].axhline(0,color='gray')
  ax[1].plot(step[:,0]*1e6,step[:,1],label='Input');ax[1].plot(step[:,0]*1e6,step[:,2],label='Core output');ax[1].plot(step[:,0]*1e6,step[:,3],label='After pad');ax[1].set(xlabel='Time (µs)',ylabel='Voltage (V)');ax[1].legend()
  for a in ax:a.grid(alpha=.25)
  fig.savefig(s.OUT/'audio_buffer.svg',metadata={'Date':None});plt.close(fig)
 return result

if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--raw-models',type=Path);a.add_argument('--pdk-library',type=Path);a.add_argument('--ngspice',default='ngspice');a.add_argument('--timeout-seconds',type=float,default=0);args=a.parse_args()
 model=s.resolve_models(args.raw_models,args.pdk_library);p=json.loads((s.ROOT/'config/stage03.json').read_text());s.OUT.mkdir(parents=True,exist_ok=True)
 cases=[('nominal','tt',1.8,27,10000,100e-12),('capacitive_1n','tt',1.8,27,10000,1e-9),('high_z','tt',1.8,27,1e6,100e-12),('ss_low_cold','ss',1.71,-20,10000,100e-12),('ff_high_hot','ff',1.89,85,10000,100e-12),('sf','sf',1.8,27,10000,100e-12),('fs','fs',1.8,27,10000,100e-12)]
 result={}
 for case in cases:
  result[case[0]]=check(args,model,p,*case);s.dump(s.OUT/'audio_buffer_validation.json',result);print(case[0],result[case[0]],flush=True)
 if not all(v['screen_pass'] for v in result.values()):raise SystemExit('Audio screen failed: inspect the saved measurements.')
