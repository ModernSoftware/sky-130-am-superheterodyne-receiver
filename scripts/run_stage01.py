"""Stage 01: wired SKY130 IF + detector simulations, audio recovery, and numerical checks."""
import os
# Avoid large BLAS thread pools on the analog VM; ngspice runs separately.
os.environ['OPENBLAS_NUM_THREADS']=os.environ.get('STAGE01_BLAS_THREADS','1')
os.environ['MKL_NUM_THREADS']=os.environ.get('STAGE01_BLAS_THREADS','1')
import argparse,csv,hashlib,json,re,subprocess,time
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from models import resolve_models,include_text
from metrics import measure_response,fit_tones
from netlist_receiver import regenerate
from simulation_process import run_logged
ROOT=Path(__file__).resolve().parents[1];GUI=ROOT/'xschem/simulation';BASE=GUI/'receiver_tb.spice'
OUT=ROOT/'docs/results';WORK=ROOT/'build/stage01'
PROFILES={'quick':{'step':20e-9,'start':.0005},'reference':{'step':5e-9,'start':.001},'fine':{'step':2.5e-9,'start':.001},'settled':{'step':20e-9,'start':.0025}}
DURATION=.002;COUNT=65536;DT=DURATION/COUNT
NODES=['src','xic1.if_out','xic1.xcore.det_in','xic1.xcore.xdet.env','xic1.xcore.xdet.lp','audio']
BAD=r'(?im)^\s*(?:error[: ]|fatal|timestep too small|doanalyses:|run simulation\(s\) aborted)|coupling.*(?:invalid|not positive)'

def dump(path,data):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
def parameters(p):return ''.join(f'.param {k}={v:.16g}\n' for k,v in p.items())
def signal_text(s):return parameters(s)+'.func amwave(a,m,fc,fm,t) {a*(1+m*cos(2*pi*fm*t))*sin(2*pi*fc*t)}\n'
def control(body):return '.control\nset wr_vecnames\nset wr_singlescale\nset numdgt=15\n'+body+'\n.endc\n'
def vectors(nodes=NODES):return ' '.join('v('+n+')' for n in nodes)

def scenario(name,base):
 s=base.copy();s['A_LOW']=s['A_HIGH']=0
 if name in ('three','adjacent','blocker','legacy'):s['A_LOW']=s['A_HIGH']=s['A_WANTED']
 if name=='single5k':s['FM_WANTED']=5000
 if name=='legacy':s.update(FM_LOW=10000,FM_WANTED=5000,FM_HIGH=10000)
 if name=='adjacent':s.update(FC_LOW=445000,FC_HIGH=465000)
 if name=='blocker':s['A_LOW']=s['A_HIGH']=s['A_WANTED']*10
 return s

def gui_control(profile):
 p=PROFILES[profile];stop=p['start']+DURATION-DT
 return control(f'''tran {DT:.16g} {stop:.16g} {p['start']:.16g} {p['step']:.16g}
write receiver_stage01.raw {vectors()}
wrdata receiver_stage01_time.dat {vectors()}
plot v(audio)
linearize {vectors()}
set specwindow=rectangular
fft {vectors()}
let in_fft=mag(v(src))
let if_fft=mag(v(xic1.if_out))
let audio_fft=mag(v(audio))
let wanted_bin=floor(455k/(frequency[1]-frequency[0])+0.5)
let in_dbc=db((in_fft+1e-30)/in_fft[wanted_bin])
let if_dbc=db((if_fft+1e-30)/if_fft[wanted_bin])
wrdata receiver_stage01_fft.dat in_dbc if_dbc audio_fft
plot in_dbc if_dbc xlimit 420k 490k ylimit -85 5
plot audio_fft xlimit 500 20k''')

