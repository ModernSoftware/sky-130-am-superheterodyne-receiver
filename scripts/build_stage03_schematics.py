"""Authoring aid for Stage 03; does not rewrite the retained Stage 01/02 drawings."""
from pathlib import Path
import re
from schematic_utils import Sch,symbol,XD

# Physical passives retain familiar resistor/capacitor graphics and explicit substrate pin.
def passive_symbol(name,kind):
 param='RVAL' if kind=='r' else 'CVAL'
 t='v {xschem version=3.4.4 file_version=1.2}\nG {}\n'
 t+=f'K {{type=primitive\nformat="X@name @pinlist {name} {param}=@value"\ntemplate="name={kind.upper()}1 value=1{ "k" if kind=="r" else "p"}"\n}}\nV {{}}\nS {{}}\nE {{}}\n'
 t+='L 4 0 -30 0 -20 {}\nL 4 0 20 0 30 {}\n'
 if kind=='r':
  pts=[(0,-20),(-7,-15),(7,-5),(-7,5),(7,15),(0,20)]
  for (x,y),(u,v) in zip(pts,pts[1:]):t+=f'L 4 {x} {y} {u} {v} {{}}\n'
  t+='L 4 10 0 40 0 {}\n'
 else:t+='L 4 0 -20 0 -5 {}\nL 4 -12 -5 12 -5 {}\nL 4 -12 5 12 5 {}\nL 4 0 5 0 20 {}\n'
 t+='B 5 -2.5 -32.5 2.5 -27.5 {name=P dir=inout}\nB 5 -2.5 27.5 2.5 32.5 {name=N dir=inout}\n'
 if kind=='r':t+='B 5 37.5 -2.5 42.5 2.5 {name=SUB dir=inout}\n'
 t+='T {@name} 15 -25 0 0 .2 .2 {}\nT {@value} 15 5 0 0 .2 .2 {}\n'
 (XD/(name+'.sym')).write_text(t)
passive_symbol('stage03_res','r');passive_symbol('stage03_cap','c')

def physical(t):
 """Convert only drawings of intended silicon. Pad and board drawings are untouched."""
 out=[];i=0
 for line in t.splitlines():
  m=re.match(r'C \{devices/(res|capa).sym\} ([-\d]+) ([-\d]+) (\d) (\d) ',line)
  if m:
   typ,x,y,rot,flip=m.groups();x=int(x);y=int(y);rot=int(rot)
   line=line.replace('devices/'+typ+'.sym','stage03_'+('res' if typ=='res' else 'cap')+'.sym')
   if typ=='res':
    # Xschem rotation: 1 rotates the local substrate-right pin downwards.
    dx,dy=[(40,0),(0,40),(-40,0),(0,-40)][rot]
    out.append(f'C {{devices/lab_pin.sym}} {x+dx} {y+dy} 0 0 {{name=bulk_s3_{i} lab=VGND}}');i+=1
  out.append(line)
 return '\n'.join(out)+'\n'

def copy(old,new,replace=()):
 for ext in ('sch','sym'):
  t=(XD/(old+'.'+ext)).read_text()
  for a,b in replace:t=t.replace(a,b)
  if ext=='sch':t=physical(t)
  (XD/(new+'.'+ext)).write_text(t)

def mos(s,n,x,y,w,l,p=False,m=1,flip=0):
 model='pfet' if p else 'nfet'
 props=f'spiceprefix=X model=sky130_fd_pr__{model}_01v8 w={w} l={l} m={m} extra="ad={float(w)*.29:g} as={float(w)*.29:g} pd={2*(float(w)+.29):g} ps={2*(float(w)+.29):g} nf=1"'
 s.comp('devices/pmos4' if p else 'devices/nmos4',n,x,y,props,flip=flip)

def finish(s,name):s.save(name);(XD/(name+'.sch')).write_text(physical((XD/(name+'.sch')).read_text()))

