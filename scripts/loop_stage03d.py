"""Local voltage-injection return-ratio screens, with the complete IF loading.

A zero-DC voltage source is inserted in series with one NMOS gate. This
preserves the operating point and other feedback loops. -V(return)/V(gate)
is a local voltage-return estimate, not a general two-injection return ratio
or proof of multi-loop/extracted-circuit stability. Pair with startup and
negative-control transient tests. No injection source enters the silicon.
"""
import argparse,json,re,os
from pathlib import Path
import numpy as np
import probe_stage03d as probe
s=probe.s
BLOCK_DEFS={'xgain1':'if_drive_s3d','xgain2':'if_pin_s3d','xboost1':'if_boost_s3d','xboost2':'if_boost_s3d','xisobuf':'if_isolate_s3d'}

def measure(model,case,corner,vdd,temp,block,args):
 files,p=probe.setup(model,corner,vdd,temp);text=files['circuit.spice'];child=BLOCK_DEFS[block]
 # Duplicate the definition so only the selected instance is probed (both boosters share a symbol).
 pattern=rf'(?ms)^\.subckt {child} [^\n]+\n.*?^\.ends[^\n]*'
 definition=re.search(pattern,text).group();new=definition.replace('.subckt '+child+' ','.subckt loop_probe ')
 if new.count('XN OUT IN ')!=1:raise ValueError('Unexpected amplifier topology')
 new=new.replace('XN OUT IN ','XN OUT injected ')
 new=new.replace('.ends','VTEST injected IN DC 0 AC 1\n.ends',1)
 instance=re.search(rf'(?mi)^{block} [^\n]*\b{child}\s*$',text).group();text=text.replace(instance,instance.replace(child,'loop_probe'),1)
 files['circuit.spice']=text.replace('\n.end\n','\n'+new+'\n.end\n').replace('VIF probe VGND DC 0 AC 1','VIF probe VGND DC 0 AC 0')
 path='xic1.xcore.xif.'+block
 # Node aliases depend on the fixed Xschem IF wiring, checked by source tests/netlisting.
 returned='xic1.if_return' if block=='xgain2' else 'xic1.xcore.xif.'+{'xgain1':'net1','xboost1':'net2','xboost2':'net4','xisobuf':'net5'}[block]
 first='.01' if block=='xgain2' else '1'
 files['stage03d_control.inc']=s.control(f'ac dec 160 {first} 1G\nwrdata loop.dat v({returned}) v({path}.injected)')
 name=f'loop_link100p_{case}_{block}';work,meta=probe.simulate(name,files,args.ngspice,args.reuse)
 d=np.loadtxt(work/'loop.dat',skiprows=1);f=d[:,0];ret=d[:,1]+1j*d[:,2];inp=d[:,3]+1j*d[:,4];ratio=-ret/inp
 mag=20*np.log10(np.maximum(abs(ratio),1e-30));phase=np.unwrap(np.angle(ratio))*180/np.pi
 # Keep the low-frequency phase branch close to zero for negative-feedback loop convention.
 phase-=360*round(phase[0]/360)
 crossings=[]
 for i in np.where((mag[:-1]>=0)&(mag[1:]<0))[0]:
  weight=mag[i]/(mag[i]-mag[i+1]);freq=float(np.exp(np.log(f[i])*(1-weight)+np.log(f[i+1])*weight));ph=float(phase[i]*(1-weight)+phase[i+1]*weight)
  crossings.append({'frequency_hz':freq,'phase_margin_estimate_deg':180+ph})
 row={'case':case,'block':block,'corner':corner,'vdd_v':vdd,'temp_c':temp,'downward_unity_crossings':crossings,
      'local_screen_pass':bool(crossings and all(45<x['phase_margin_estimate_deg']<180 for x in crossings)),
      'scope':__doc__.strip(),'provenance':meta}
 s.dump(probe.OUT/'loops'/f'{name}.json',row);np.savetxt(probe.OUT/'loops'/f'{name}.csv',np.column_stack((f,mag,phase)),delimiter=',',header='frequency_hz,return_gain_db,phase_deg',comments='',fmt='%.10g')
 print(name,crossings,flush=True);return row
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--raw-models',type=Path);ap.add_argument('--pdk-library',type=Path);ap.add_argument('--ngspice',default=os.environ.get('NGSPICE','ngspice'));ap.add_argument('--reuse',action='store_true');a=ap.parse_args();model=s.resolve_models(a.raw_models,a.pdk_library)
 rows=[measure(model,name,c,v,t,b,a) for name,c,v,t in [('nominal','tt',1.8,27),('ss_low_cold','ss',1.71,-20),('ff_high_hot','ff',1.89,85)] for b in BLOCK_DEFS];s.dump(probe.OUT/'loop_summary.json',rows)