def execute(name,p,s,model,args,body,ac=False,corner='tt',stop=None):
 work=WORK/name;work.mkdir(parents=True,exist_ok=True)
 text=BASE.read_text()
 if ac:text=re.sub(r'(?m)^BSTIM[^\n]*(?:\n\+[^\n]*)*','VIN src 0 DC {VDDVAL/2} AC 1',text)
 files={'circuit.spice':text,'receiver_params.inc':parameters(p),'receiver_signals.inc':signal_text(s),
        'receiver_models.inc':include_text(model,corner),'receiver_control.inc':control(body),'.spiceinit':'set ngbehavior=hsa\nset ng_nomodcheck\n'}
 version=subprocess.check_output([args.ngspice,'--version'],text=True)
 fingerprint=hashlib.sha256(json.dumps({'files':files,'models':model,'ngspice':version},sort_keys=True).encode()).hexdigest()
 stamp=work/'complete.json';outputs=re.findall(r'(?mi)^wrdata\s+(\S+)',body)
 if args.reuse and stamp.exists() and json.loads(stamp.read_text()).get('sha256')==fingerprint and all((work/o).is_file() for o in outputs):
  print(f'Reusing {name}',flush=True);return work,json.loads(stamp.read_text())
 stamp.unlink(missing_ok=True)
 for f in work.glob('*.dat'):f.unlink()
 for n,t in files.items():(work/n).write_text(t)
 start=time.monotonic();rc,log=run_logged([args.ngspice,'-b','circuit.spice'],work,timeout=args.timeout_seconds,stop_time=stop);elapsed=time.monotonic()-start
 if rc or re.search(BAD,log) or not all((work/o).is_file() for o in outputs):raise RuntimeError(f'Check {work}/ngspice.log')
 meta={'sha256':fingerprint,'simulator_elapsed_seconds':elapsed,'ngspice':next(x.strip('* ') for x in version.splitlines() if 'ngspice-' in x),'models':{k:v for k,v in model.items() if k!='path'}}
 dump(stamp,meta);return work,meta

def ac_run(name,p,s,model,a,corner='tt'):
 nodes=['xic1.rf_test','xic1.if_drive','xic1.if_return','xic1.if_out','xic1.xcore.boost1','xic1.xcore.det_in','xic1.xcore.xdet.env','xic1.xcore.xdet.lp','audio']
 body='op\nwrdata op.dat '+vectors(nodes)+' i(VSUPPLY)\nac lin 6001 350k 550k\nlet hr=real(v(xic1.if_out))\nlet hi=imag(v(xic1.if_out))\nwrdata ac.dat hr hi\nac dec 100 10k 10meg\nlet broad=db(v(xic1.if_out))\nwrdata broad.dat broad'
 w,meta=execute('ac/'+name,p,s,model,a,body,ac=True,corner=corner)
 d=np.loadtxt(w/'ac.dat',skiprows=1);m=measure_response(d[:,0],d[:,1]+1j*d[:,2]);op=np.loadtxt(w/'op.dat',skiprows=1)
 m.update(bias_v=dict(zip(nodes,map(float,op[1:-1]))),supply_current_a=float(-op[-1]),corner=corner,provenance=meta)
 if not all(0<v<p['VDDVAL'] for v in op[1:-1]):raise AssertionError('DC bias outside rails')
 return m,d

def fit(time,signal,freq):
 # Keep actual adaptive timestamps; deterministic thinning caps only the fit cost, not the simulated points.
 stride=max(1,int(np.ceil(len(time)/100000)))
 return fit_tones(time[::stride],signal[::stride],freq)