copy('rf_mixer','rf_mixer_s3',[('R/C values are provisional ideal silicon passives.','R/C use SKY130 MIM and poly models; geometry is provisional.')])
copy('rf_mixer','if_product_s3',[('RF mixer','IF product detector'),('Balanced MOS RF','Balanced MOS IF'),('CMIXIN','CDMIXIN'),('CVMIX','CDVMIX'),('RMIX','RDMIX'),('R/C values are provisional ideal silicon passives.','R/C use SKY130 MIM and poly models; geometry is provisional.')])
# Capacitive attenuation keeps the product detector input pair linear at larger IF swings.
s=(XD/'if_product_s3.sch').read_text();s+='\nC {stage03_cap.sym} 500 720 0 0 {name=CSH value=\\{CDSH\\} m=1}\nN 500 500 500 690 {}\nN 500 750 500 980 {}\n';(XD/'if_product_s3.sch').write_text(s)
# Reuse the two limiter phases directly: the product mixer needs no extra inverter pair.
s=(XD/'if_product_s3.sch').read_text()
a=s.index('C {devices/ipin.sym} 1720 100');b=s.index('T {OUT is one loaded mixer output',a)
s=s[:a]+"C {devices/ipin.sym} 1720 100 0 0 {name=phase_a lab=lo_a}\nN 1720 100 1840 100 {}\nC {devices/lab_pin.sym} 1840 100 0 1 {name=phase_alab lab=lo_a}\nC {devices/ipin.sym} 1720 220 0 0 {name=phase_b lab=lo_b}\nN 1720 220 1840 220 {}\nC {devices/lab_pin.sym} 1840 220 0 1 {name=phase_blab lab=lo_b}\n"+s[b:]
s=s.replace('self-contained bias and complementary LO drive','self-contained bias; two carrier phases arrive from the limiter').replace('No ideal multiplier or external bias source. LO source is a test fixture at the chip pin.','No ideal multiplier or external bias source. Carrier phases are generated inside the chip.').replace('Only RF and LO cross the chip boundary.','All product-detector signal connections remain inside the chip.')
(XD/'if_product_s3.sch').write_text(s)
symbol('if_product_s3',[('RF',-140,-40,'in'),('lo_a',-140,50,'in'),('lo_b',-140,90,'in'),('OUT',140,0,'out'),('VDD',0,-130,'inout'),('VGND',0,150,'inout')],['B 4 -100 -90 100 120 {}','L 4 -140 -40 -100 -40 {}','L 4 -140 50 -100 50 {}','L 4 -140 90 -100 90 {}','L 4 100 0 140 0 {}','L 4 0 -130 0 -90 {}','L 4 0 120 0 150 {}','T {@name} -90 -165 0 0 .25 .25 {}','T {IF} -90 -55 0 0 .24 .24 {}','T {A} -90 35 0 0 .24 .24 {}','T {B} -90 75 0 0 .24 .24 {}','T {MOS\nproduct} -25 -20 0 0 .3 .3 {}'])
copy('cmos_gain_cell','cmos_gain_s3');copy('pin_gain_cell','pin_gain_s3')

# Carrier limiter: AC bias is independent of IF-stage bias; faster core MOS inverters.
s=Sch();s.text(30,-240,'Carrier-only branch: self-biased limiter, then restoring inverter',.4)
s.pin(20,0,'IN','ipin');s.wire((20,0),(70,0));s.two('capa','CLIM',100,0,'CLIM',1);s.wire((130,0),(240,0));s.comp('lo_buffer','XL1',300,0)
s.wire((360,0),(540,0));s.comp('lo_buffer','XL2',600,0);s.wire((660,0),(800,0));s.pin(800,0,'OUT','opin');s.wire((420,0),(420,100),(800,100));s.pin(800,100,'FIRST','opin')
s.wire((180,0),(180,-150),(270,-150));s.two('res','RFB',300,-150,'RLIM',1);s.wire((330,-150),(420,-150),(420,0))
s.pin(300,-60,'VDD');s.lab(600,-60,'VDD');s.pin(300,60,'VGND');s.lab(600,60,'VGND')
s.text(30,150,'The AM amplitude follows a separate path to the product detector.\nLimiting here does not replace the linear IF signal path.',.28);finish(s,'carrier_limiter_s3')
symbol('carrier_limiter_s3',[('IN',-100,0,'in'),('OUT',100,0,'out'),('FIRST',100,35,'out'),('VDD',0,-70,'inout'),('VGND',0,70,'inout')],['B 4 -70 -40 70 40 {}','L 4 -100 0 -70 0 {}','L 4 70 0 100 0 {}','L 4 0 -70 0 -40 {}','L 4 0 40 0 70 {}','T {@name} -70 -105 0 0 .25 .25 {}','L 4 70 35 100 35 {}','T {Carrier\nphases} -55 -25 0 0 .28 .28 {}'])

