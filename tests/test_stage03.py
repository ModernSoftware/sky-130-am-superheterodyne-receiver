"""Stage 03: package budget, physical devices, and signal-path separation."""
import json,re,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from test_stage02 import blocks
import run_stage03 as sim
import area_stage03 as area

class Stage03Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.text=sim.BASE.read_text();cls.b=blocks(cls.text);cls.p=json.loads((ROOT/'config/stage03.json').read_text())
 def test_six_pads_and_unchanged_external_passives(self):
  old=blocks((ROOT/'xschem/simulation/receiver_rf_tb.spice').read_text())
  for name in ('tt_analog_path','can_42if104','can_42if106'):self.assertEqual(old[name],self.b[name])
  chip=self.b['receiver_stage03_chip'];self.assertEqual(chip.splitlines()[0].split(),[f'io_a{i}' for i in range(6)]+['VDD','VGND'])
  self.assertEqual(len(re.findall(r'(?m)^XP\d ',chip)),6)
 def test_amplitude_and_carrier_are_separate(self):
  core=self.b['receiver_if_s3'];self.assertIn('XLIMIT det_in limited limiter_first VDD VGND carrier_limiter_s3',core)
  self.assertIn('XDET isolated limited limiter_first AUDIO VDD VGND product_detector_s3',core)
  self.assertIn('XISOBUF net5 isolated VDD VGND cmos_gain_s3',core)
  self.assertIn('XRISFB isolated net5 VGND stage03_res RVAL={RISO}',core)
  self.assertNotIn('lo_buffer',self.b['if_product_s3'])
  self.assertIn('XBUF lp2 AUDIO AUDIO VDD VGND audio_buffer_s3',self.b['product_detector_s3'])
 def test_silicon_has_physical_passives_and_no_ideal_actives(self):
  for name,body in self.b.items():
   if name in ('tt_analog_path','can_42if104','can_42if106'):continue
   self.assertNotRegex(body.split('\n',1)[1],r'(?m)^[RCLBEFGH]\S*\s')
   for line in body.splitlines():
    z=line.split()
    if 'stage03_res' in z:self.assertEqual(z[3],'VGND',line);self.assertIn('RVAL=',line)
    if 'stage03_cap' in z:self.assertIn('CVAL=',line)
 def test_area_counts_hierarchy_without_board_or_pads(self):
  rows=area.inventory(self.text,self.p);report=area.report(rows)
  self.assertTrue(50<report['capacitance_pf']<100)
  self.assertTrue(all('XP0' not in r['instance'] for r in rows))
  self.assertTrue(all(r['length_um']>0 for r in rows))
 def test_station_selection_and_mutually_isolated_gui_files(self):
  p=self.p;s=sim.stimulus('three','low',json.loads((ROOT/'config/rf_signals.json').read_text()))
  self.assertEqual(s['FLO'],1435000)
  f=sim.includes(p,s,{'kind':'installed','path':'/pdk/sky130.lib.spice'},'quick',gui=True)
  self.assertTrue(all(n.startswith('stage03_') or n=='.spiceinit' for n in f))
  self.assertIn('plot v(audio)',f['stage03_control.inc'])
 def test_feedback_compensation_and_output_polarity(self):
  b=self.b['audio_buffer_s3'];self.assertIn('XI1 n1 INM',b);self.assertIn('XI2 n2 INP',b)
  self.assertIn('XOUTN OUT n2 VGND VGND',b);self.assertIn('XOUTP OUT pb VDD VDD',b)
  self.assertIn('stage03_cap CVAL={CCOMP}',b)

if __name__=='__main__':unittest.main()
