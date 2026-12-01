"""Focused IF detector experiments. All ideal sources are test fixtures outside silicon.

Preserves Stage 03 drawings and results. Tests fixed IF amplitude independently
of the upstream receiver; this is not a sensitivity or full-chain qualification.
"""
import argparse,hashlib,json,re,shutil,subprocess,time,os
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import run_stage03 as s

ROOT=s.ROOT
OUT=ROOT/'docs/stage03/rework/detector'
WORK=ROOT/'build/detector-rework'
NG=os.environ.get('NGSPICE','ngspice')

def definitions():
 return '\n\n'.join(re.findall(r'(?ms)^\.subckt .*?^\.ends(?:[^\n]*)',s.BASE.read_text()))

def circuit(variant,p,amplitude,fm=1000,mod=.5,duration=.001,start=.0003,step=40e-9,strict=False,rsource=10000):
 pre='''XREPL bias bias VDD 0 if_booster
BSRC source 0 V=v(bias)+{AIN}*(1+{MOD}*cos(2*pi*{FM}*time))*sin(2*pi*455k*time)
RSOURCE source sig {RIN}
XRISIN sig gate 0 stage03_res RVAL={RISO}
XRISFB isolated gate 0 stage03_res RVAL={RISO}
XISOBUF gate isolated VDD 0 cmos_gain_s3
XLIMITER sig phase_b phase_first VDD 0 carrier_limiter_s3
'''
 if variant=='current':pre+='XDET isolated phase_b phase_first audio_core VDD 0 product_detector_s3\n'
 elif variant in ('supply_phase','supply_direct'):
  if variant=='supply_direct':
   pre=re.sub(r'(?m)^X(?:RISIN|RISFB|ISOBUF) .*\n','',pre)
   pre+='BISO isolated 0 V=v(sig)\nXDET sig phase_b VDD audio_core VDD 0 product_detector_s3\n'
  else:pre+='XDET isolated phase_b VDD audio_core VDD 0 product_detector_s3\n'
 elif variant=='restored_pair':
  pre=re.sub(r'(?m)^X(?:RISIN|RISFB|ISOBUF) .*\n','',pre)
  pre+='BISO isolated 0 V=v(sig)\nXRESTORE phase_b phase_a VDD 0 lo_buffer\nXDET sig phase_b phase_a audio_core VDD 0 product_detector_s3\n'
 elif variant=='mid_phase':pre+='BREF phase_ref 0 V=.7*v(VDD)\nXDET isolated phase_b phase_ref audio_core VDD 0 product_detector_s3\n'
 elif variant=='ideal_carrier':
  pre+='BPA phase_a 0 V=v(VDD)/2*(1-tanh(100*sin(2*pi*455k*time)))\nBPB phase_ideal_b 0 V=v(VDD)-v(phase_a)\nXDET isolated phase_ideal_b phase_a audio_core VDD 0 product_detector_s3\n'
 elif variant=='envelope':
  pre='''XRVUP VDD vref 0 stage03_res RVAL=3Meg
XRVDOWN vref 0 0 stage03_res RVAL=2Meg
XCVREF vref 0 stage03_cap CVAL=4p
XRBIAS VDD bias 0 stage03_res RVAL=1Meg
XREPL bias bias vref 0 sky130_fd_pr__nfet_01v8 w=10 l=1 ad=2.9 as=2.9 pd=20.58 ps=20.58 nf=1
BSRC source 0 V=v(bias)+{AIN}*(1+{MOD}*cos(2*pi*{FM}*time))*sin(2*pi*455k*time)
RSOURCE source sig {RIN}
XMD VDD sig env 0 sky130_fd_pr__nfet_01v8 w=10 l=1 ad=2.9 as=2.9 pd=20.58 ps=20.58 nf=1
XRDET env 0 0 stage03_res RVAL=2Meg
XCDET env 0 stage03_cap CVAL=3p
XRLP env lp 0 stage03_res RVAL=2Meg
XCLP lp 0 stage03_cap CVAL=8p
XBUF lp audio_core audio_core VDD 0 audio_buffer_s3
* Measurement aliases only; not inside the silicon candidate.
BISO isolated 0 V=v(env)
BPH phase_b 0 V=0
BFIRST phase_first 0 V=0
'''
 else:raise ValueError(variant)
 vectors='v(source) v(sig) v(isolated) v(phase_b) v(phase_first) v(audio_core) v(audio) i(VSUPPLY)'
 nodeset = '.nodeset v(audio_core)=.7 v(audio)=.7 v(lp)=.7 v(env)=.7\n' if variant=='envelope' else '.nodeset v(audio_core)=.7 v(audio)=.7 v(xdet.lp2)=.7 v(xdet.lp1)=1.05 v(xdet.raw)=1.4\n'
 return 'Focused IF detector: '+variant+'\n.include models.inc\n'+nodeset+s.parameters(p)+f'''
.param AIN={amplitude:.12g} MOD={mod:.12g} FM={fm:.12g} RIN={rsource:.12g}
.temp {{TEMP_C}}
.options klu
'''+(s.STRICT_OPTIONS if strict else '.options reltol=1e-4\n')+'''VSUPPLY VDD 0 {VDDVAL}
'''+pre+'''RPAD audio_core audio {RPAD}
CPAD audio 0 {CPAD}
RLOAD audio 0 {AUDIOLOAD}
'''+definitions()+'\n'+s.control(f'save {vectors}\ntran 10n {start+duration:.12g} {start:.12g} {step:.12g}\nwrdata time.dat {vectors}')+'\n.end\n'

