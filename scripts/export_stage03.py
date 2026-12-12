"""Export white-background Stage 03 drawings through Xschem."""
import export_stage02 as base
base.VIEWS={
 'receiver_board':('receiver_stage03_tb',(-100,-360,2350,1450)),
 'chip_hierarchy':('receiver_stage03_chip',(-50,-380,1300,1040)),
 'signal_chain':('receiver_stage03_core',(-50,-360,1400,1080)),
 'if_chain':('receiver_if_s3',(-250,-400,3250,1100)),
 'product_detector':('product_detector_s3',(-100,-440,1620,460)),
 'carrier_limiter':('carrier_limiter_s3',(-80,-330,1000,280)),
 'audio_buffer':('audio_buffer_s3',(-100,-450,1850,680)),
}
# Use the same export mechanics but a Stage 03 destination.
if __name__=='__main__':
 import argparse,os,subprocess
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--xschem',default=os.environ.get('XSCHEM','xschem'));a=p.parse_args()
 out=base.ROOT/'docs/stage03/schematics';out.mkdir(parents=True,exist_ok=True)
 for name,(drawing,bounds) in base.VIEWS.items():
  target=out/(name+'.svg');height=1100 if name=='if_chain' else 1800;command=f'xschem print svg {{{target}}} 2400 {height} '+' '.join(map(str,bounds))
  subprocess.run([a.xschem,'--rcfile',str(base.ROOT/'xschem/xschemrc'),'-x','-q','-r','--tcl','set dark_colorscheme 0','--command',command,str(base.ROOT/'xschem'/(drawing+'.sch'))],check=True,timeout=60)
  if not target.is_file():raise RuntimeError(target)
  print(target.relative_to(base.ROOT))
