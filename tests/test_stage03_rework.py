"""Check physical chip/board boundaries and separate rework testbench outputs."""
import json,re,sys,unittest,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from test_stage02 import blocks
from summarize_stage03 import functional

class ReworkTests(unittest.TestCase):
 def test_physical_boundary_and_six_paths(self):
  original=blocks((ROOT/'xschem/simulation/receiver_stage03_tb.spice').read_text())
  for stage in ('stage03b','stage03c','stage03d'):
   text=(ROOT/f'xschem/simulation/receiver_{stage}_tb.spice').read_text();b=blocks(text)
   for name in ('tt_analog_path','can_42if104','can_42if106'):
    self.assertEqual(original[name],b[name])
   self.assertEqual(b[f'receiver_{stage}_chip'].splitlines()[0].split(),[f'io_a{i}' for i in range(6)]+['VDD','VGND'])
   self.assertEqual(len(re.findall(r'(?m)^XP\d ',b[f'receiver_{stage}_chip'])),6)
   for name,body in b.items():
    if name not in ('tt_analog_path','can_42if104','can_42if106'):
     self.assertNotRegex(body.split('\n',1)[1],r'(?m)^[RCLBEFGHVI]\S*\s')
   self.assertNotIn('XCRF',b['rf_mixer_s3b'])
   self.assertRegex(text,r'(?m)^CRFEXT rf_in \S+ \{CRFEXT\}')
   self.assertNotIn('VDDVAL/2+amwave',text)
 def test_detector_control_is_physical_and_unused_output_not_external(self):
  b=blocks((ROOT/'xschem/simulation/receiver_stage03c_tb.spice').read_text())
  self.assertIn('XPRODUCT SIG VDD CARRIER raw VDD VGND if_product_s3',b['product_detector_s3b'])
  self.assertIn('XISOBUF',b['receiver_if_s3c'])
  chip=b['receiver_stage03c_chip'];self.assertEqual(len(re.findall(r'(?m)^XP\d ',chip)),6)
 def test_each_rework_gui_uses_distinct_files_in_fresh_process(self):
  for stage in ('stage03b','stage03c','stage03d'):
   code=f'''import sys,json;sys.path.insert(0,'scripts')
from run_{stage} import configure
s=configure();p=json.load(open('config/{stage}.json'));v=json.load(open('config/rf_signals.json'))
f=s.includes(p,s.stimulus('three','low',v),{{'kind':'installed','path':'/pdk/sky130.lib.spice'}},'quick',gui=True)
assert all(k.startswith('{stage}_') or k=='.spiceinit' for k in f)
assert 'receiver_{stage}.raw' in f['{stage}_control.inc']
assert s.BASE.name=='receiver_{stage}_tb.spice'
'''
   subprocess.run([sys.executable,'-c',code],cwd=ROOT,check=True,capture_output=True,text=True)
 def test_negative_control_checks_entire_audio_band(self):
  r={'signals':{'A_LOW':0,'A_WANTED':0,'A_HIGH':0,'LO_LEVEL':1},'numerical_checks_pass':True,'audio_peak_v':1e-9,'audio_band_500_to_20000_hz':{'largest_bin_peak_v':2e-6}}
  self.assertFalse(functional(r)['pass'])
  r['audio_band_500_to_20000_hz']['largest_bin_peak_v']=.2e-6
  self.assertTrue(functional(r)['pass'])
if __name__=='__main__':unittest.main()
