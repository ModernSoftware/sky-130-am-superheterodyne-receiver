"""Replay a recorded pre-Xschem sizing prototype; not the selected receiver."""
import argparse,json
from pathlib import Path
from types import SimpleNamespace
import run_stage03 as s
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('result',type=Path);p.add_argument('--topology',choices=('isolated_large_caps','direct_external'),required=True)
 p.add_argument('--raw-models',type=Path);p.add_argument('--pdk-library',type=Path);p.add_argument('--ngspice',default='ngspice');p.add_argument('--reuse',action='store_true');p.add_argument('--corner',choices=('tt','ss','ff','sf','fs'));a=p.parse_args()
 r=json.loads(a.result.read_text());s.BASE=s.ROOT/f'docs/stage03/rework/prototypes/{a.topology}.spice'
 if a.topology=='direct_external':s.NODES[3]='xic1.xcore.xif.det_in'
 s.VECTORS=' '.join(f'v({n})' for n in s.NODES)+' i(VSUPPLY)'
 s.OUT=s.ROOT/'docs/stage03/rework/replayed_prototypes';s.WORK=s.ROOT/'build/replayed_prototypes'
 model=s.resolve_models(a.raw_models,a.pdk_library)
 corner=a.corner or r['corner']
 args=SimpleNamespace(ngspice=a.ngspice,reuse=a.reuse,solver='auto',timeout_seconds=0,profile=r['profile'])
 s.run(a.result.parent.name,r['parameters'],r['signals'],r['selected_station'].upper(),model,args,r['profile'],corner)
