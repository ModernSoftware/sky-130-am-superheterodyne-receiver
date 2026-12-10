"""Render Stage 03d current-biased board and editable silicon drawings on white backgrounds."""
import argparse,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
VIEWS={
 'receiver_board':('receiver_stage03d_tb',(-100,-360,2350,1450)),
 'chip_hierarchy':('receiver_stage03d_chip',(-50,-380,1300,1040)),
 'if_chain':('receiver_if_s3d',(-200,-400,3300,1150)),
 'bias':('if_bias_s3d',(-70,-250,850,480)),
 'boost':('if_boost_s3d',(-50,-230,650,620)),
 'driver':('if_drive_s3d',(-50,-230,650,620)),
 'pin_stage':('if_pin_s3d',(-50,-230,650,620)),
 'detector':('product_detector_s3b',(-100,-440,1620,460)),
 'rf_mixer':('rf_mixer_s3b',(-100,-700,2400,1250)),
}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--xschem',default=os.environ.get('XSCHEM','xschem'));a=p.parse_args();out=ROOT/'docs/stage03/bias/schematics';out.mkdir(parents=True,exist_ok=True)
 for name,(drawing,bounds) in VIEWS.items():
  target=out/(name+'.svg');height=1300 if name=='if_chain' else 1800
  command=f'xschem print svg {{{target}}} 2400 {height} '+' '.join(map(str,bounds))
  r=subprocess.run([a.xschem,'--rcfile',str(ROOT/'xschem/xschemrc'),'-x','-q','-r','--tcl','set dark_colorscheme 0','--command',command,str(ROOT/'xschem'/(drawing+'.sch'))],capture_output=True,text=True,timeout=60)
  if r.returncode or not target.is_file():raise RuntimeError(r.stdout+r.stderr)
  print(target.relative_to(ROOT))
