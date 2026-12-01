"""Short internal switching diagnostic; never substitutes for the full audio test."""
import argparse,json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from run_stage03c import configure
s=configure()
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--raw-models',type=Path);ap.add_argument('--pdk-library',type=Path);ap.add_argument('--ngspice',default='ngspice');ap.add_argument('--profile',choices=('quick','precision','gear_precision'),default='precision');ap.add_argument('--duration',type=float,default=100e-6);a=ap.parse_args()
 s.DURATION=a.duration;s.COUNT=8192;s.DT=s.DURATION/s.COUNT;s.PROFILES[a.profile]={'step':20e-9,'start':0}
 s.WORK=s.ROOT/'build/rework-short';p=json.load(open(s.ROOT/'config/stage03c.json'));v=json.load(open(s.ROOT/'config/rf_signals.json'));m=s.resolve_models(a.raw_models,a.pdk_library)
 args=SimpleNamespace(ngspice=a.ngspice,solver='auto',reuse=True,timeout_seconds=0)
 work,meta=s.execute('no_rf',p,s.stimulus('no_rf','wanted',v),m,args,a.profile)
 d=np.loadtxt(work/'time.dat',skiprows=1);later=d[:,0]>a.duration/2
 report={'duration_s':a.duration,'profile':a.profile,'provenance':meta,'ranges_after_half_window':{n:[float(d[later,i+1].min()),float(d[later,i+1].max())] for i,n in enumerate(s.NODES)},'scope':'Short switching/startup diagnostic, not the full-window audio negative control.'}
 out=s.ROOT/'docs/stage03/rework/short_probes';out.mkdir(exist_ok=True);s.dump(out/(a.profile+'.json'),report)
 import matplotlib.pyplot as plt
 fig,axes=plt.subplots(3,1,figsize=(10,7))
 for ax,node in zip(axes,['xic1.xcore.xif.det_in','xic1.xcore.xif.limited','audio']):
  i=s.NODES.index(node)+1;mask=d[:,0]>a.duration-5e-6;ax.plot(d[mask,0]*1e6,d[mask,i]);ax.set_ylabel(node+' (V)');ax.grid(alpha=.3)
 axes[-1].set_xlabel('Time (µs)');fig.suptitle('No RF: last 5 µs of short diagnostic; '+a.profile);fig.tight_layout();fig.savefig(out/(a.profile+'.svg'));plt.close(fig)
 print(json.dumps(report,indent=2))