def analyze(w,p,s,profile,meta):
 prof=PROFILES[profile];d=np.loadtxt(w/'time.dat',skiprows=1)
 if not np.all(np.isfinite(d)):raise AssertionError('Non-finite transient data')
 fm=s['FM_WANTED'];rf=[]
 for station in ('LOW','WANTED','HIGH'):
  if s['A_'+station]>0:
   fc=s['FC_'+station];mod=s['FM_'+station];rf.extend([fc-mod,fc,fc+mod])
 rf=sorted(set(rf));af=sorted(set([fm*i for i in range(1,6)]+[s['FM_LOW'],s['FM_HIGH']]))
 if not all(np.isclose(f*DURATION,round(f*DURATION),atol=1e-8,rtol=0) for f in rf+af):raise ValueError('Use 500 Hz tone grid for this coherent experiment')
 irf=fit(d[:,0],d[:,1],rf)[0];orf=fit(d[:,0],d[:,2],rf)[0]
 audio,residual,dc=fit(d[:,0],d[:,6],af+[p['F0']]);wanted=audio[af.index(fm)]
 thd=np.linalg.norm([audio[af.index(fm*i)] for i in range(2,6)])/wanted
 # Only compare half-windows when every input period fits in 1 ms.
 # Half of a 2 ms beat period is not a valid settling test.
 half_coherent=all(np.isclose(f*.001,round(f*.001),atol=1e-8,rtol=0) for f in rf)
 halves=[fit(part[:,0],part[:,6],af+[p['F0']])[0][af.index(fm)] for part in (d[d[:,0]<prof['start']+.001],d[d[:,0]>=prof['start']+.001])] if half_coherent else None
 grid=prof['start']+np.arange(COUNT)*DT
 if not (0<=d[0,0]-grid[0]<=prof['step']*1.1 and d[-1,0]>=grid[-1]-1e-12):raise AssertionError('Incomplete transient window')
 uniform=np.column_stack([np.interp(grid,d[:,0],d[:,col]) for col in (1,2,6)])
 sp=2*np.abs(np.fft.rfft(uniform-uniform.mean(axis=0),axis=0))/COUNT;freq=np.fft.rfftfreq(COUNT,DT)
 fft_error=float(abs(20*np.log10(sp[round(fm*DURATION),2]/wanted)))
 frf=np.array(rf);rbin=np.rint(frf*DURATION).astype(int)
 rf_fft_error=float(np.max(abs(20*np.log10(sp[rbin,:2]/np.column_stack((irf,orf))))))
 result={'profile':profile,'parameters':p,'signals':s,'provenance':meta,'audio_tone_hz':fm,'audio_peak_v':float(wanted),'audio_above_1uv_reporting_floor':bool(wanted>=1e-6),'audio_dc_v':dc,
         'thd_2_to_5_percent':float(thd*100),'carrier_ripple_dbc':float(20*np.log10(audio[-1]/wanted)),
         'audio_range_v':[float(d[:,6].min()),float(d[:,6].max())],'detector_drive_range_v':[float(d[:,3].min()),float(d[:,3].max())],
         'fit_residual_rms_v':residual,'half_window_wanted_difference_db':float(abs(20*np.log10(halves[0]/halves[1]))) if halves is not None else None,
         'audio_fft_vs_fit_db':fft_error,'rf_fft_vs_fit_max_db':rf_fft_error,
         'rf_tones':[{'frequency_hz':f,'input_peak_v':float(ia),'if_peak_v':float(oa),'if_gain_db':float(20*np.log10(oa/ia))} for f,ia,oa in zip(rf,irf,orf)],
         'audio_tones':[{'frequency_hz':f,'peak_v':float(v),'dbc':float(20*np.log10(v/wanted))} for f,v in zip(af,audio[:-1])],
         'fft':{'start_s':prof['start'],'duration_s':DURATION,'samples':COUNT,'bin_spacing_hz':1/DURATION,'amplitude':'one-sided peak voltage; DC removed','window':'rectangular'}}
 result['numerical_checks_pass']=fft_error<.05 and rf_fft_error<.05 and (result['half_window_wanted_difference_db'] is None or result['half_window_wanted_difference_db']<.05)
 if not result['numerical_checks_pass']:raise AssertionError({k:result[k] for k in ('audio_fft_vs_fit_db','rf_fft_vs_fit_max_db','half_window_wanted_difference_db')})
 return result,(freq,sp,grid,uniform)