# Two-stage compensated amplifier, unity feedback is connected in its parent.
s=Sch();s.text(20,-350,'Audio buffer: differential input + Miller-compensated common-source output',.4)
s.text(20,-290,'Negative input feedback is wired by the parent. Output goes through the existing pad RC.\nParallel output fingers stay within the SKY130 model geometry bins.',.27)
# Bias rail and replica current branches.
s.wire((100,-200),(1600,-200));s.pin(800,-200,'VDD');s.wire((100,550),(1600,550));s.pin(800,550,'VGND')
s.two('res','RREF',100,-90,'RBUF');s.wire((100,-200),(100,-120));s.wire((100,-60),(100,150));mos(s,'BN',80,180,4,2)
s.wire((60,180),(30,180),(30,20),(100,20));s.lab(100,20,'nb');s.wire((100,210),(100,550));s.lab(100,180,'VGND',1)
mos(s,'BP',300,-90,4,2,True);s.wire((320,-120),(320,-200));s.wire((320,-60),(320,150));s.wire((280,-90),(250,-90),(250,20),(320,20));s.lab(320,20,'pb');s.lab(320,-90,'VDD',1)
mos(s,'BPULL',300,180,4,2);s.lab(280,180,'nb');s.lab(320,180,'VGND',1);s.wire((320,210),(320,550))
# NMOS differential pair, PMOS current-mirror load.
mos(s,'I1',600,200,20,2);mos(s,'I2',1000,200,20,2,flip=1)
s.pin(500,200,'INM','ipin');s.wire((500,200),(580,200));s.pin(1120,200,'INP','ipin');s.wire((1020,200),(1120,200))
s.lab(620,200,'VGND',1);s.lab(980,200,'VGND')
s.wire((620,230),(620,350),(980,350),(980,230));s.wire((800,350),(800,400));mos(s,'TAIL',780,430,8,2);s.lab(760,430,'nb');s.lab(800,430,'VGND',1);s.wire((800,460),(800,550))
mos(s,'L1',600,-90,20,2,True);mos(s,'L2',1000,-90,20,2,True,flip=1)
for x in (620,980):s.wire((x,-120),(x,-200));s.wire((x,-60),(x,170));s.lab(x,-90,'VDD')
s.wire((580,-90),(540,-90),(540,30),(620,30));s.wire((540,30),(540,90),(1060,90),(1060,-90),(1020,-90));s.lab(620,30,'n1');s.lab(980,30,'n2')
# Large output devices as explicit parallel instances, m=5 and 7.
mos(s,'OUTP',1480,-90,20,2,True,m=7);s.lab(1460,-90,'pb');s.lab(1500,-90,'VDD',1);s.wire((1500,-120),(1500,-200))
mos(s,'OUTN',1480,430,20,1,m=5);s.lab(1500,430,'VGND',1);s.wire((1500,460),(1500,550));s.wire((1460,430),(1300,430),(1300,130),(980,130))
s.wire((1500,-60),(1500,400));s.wire((1500,200),(1700,200));s.pin(1700,200,'OUT','opin')
s.two('res','RCOMP',1180,0,'RZ',1);s.wire((980,0),(1150,0));s.wire((1210,0),(1290,0));s.two('capa','CCOMP',1320,0,'CCOMP',1);s.wire((1350,0),(1500,0));finish(s,'audio_buffer_s3')
symbol('audio_buffer_s3',[('INP',-120,-40,'in'),('INM',-120,40,'in'),('OUT',120,0,'out'),('VDD',0,-100,'inout'),('VGND',0,100,'inout')],['L 4 -80 -70 -80 70 {}','L 4 -80 -70 80 0 {}','L 4 -80 70 80 0 {}','L 4 -120 -40 -80 -40 {}','L 4 -120 40 -80 40 {}','L 4 80 0 120 0 {}','L 4 0 -100 0 -35 {}','L 4 0 35 0 100 {}','T {+} -75 -55 0 0 .3 .3 {}','T {-} -75 25 0 0 .3 .3 {}','T {@name} -80 -140 0 0 .25 .25 {}','T {Audio} -45 -12 0 0 .25 .25 {}'])
# Detector and lowpass chain.
s=Sch();s.text(20,-340,'Quasi-synchronous AM detector: limited carrier × linear IF, then audio low-pass and buffer',.4)
s.comp('if_product_s3','XPRODUCT',250,0);s.pin(20,-40,'SIG','ipin');s.wire((20,-40),(110,-40));s.pin(20,90,'CARRIER','ipin');s.wire((20,90),(110,90));s.pin(20,50,'FIRST','ipin');s.wire((20,50),(110,50))
s.pin(250,-130,'VDD');s.pin(250,150,'VGND');s.wire((390,0),(470,0));s.lab(420,0,'raw');s.two('res','RLP1',500,0,'RDLP',1);s.wire((530,0),(750,0));s.two('res','RLP2',780,0,'RDLP',1);s.wire((810,0),(1080,0))
for n,x in [('1',620),('2',880)]:
 s.two('capa','CLP'+n,x,130,'CDLP');s.wire((x,0),(x,100));s.wire((x,160),(x,280));s.lab(x,0,'lp'+n)
