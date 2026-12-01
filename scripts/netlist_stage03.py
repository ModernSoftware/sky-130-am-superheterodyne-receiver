"""Regenerate/check the receiver's SPICE from the editable Xschem hierarchy."""
import argparse,os,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def normalize(text):return re.sub(r'(?m)^(\*\* (?:sch|sym)_path: ).*[/\\]([^/\\\n]+)$',r'\1\2',text)
def regenerate(xschem='xschem',check=False,stage='stage03'):
 work=ROOT/f'build/netlist-{stage}';work.mkdir(parents=True,exist_ok=True)
 r=subprocess.run([xschem,'-x','-q','-r','-n','-s','--rcfile',str(ROOT/'xschem/xschemrc'),'-o',str(work),'-N',f'receiver_{stage}_tb.spice',str(ROOT/f'xschem/receiver_{stage}_tb.sch')],capture_output=True,text=True,timeout=60)
 (work/'xschem.log').write_text(r.stdout+r.stderr)
 if r.returncode or re.search(r'(?im)error:|missing fields|undriven node|warning: open net',r.stdout+r.stderr):raise RuntimeError(f'Netlisting failed: {work}/xschem.log')
 text=normalize((work/f'receiver_{stage}_tb.spice').read_text());dest=ROOT/f'xschem/simulation/receiver_{stage}_tb.spice'
 if check:
  if text!=dest.read_text():raise AssertionError('Schematic/SPICE drift: run scripts/netlist_stage03.py')
 else:dest.write_text(text)
 print('Xschem/netlist agreement checked.' if check else 'Stage 03 receiver SPICE regenerated.')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--xschem',default=os.environ.get('XSCHEM','xschem'));p.add_argument('--check',action='store_true');a=p.parse_args();regenerate(a.xschem,a.check)