def savefig(fig,path):fig.savefig(path,metadata={'Date':None});plt.close(fig)
def plot_result(name,r,arrays):
 f,sp,t,u=arrays;out=OUT/name;out.mkdir(parents=True,exist_ok=True)
 plt.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'receiver-stage01','font.size':10})
 mask=(f>=420e3)&(f<=490e3);idx=round(455e3*DURATION)
 fig,axes=plt.subplots(2,1,figsize=(10,8),layout='constrained',sharex=True)
 for col,label in ((0,'Input at IF test source'),(1,'IF after filter')):
  axes[0].plot(f[mask]/1000,20*np.log10(np.maximum(sp[mask,col]/1e-6,1e-15)),label=label)
  axes[1].plot(f[mask]/1000,20*np.log10(np.maximum(sp[mask,col]/sp[idx,col],1e-15)),label=label)
 for ax in axes:ax.grid(alpha=.25);ax.legend(fontsize=9);ax.axvspan(450,460,alpha=.08,color='green');ax.set_xlim(420,490)
 axes[0].set(ylabel='dB relative to 1 µV peak',title=f'{name}: input and filtered IF')
 axes[1].set(xlabel='Frequency (kHz)',ylabel='dBc relative to own 455 kHz carrier',ylim=(-85,5));savefig(fig,out/'if_spectrum.svg')
 fig,axes=plt.subplots(2,1,figsize=(10,8),layout='constrained');ac=u[:,2]-u[:,2].mean();take=t>=t[-1]-.001
 axes[0].plot((t[take]-t[take][0])*1000,ac[take]*1000,lw=1,label='Recovered audio (DC removed)')
 axes[0].set(xlabel='Time (ms)',ylabel='mV',title=f'Wanted {r["audio_tone_hz"]/1000:g} kHz tone: {r["audio_peak_v"]*1000:.2f} mV peak');axes[0].grid(alpha=.25)
 mask=(f>=500)&(f<=20000);db=20*np.log10(np.maximum(sp[mask,2]/r['audio_peak_v'],1e-12))
 axes[1].stem(f[mask]/1000,db,bottom=-100,basefmt=' ');axes[1].set(xlabel='Audio frequency (kHz)',ylabel='dBc relative to wanted audio tone',ylim=(-90,5),xlim=(0,20));axes[1].grid(alpha=.25)
 for st in ('LOW','WANTED','HIGH'):
  if r['signals']['A_'+st]>0:axes[1].axvline(r['signals']['FM_'+st]/1000,ls='--',alpha=.35,label=st.lower()+' modulation')
 axes[1].legend(fontsize=9);savefig(fig,out/'audio.svg')
 for key in ('rf_tones','audio_tones'):
  with (out/(key+'.csv')).open('w',newline='') as file:
   wr=csv.DictWriter(file,fieldnames=r[key][0].keys());wr.writeheader();wr.writerows(r[key])
 np.savetxt(out/'audio_spectrum.csv',np.column_stack((f[mask],sp[mask,2])),delimiter=',',header='frequency_hz,audio_peak_v',comments='',fmt='%.10g')

def transient(name,p,s,model,a,profile=None,corner='tt',plots=True):
 profile=profile or a.profile;prof=PROFILES[profile];stop=prof['start']+DURATION-DT
 body=f'tran {DT:.16g} {stop:.16g} {prof["start"]:.16g} {prof["step"]:.16g}\nwrdata time.dat {vectors()}'
 w,meta=execute(name+'/'+profile,p,s,model,a,body,corner=corner,stop=stop)
 r,arrays=analyze(w,p,s,profile,meta);r['corner']=corner;dump(OUT/name/(profile+'.json'),r)
 if plots:plot_result(name,r,arrays)
 print(f'{name}/{profile}: audio {r["audio_peak_v"]*1e3:.3f} mV; harmonic ratio {r["thd_2_to_5_percent"]:.2f}%; IF ripple {r["carrier_ripple_dbc"]:.1f} dBc',flush=True)
 return r