s.wire((620,280),(1000,280));s.lab(620,280,'VGND');s.two('res','RSHUNT',1000,130,'2*RDLP');s.wire((1000,0),(1000,100));s.wire((1000,160),(1000,280))
s.comp('audio_buffer_s3','XBUF',1200,40);s.lab(1200,-60,'VDD');s.lab(1200,140,'VGND');s.wire((1320,40),(1480,40));s.pin(1480,40,'AUDIO','opin');s.wire((1080,80),(1100,80),(1100,340),(1380,340),(1380,40));finish(s,'product_detector_s3')
symbol('product_detector_s3',[('SIG',-130,-40,'in'),('CARRIER',-130,40,'in'),('FIRST',-130,80,'in'),('AUDIO',130,0,'out'),('VDD',0,-120,'inout'),('VGND',0,120,'inout')],['B 4 -100 -90 100 90 {}','L 4 -130 -40 -100 -40 {}','L 4 -130 40 -100 40 {}','L 4 -130 80 -100 80 {}','L 4 100 0 130 0 {}','L 4 0 -120 0 -90 {}','L 4 0 90 0 120 {}','T {@name} -90 -155 0 0 .25 .25 {}','T {IF} -90 -55 0 0 .23 .23 {}','T {B} -90 25 0 0 .23 .23 {}','T {A} -90 65 0 0 .23 .23 {}','T {Product\n+ LPF\n+ buffer} -35 -25 0 0 .25 .25 {}'])
# Rebuild IF chain with bounded second-booster gain and separate carrier branch.
s=Sch();s.text(20,-300,'Stage 03 IF: three external transformer nodes, linear IF gain, carrier-derived product detector',.4)
s.pin(20,0,'RF_TEST','ipin');s.wire((20,0),(70,0));s.two('capa','CIN',100,0,'CINT',1);s.wire((130,0),(240,0));s.comp('cmos_gain_s3','XGAIN1',300,0);s.wire((360,0),(500,0));s.pin(500,0,'IF_DRIVE','opin')
s.wire((180,0),(180,-150),(270,-150));s.two('res','RFB1',300,-150,'RFEED',1);s.wire((330,-150),(430,-150),(430,0));s.pin(300,-60,'VDD');s.pin(300,60,'VGND')
s.pin(650,0,'LO_RESERVED');s.wire((650,0),(710,0));s.nc(710,0)
s.pin(20,500,'IF_RETURN','ipin');s.wire((20,500),(240,500));s.comp('pin_gain_s3','XGAIN2',300,500);s.wire((360,500),(570,500));s.pin(460,500,'IF_OUT')
s.wire((180,500),(180,320),(270,320));s.two('res','RFB2',300,320,'RFEED',1);s.wire((330,320),(460,320),(460,500))
s.two('capa','CIF',600,500,'CI',1);s.wire((630,500),(740,500));s.comp('if_booster','XBOOST1',800,500);s.wire((860,500),(1070,500));s.lab(920,500,'boost1')
s.wire((680,500),(680,320),(770,320));s.two('res','RBOOST1',800,320,'RG',1);s.wire((830,320),(960,320),(960,500))
s.two('capa','CGAIN',1100,500,'CI',1);s.wire((1130,500),(1170,500));s.two('res','RGAIN',1200,500,'RGAIN',1);s.wire((1230,500),(1340,500));s.comp('if_booster','XBOOST2',1400,500);s.wire((1460,500),(1710,500));s.lab(1540,500,'det_in')
s.wire((1280,500),(1280,320),(1370,320));s.two('res','RBOOST2',1400,320,'RGBACK',1);s.wire((1430,320),(1560,320),(1560,500))
for x in (300,800,1400):s.lab(x,440,'VDD');s.lab(x,560,'VGND')
# Resistive-feedback inverter isolates linear IF from product-mixer reverse injection.
s.two('res','RISIN',1740,500,'RISO',3);s.wire((1770,500),(1840,500));s.comp('cmos_gain_s3','XISOBUF',1900,500);s.wire((1960,500),(2670,500));s.lab(2080,500,'isolated')
s.wire((1800,500),(1800,320),(1870,320));s.two('res','RISFB',1900,320,'RISO',1);s.wire((1930,320),(2020,320),(2020,500));s.lab(1900,440,'VDD');s.lab(1900,560,'VGND')
s.wire((1600,500),(1600,800),(1710,800));s.comp('carrier_limiter_s3','XLIMIT',1810,800);s.wire((1910,800),(2480,800),(2480,580),(2670,580));s.wire((1910,835),(2540,835),(2540,620),(2670,620))
s.comp('product_detector_s3','XDET',2800,540);s.wire((2930,540),(3070,540));s.pin(3070,540,'AUDIO','opin')
s.lab(1810,730,'VDD');s.lab(1810,870,'VGND');s.lab(2480,800,'limited');s.lab(2540,835,'limiter_first');s.lab(2800,420,'VDD');s.lab(2800,660,'VGND');finish(s,'receiver_if_s3')
(XD/'receiver_if_s3.sym').write_text((XD/'receiver_core.sym').read_text().replace('IF filter\n+ gain\n+ detector\n+ audio','IF filter\n+ limiter\n+ product\n+ audio'))
# Top-level board, TT chip shape, and per-pin RC stay the same.
for old,new,repls in [
 ('receiver_rf_core','receiver_stage03_core',[('rf_mixer.sym','rf_mixer_s3.sym'),('receiver_core.sym','receiver_if_s3.sym'),('Stage 02 silicon: MOS mixer -> unchanged Stage 01 IF and detector','Stage 03 silicon: RF mixer -> IF gain -> product detector -> buffered audio')]),
 ('receiver_rf_chip','receiver_stage03_chip',[('receiver_rf_core.sym','receiver_stage03_core.sym')]),
 ('receiver_rf_tb','receiver_stage03_tb',[('receiver_rf_chip.sym','receiver_stage03_chip.sym'),('Stage 02','Stage 03'),('rf_params.inc','stage03_params.inc'),('rf_signals.inc','stage03_signals.inc'),('rf_models.inc','stage03_models.inc'),('rf_control.inc','stage03_control.inc'),('run_stage02.py','run_stage03.py')])]:
 for ext in ('sch','sym'):
  p=XD/(old+'.'+ext)
  if not p.exists():continue
  t=p.read_text()
  for a,b in repls:t=t.replace(a,b)
  t=t.replace('Stage 02: RF mixer + IF + audio','Stage 03: gain / detector / bias')
  (XD/(new+'.'+ext)).write_text(t)
print('Stage 03 drawings written; all Stage 01/02 source drawings preserved.')
