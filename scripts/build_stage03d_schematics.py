"""Author Stage 03d current-biased IF drawings; never called by simulation.

Creates new files only; the Stage 03c experiment remains intact.
"""
import json
from schematic_utils import Sch, symbol, XD, ROOT

def mos(s,name,x,y,w,l=2,p=False,m=1):
 model='pfet' if p else 'nfet'
 s.comp('devices/pmos4' if p else 'devices/nmos4',name,x,y,
        f'spiceprefix=X model=sky130_fd_pr__{model}_01v8 w={w} l={l} m={m} extra="ad={w*.29:g} as={w*.29:g} pd={2*(w+.29):g} ps={2*(w+.29):g} nf=1"')

def resistor(s,name,x,y,value):
 s.comp('stage03_res',name,x,y,'value=\\{'+value+'\\}');s.wire((x+40,y),(x+110,y));s.lab(x+110,y,'VGND',1)

def amp(name,width,ratio,deg=False):
 s=Sch();s.text(20,-180,'Current-biased NMOS gain stage; PMOS mirror load',.38)
 s.pin(300,-100,'VDD');s.pin(300,430,'VGND');s.wire((300,-100),(300,-30));s.wire((300,300),(300,430))
 mos(s,'P',280,0,4,p=True,m=ratio);s.lab(300,0,'VDD',1)
 s.pin(60,0,'BP','ipin');s.wire((60,0),(260,0));s.wire((300,30),(300,170))
 mos(s,'N',280,200,width);s.lab(300,200,'VGND',1);s.pin(60,200,'IN','ipin');s.wire((60,200),(260,200))
 s.wire((300,100),(520,100));s.pin(520,100,'OUT','opin')
 if deg:
  s.wire((300,230),(300,240));resistor(s,'DEG',300,270,'RDEGD')
 else:s.wire((300,230),(300,300))
 s.text(20,490,'DC output-to-input feedback is wired in the parent.\nBP is generated inside the chip; no additional pad.\nThis is a current-output stage, not a low-impedance tank driver.',.25);s.save(name)
 ports=[('IN',-60,0,'in'),('OUT',60,0,'out'),('VDD',0,-60,'inout'),('VGND',0,60,'inout'),('BP',40,-60,'in')]
 body=['L 4 -40 -35 -40 35 {}','L 4 -40 -35 40 0 {}','L 4 -40 35 40 0 {}','L 4 -60 0 -40 0 {}','L 4 40 0 60 0 {}','L 4 0 -60 0 -18 {}','L 4 0 18 0 60 {}','L 4 40 -60 40 -45 {}','L 4 40 -45 10 -45 {}','L 4 10 -45 10 -12 {}','T {@name} -40 -100 0 0 .25 .25 {}','T {I-bias} -30 -12 0 0 .18 .18 {}','T {BP} 45 -65 0 0 .16 .16 {}']
 symbol(name,ports,body)

if __name__=='__main__':
 for args in [('if_drive_s3d',60,10,False),('if_pin_s3d',20,1,True),('if_boost_s3d',4,1,False),('if_isolate_s3d',20,4,False)]:amp(*args)
 s=Sch();s.text(20,-200,'Resistor-fed current reference and PMOS mirror bias',.4)
 s.text(20,-145,'Finite resistor starts current from VDD; no self-biased zero-current state.\nNot a bandgap or a constant-gm reference. Verify supply-ramp settling.',.25)
 s.pin(300,-80,'VDD');s.wire((100,-80),(550,-80));s.pin(300,400,'VGND');s.wire((100,400),(550,400))
 resistor(s,'REF',100,20,'RIFREF');s.wire((100,-80),(100,-10));s.wire((100,50),(100,170));mos(s,'N',80,200,4)
 s.wire((60,200),(30,200),(30,100),(100,100));s.wire((100,230),(100,400));s.lab(100,200,'VGND',1)
 mos(s,'P',530,20,4,p=True);s.wire((550,-10),(550,-80));s.lab(550,20,'VDD',1);s.wire((550,50),(550,170));s.wire((510,20),(470,20),(470,100),(550,100))
 mos(s,'S',530,200,4);s.wire((100,100),(230,100),(230,200),(510,200));s.wire((550,230),(550,400));s.lab(550,200,'VGND',1)
 s.wire((550,100),(700,100));s.pin(700,100,'BP','opin');s.save('if_bias_s3d')
 symbol('if_bias_s3d',[('BP',90,0,'out'),('VDD',0,-70,'inout'),('VGND',0,70,'inout')],['B 4 -60 -40 60 40 {}','L 4 60 0 90 0 {}','L 4 0 -70 0 -40 {}','L 4 0 40 0 70 {}','T {@name} -60 -105 0 0 .25 .25 {}','T {IF bias} -50 -10 0 0 .25 .25 {}'])
 t=(XD/'receiver_if_s3c.sch').read_text().replace('Stage 03c IF:', 'Stage 03d IF:')
 t=t.replace('{cmos_gain_s3.sym} 300 0','{if_drive_s3d.sym} 300 0').replace('{pin_gain_s3.sym}','{if_pin_s3d.sym}').replace('{if_booster.sym}','{if_boost_s3d.sym}').replace('{cmos_gain_s3.sym} 1900 500','{if_isolate_s3d.sym} 1900 500')
 t+='\nC {if_bias_s3d.sym} 1000 0 0 0 {name=XBIAS}\nC {devices/lab_pin.sym} 1000 -70 0 0 {name=bv lab=VDD}\nC {devices/lab_pin.sym} 1000 70 0 0 {name=bg lab=VGND}\nN 1090 0 1190 0 {}\nC {devices/lab_pin.sym} 1190 0 0 1 {name=bp lab=bp}\n'
 for i,(x,y) in enumerate([(340,-60),(340,440),(840,440),(1440,440),(1940,440)]):
  t+=f'N {x} {y} {x+30} {y} {{}}\nC {{devices/lab_pin.sym}} {x+30} {y} 0 1 {{name=ibp{i} lab=bp}}\n'
 t+='T {Shared current bias replaces inverter overlap-current bias.\nThe three tuned-node interfaces remain high impedance.} 850 130 0 0 .28 .28 {}\n'
 (XD/'receiver_if_s3d.sch').write_text(t);(XD/'receiver_if_s3d.sym').write_text((XD/'receiver_if_s3c.sym').read_text())
 for name in ['receiver_stage03c_core','receiver_stage03c_chip','receiver_stage03c_tb']:
  for ext in ['sch','sym']:
   f=XD/(name+'.'+ext)
   if f.exists():(XD/(name.replace('03c','03d')+'.'+ext)).write_text(f.read_text().replace('stage03c','stage03d').replace('receiver_if_s3c','receiver_if_s3d').replace('Stage 03c','Stage 03d'))
 board=XD/'receiver_stage03d_tb.sch'
 board.write_text(board.read_text().replace('name=CLINK value=\\{CBLOCK\\}', 'name=CLINK value=\\{CLINKVAL\\}'))
 p=json.loads((ROOT/'config/stage03c.json').read_text())|{'RIFREF':240000,'RDEGD':15000,'CLINKVAL':100e-12}
 (ROOT/'config/stage03d.json').write_text(json.dumps(p,indent=2)+'\n')
 print('Stage 03d current-biased IF drawings written.')