def compare_profiles(records):
 fine=records['fine'];result={}
 for profile in ('quick','reference'):
  r=records[profile];change=abs(20*np.log10(r['audio_peak_v']/fine['audio_peak_v']));harm=abs(r['thd_2_to_5_percent']-fine['thd_2_to_5_percent'])
  rf=float(np.max(abs(20*np.log10(np.array([x['if_peak_v'] for x in r['rf_tones']])/np.array([x['if_peak_v'] for x in fine['rf_tones']])))))
  result[profile]={'wanted_audio_difference_db':float(change),'harmonic_ratio_difference_percentage_points':harm,'if_tone_difference_max_db':rf,
                   'observed_speedup_vs_fine':fine['provenance']['simulator_elapsed_seconds']/r['provenance']['simulator_elapsed_seconds'],
                   'pass':bool(change<(.1 if profile=='quick' else .05) and harm<(.2 if profile=='quick' else .1) and rf<(.5 if profile=='quick' else .05))}
 q=records['quick'];late=records['settled']
 delta=float(abs(20*np.log10(q['audio_peak_v']/late['audio_peak_v'])))
 rf=float(np.max(abs(20*np.log10(np.array([x['if_peak_v'] for x in q['rf_tones']])/np.array([x['if_peak_v'] for x in late['rf_tones']])))))
 result['settling']={'wanted_audio_difference_db':delta,'if_tone_difference_max_db':rf,'start_times_s':[PROFILES[x]['start'] for x in ('quick','settled')],'pass':bool(delta<.05 and rf<.05)}
 return result