def run(variant,p,model,name,corner='tt',amplitude=.025,strict=False,duration=.001,start=.0003,step=40e-9,mod=.5,rsource=10000,ngspice=NG):
 work=WORK/name;work.mkdir(parents=True,exist_ok=True)
 files={'circuit.spice':circuit(variant,p,amplitude,mod=mod,duration=duration,start=start,step=step,strict=strict,rsource=rsource),
 'models.inc':s.include_text(model,corner)+s.passives_stage03.include_text(model)+s.passives_stage03.WRAPPERS,
 '.spiceinit':'set ngbehavior=hsa\nset ng_nomodcheck\n'}
 executable=shutil.which(ngspice)
 if not executable:raise FileNotFoundError(ngspice)
 executable=str(Path(executable).resolve());version=subprocess.check_output([executable,'--version'],text=True)
 if 'Compiled with KLU' not in version:files['circuit.spice']=files['circuit.spice'].replace('.options klu\n','')
 fingerprint=hashlib.sha256(json.dumps(files,sort_keys=True).encode()+version.encode()).hexdigest()
 stamp=work/'complete.json'
 if stamp.exists() and json.loads(stamp.read_text()).get('sha256')==fingerprint and (work/'time.dat').exists():meta=json.loads(stamp.read_text())
 else:
  stamp.unlink(missing_ok=True);(work/'time.dat').unlink(missing_ok=True)
  for f,t in files.items():(work/f).write_text(t)
  t0=time.monotonic();rc,log=s.run_logged([executable,'-b','circuit.spice'],work,timeout=0,stop_time=start+duration)
  if rc or re.search(s.BAD,log):raise RuntimeError('Invalid simulator run: '+str(work))
  meta={'sha256':fingerprint,'elapsed_s':time.monotonic()-t0,'simulator':version,'models':{k:v for k,v in model.items() if k!='path'}|s.passives_stage03.provenance(model)};s.dump(stamp,meta)
 d=np.loadtxt(work/'time.dat',skiprows=1)
 if not np.isfinite(d).all() or not np.all(np.diff(d[:,0])>0) or d[-1,0]<start+duration-1e-10:raise ValueError('Incomplete/invalid waveform')
 grid=start+np.arange(65536)*duration/65536;y=np.interp(grid,d[:,0],d[:,7]);sp=2*abs(np.fft.rfft(y-y.mean()))/len(y)
 f=np.fft.rfftfreq(len(y),duration/len(y));bin_=round(1000*duration)
 harmonics=sp[bin_*np.arange(2,6)];peak=float(sp[bin_]);band=(f>=1000)&(f<=20000)
 fit=s.fit(d[:,0],d[:,7],[1000*k for k in range(1,6)])[0][0]
 r={'variant':variant,'parameters':p,'corner':corner,'input_carrier_peak_v':amplitude,'modulation':mod,'input_source_ohm':rsource,
 'duration_s':duration,'settling_s':start,'max_step_s':step,'strict':strict,'audio_peak_v':peak,'audio_dc_v':float(y.mean()),
 'thd_2_to_5_percent':float(100*np.linalg.norm(harmonics)/peak) if peak>1e-6 else None,
 'audio_fft_fit_difference_db':float(abs(20*np.log10(peak/fit))) if peak>1e-6 else None,
 'max_audio_bin_v':float(sp[band].max()),'ranges':{n:[float(d[:,i].min()),float(d[:,i].max())] for i,n in enumerate(['source','sig','isolated','phase_b','phase_first','audio_core','audio'],1)},'provenance':meta,
 'scope':'Fixed IF source, matched-replica DC fixture and specified source resistance. Ideal carrier/reference variants are diagnostics, not implementable blocks.'}
 s.dump(OUT/(name+'.json'),r);print(name,'audio_mV=',peak*1000,'THD=',r['thd_2_to_5_percent'],'fit_db=',r['audio_fft_fit_difference_db'],flush=True)
 return r

def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--variant',choices=('current','ideal_carrier','supply_phase','supply_direct','restored_pair','mid_phase','envelope'),required=True);a.add_argument('--raw-models',type=Path);a.add_argument('--pdk-library',type=Path);a.add_argument('--ngspice',default='ngspice');a.add_argument('--name',required=True);a.add_argument('--corner',default='tt');a.add_argument('--vdd',type=float,default=1.8);a.add_argument('--temp',type=float,default=27);a.add_argument('--amplitude',type=float,default=.025);a.add_argument('--strict',action='store_true');a.add_argument('--rsource',type=float,default=10000);a.add_argument('--modulation',type=float,default=.5);args=a.parse_args()
 p=json.loads((ROOT/'config/stage03.json').read_text())|{'VDDVAL':args.vdd,'TEMP_C':args.temp};model=s.resolve_models(args.raw_models,args.pdk_library)
 run(args.variant,p,model,args.name,args.corner,args.amplitude,args.strict,step=20e-9 if args.strict else 40e-9,ngspice=args.ngspice,rsource=args.rsource,mod=args.modulation)
if __name__=='__main__':main()