def main():
 pa=argparse.ArgumentParser(description=__doc__);pa.add_argument('--raw-models',type=Path);pa.add_argument('--pdk-library',type=Path)
 pa.add_argument('--ngspice',default=os.environ.get('NGSPICE','ngspice'));pa.add_argument('--xschem',default=os.environ.get('XSCHEM','xschem'))
 pa.add_argument('--case',choices=('single','single5k','three','legacy','adjacent','blocker'),default='single')
 pa.add_argument('--profile',choices=PROFILES,default='quick');pa.add_argument('--prepare-only',action='store_true');pa.add_argument('--ac-only',action='store_true')
 pa.add_argument('--reuse',action='store_true');pa.add_argument('--validate',action='store_true',help='Slow: quick/reference/fine plus later settling windows for four experiments.')
 pa.add_argument('--screens',action='store_true',help='Additional PVT, signal-level, loading and modulation-frequency trials; use quick initially.')
 pa.add_argument('--confirm-limit',action='store_true',help='Repeat the +5% supply distortion case with the reference timestep.')
 pa.add_argument('--timeout-seconds',type=float,default=0);pa.add_argument('--netlist',action='store_true');pa.add_argument('--check-netlist',action='store_true')
 a=pa.parse_args()
 if a.netlist and a.check_netlist:pa.error('Select netlist or check-netlist, not both')
 if not np.isfinite(a.timeout_seconds) or a.timeout_seconds<0:pa.error('Timeout must be finite and >=0')
 if a.netlist or a.check_netlist:regenerate(a.xschem,a.check_netlist)
 p=json.loads((ROOT/'config/stage01.json').read_text());s0=json.loads((ROOT/'config/signals.json').read_text());s=scenario(a.case,s0);model=resolve_models(a.raw_models,a.pdk_library)
 for name,txt in {'.spiceinit':'set ngbehavior=hsa\nset ng_nomodcheck\n','receiver_params.inc':parameters(p),'receiver_signals.inc':signal_text(s),'receiver_models.inc':include_text(model,'tt'),'receiver_control.inc':gui_control(a.profile)}.items():(GUI/name).write_text(txt)
 if a.prepare_only:print('Prepared GUI includes; no simulation run.');return
 OUT.mkdir(parents=True,exist_ok=True);m,d=ac_run('nominal',p,s,model,a)
 dump(OUT/'ac.json',{'parameters':p,'metrics':m,'netlist_sha256':hashlib.sha256(BASE.read_bytes()).hexdigest()})
 np.savetxt(OUT/'ac.csv',d,delimiter=',',header='frequency_hz,H_real,H_imag',comments='',fmt='%.10g')
 print(f'IF: {m["gain_455k_db"]:.2f} dB gain; {m["bandwidth_hz"]/1000:.3f} kHz bandwidth',flush=True)
 if a.ac_only:return
 if a.validate:
  validation={}
  for case in ('single','single5k','three','legacy'):
   ss=scenario(case,s0);records={profile:transient(case,p,ss,model,a,profile,plots=profile=='fine') for profile in PROFILES}
   validation[case]=compare_profiles(records);dump(OUT/'numerical_validation.json',validation)
   if not all(r['pass'] for r in validation[case].values()):raise AssertionError(f'Numerical profile comparison failed: {case}: {validation[case]}')
 else:transient(a.case,p,s,model,a)
 if a.screens:
  cases=[('ss',{}, {},'ss'),('ff',{}, {},'ff'),('sf',{}, {},'sf'),('fs',{}, {},'fs'),('cold',{'TEMP_C':-20},{},'tt'),('hot',{'TEMP_C':85},{},'tt'),
         ('vdd_low',{'VDDVAL':1.71},{},'tt'),('vdd_high',{'VDDVAL':1.89},{},'tt'),('ss_hot_low',{'TEMP_C':85,'VDDVAL':1.71},{},'ss'),('ff_cold_high',{'TEMP_C':-20,'VDDVAL':1.89},{},'ff'),
         ('input_20u',{}, {'A_WANTED':20e-6},'tt'),('input_50u',{}, {'A_WANTED':50e-6},'tt'),('input_200u',{}, {'A_WANTED':200e-6},'tt'),
         ('audio_load_10k',{'AUDIOLOAD':10000},{},'tt'),('low_Q',{'Q_SCALE':.8},{},'tt'),('high_Q',{'Q_SCALE':1.2},{},'tt')]
  summary={}
  for name,over,signal,corner in cases:
   mm,_=ac_run(name,p|over,scenario('single',s0)|signal,model,a,corner)
   rr=transient('screens/'+name,p|over,scenario('single',s0)|signal,model,a,corner=corner,plots=False)
   summary[name]={'ac':mm,'audio':{k:rr[k] for k in ('audio_peak_v','audio_dc_v','thd_2_to_5_percent','carrier_ripple_dbc','detector_drive_range_v')},'parameter_overrides':over,'signal_overrides':signal};dump(OUT/'screens.json',summary)
  sweep=[]
  for fm in (500,1000,2000,3000,5000,7000,10000):
   rr=transient(f'audio_sweep/{fm}',p,scenario('single',s0)|{'FM_WANTED':fm},model,a,plots=False)
   sweep.append({'frequency_hz':fm,'audio_peak_v':rr['audio_peak_v'],'thd_percent':rr['thd_2_to_5_percent']})
  dump(OUT/'audio_sweep.json',sweep)
 if a.confirm_limit:
  rr=transient('screens/vdd_high',p|{'VDDVAL':1.89},scenario('single',s0),model,a,profile='reference')
  dump(OUT/'limit_confirmation.json',{'screen':'vdd_high','profile':'reference',**{k:rr[k] for k in ('audio_peak_v','thd_2_to_5_percent','detector_drive_range_v')}})
 print('Results: docs/results; prepared GUI remains on the selected case/profile.')
if __name__=='__main__':main()
