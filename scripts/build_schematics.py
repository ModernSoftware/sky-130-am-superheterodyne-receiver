"""Authoring aid: recreate this stage's wired Xschem drawings (overwrites manual drawing edits).
Normal simulation uses the checked-in drawings/netlists and never calls this script.
"""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];XD=ROOT/'xschem'
HEAD='v {xschem version=3.4.4 file_version=1.2}\nG {}\nK {}\nV {}\nS {}\nE {}\n'
class Sch:
 def __init__(self):self.a=[HEAD];self.i=0
 def text(self,x,y,t,size=.3):self.a.append(f'T {{{t}}} {x} {y} 0 0 {size} {size} {{}}')
 def comp(self,sym,name,x,y,props='',rot=0,flip=0):self.a.append(f'C {{{sym}.sym}} {x} {y} {rot} {flip} {{name={name} {props}}}')
 def wire(self,*pts):
  for (x,y),(a,b) in zip(pts,pts[1:]):self.a.append(f'N {x} {y} {a} {b} {{}}')
 def lab(self,x,y,t,flip=0):
  self.i+=1;self.comp('devices/lab_pin',f'l{self.i}',x,y,'lab='+t,flip=flip)
 def pin(self,x,y,t,kind='iopin'):
  self.i+=1;self.comp('devices/'+kind,f'p{self.i}',x,y,'lab='+t)
 def ground(self,x,y):
  self.i+=1;self.comp('devices/gnd',f'g{self.i}',x,y,'lab=0')
 def nc(self,x,y):
  self.i+=1;self.comp('devices/noconn',f'nc{self.i}',x,y)
 def two(self,typ,name,x,y,val,rot=0):self.comp('devices/'+typ,name,x,y,'value=\\{'+val+'\\} m=1',rot)
 def code(self,name,x,y,t):self.comp('devices/code_shown',name,x,y,'only_toplevel=false value="'+t.replace('{','\\{').replace('}','\\}')+'"')
 def save(self,name):(XD/(name+'.sch')).write_text('\n'.join(self.a)+'\n')

def symbol(name,ports,body,ic=False):
 # ports are ordered electrical terminals. Their graphical placement is not a package footprint.
 s=['v {xschem version=3.4.4 file_version=1.2}','G {}',
    'K {type=subcircuit\nformat="'+('X@name' if ic else '@name')+' @pinlist @symname"\ntemplate="name='+('IC1' if name=='receiver_chip' else 'T1' if ic else 'X1')+'"}','V {}','S {}','E {}']+body
 for pin,x,y,direction in ports:s.append(f'B 5 {x-2.5} {y-2.5} {x+2.5} {y+2.5} {{name={pin} dir={direction}}}')
 # Use four lines rather than layer-4 boxes: some Xschem themes fill boxes.
 outline=[]
 for line in s:
  if line.startswith('B 4 '):
   _,layer,x1,y1,x2,y2,_=line.split()
   outline.extend([f'L 4 {x1} {y1} {x2} {y1} {{}}',f'L 4 {x2} {y1} {x2} {y2} {{}}',f'L 4 {x2} {y2} {x1} {y2} {{}}',f'L 4 {x1} {y2} {x1} {y1} {{}}'])
  else:outline.append(line)
 (XD/(name+'.sym')).write_text('\n'.join(outline)+'\n')

# Booster devices use smaller dimensions than the first IF gain cell.
boost=(XD/'cmos_gain_cell.sch').read_text().replace('WN','WB').replace('WP','WBP').replace('LMOS','LB')
(XD/'if_booster.sch').write_text(boost)
(XD/'if_booster.sym').write_text((XD/'cmos_gain_cell.sym').read_text())

# Can-shaped transformer symbols; electrical pin positions intentionally differ from PCB footprints.
for num in (104,106):
 body=['B 4 -80 -60 80 60 {}','L 4 -80 -60 -40 -100 {}','L 4 -40 -100 120 -100 {}',
       'L 4 120 -100 80 -60 {}','L 4 120 -100 120 20 {}','L 4 120 20 80 60 {}',
       'A 4 20 -80 18 0 360 {}','L 4 7 -80 33 -80 {}','T {@name} 90 -140 0 0 0.4 0.4 {}',
       f'T {{42IF{num}}} -60 -10 0 0 0.28 0.28 {{}}','T {455 kHz} -55 20 0 0 0.25 0.25 {}']
 ports=[]
 for pin,x,y,ex,ey in [('P1',-140,-30,-80,-30),('P2',-140,30,-80,30),('P3',-140,90,-80,60),('S4',160,-30,120,-30),('S6',160,90,120,20)]:
  body.append(f'L 4 {x} {y} {ex} {ey} {{}}');body.append(f'T {{{dict(P1="1",P2="2",P3="3",S4="4",S6="6")[pin]}}} {x+8 if x<0 else x-22} {y-20} 0 0 0.23 0.23 {{}}');ports.append((pin,x,y,'inout'))
 # Use the T1 instance label while emitting XT1 in SPICE.
 symbol(f'can_42if{num}',ports,body,ic=True)
 (XD/f'can_42if{num}.sch').write_text((XD/f'xicon_42if{num}.sch').read_text())

# Detector + line-level output follower, with actual connected wires.
s=Sch();s.text(40,-250,'NMOS envelope detector, RC audio low-pass, PMOS output follower',.42)
s.text(40,-200,'All MOS devices are SKY130. R/C are intended on chip; ideal placeholders until PDK/passive layout stage.\nAudio is DC-biased and intended for a high-impedance load, not an 8-ohm speaker.',.25)
s.pin(80,0,'IN','ipin');s.wire((80,0),(260,0))
s.comp('devices/nmos4','MDET',280,0,'spiceprefix=X model=sky130_fd_pr__nfet_01v8 w=\\{WD\\} l=\\{LDDET\\} m=1 extra="ad=\\{WD*.29\\} as=\\{WD*.29\\} pd=\\{2*(WD+.29)\\} ps=\\{2*(WD+.29)\\} nf=1"')
s.wire((300,-30),(300,-120),(1140,-120));s.pin(700,-120,'VDD')
s.wire((300,0),(350,0),(350,40));s.lab(350,40,'VGND')
s.wire((300,30),(300,160),(710,160));s.lab(390,160,'env')
s.wire((300,160),(300,220));s.two('res','RDET',300,250,'RDET')
s.wire((480,160),(480,220));s.two('capa','CDET',480,250,'CDET')
s.two('res','RLP',740,160,'RLP',1);s.wire((770,160),(1100,160));s.lab(920,160,'lp')
s.wire((920,160),(920,220));s.two('capa','CLP',920,250,'CLP')
s.comp('devices/pmos4','MAUDIO',1120,160,'spiceprefix=X model=sky130_fd_pr__pfet_01v8 w=\\{WAUDIO\\} l=\\{LAUDIO\\} m=1 extra="ad=\\{WAUDIO*.29\\} as=\\{WAUDIO*.29\\} pd=\\{2*(WAUDIO+.29)\\} ps=\\{2*(WAUDIO+.29)\\} nf=1"')
s.wire((1140,160),(1240,160));s.lab(1240,160,'VDD',1)
s.two('res','RAUD',1140,-90,'ROUT');s.wire((1140,-60),(1140,130));s.wire((1140,0),(1370,0));s.pin(1370,0,'AUDIO','opin')
s.wire((300,280),(300,360),(1140,360),(1140,190));s.wire((480,280),(480,360));s.wire((920,280),(920,360));s.pin(700,360,'VGND')
s.save('envelope_detector')
symbol('envelope_detector',[('IN',-100,0,'in'),('AUDIO',100,0,'out'),('VDD',0,-80,'inout'),('VGND',0,80,'inout')],
 ['B 4 -70 -50 70 50 {}','L 4 -100 0 -70 0 {}','L 4 70 0 100 0 {}','L 4 0 -80 0 -50 {}','L 4 0 50 0 80 {}','T {@name} -70 -110 0 0 0.28 0.28 {}','T {Envelope\n+ audio} -60 -25 0 0 0.25 0.25 {}'])

# Silicon core. Signal connections are wires; labels identify probes and power only.
s=Sch();s.text(30,-390,'Stage 01 silicon core: IF gain/filter interfaces -> IF gain -> envelope detector -> audio',.4)
s.text(30,-330,'RF_TEST bypasses the future RF mixer in this stage. LO_RESERVED is unused.\nNo behavioral rectifier, ideal amplifier, external bias generator or extra analog package pin is hidden here.',.25)
s.pin(70,0,'RF_TEST','ipin');s.wire((70,0),(150,0));s.two('capa','CIN',180,0,'CINT',1);s.wire((210,0),(290,0))
s.comp('cmos_gain_cell','XGAIN1',350,0);s.wire((410,0),(630,0));s.pin(630,0,'IF_DRIVE','opin')
s.two('res','RFB1',350,-160,'RFEED',1);s.wire((240,0),(240,-160),(320,-160));s.wire((380,-160),(500,-160),(500,0))
s.lab(350,-60,'VDD');s.lab(350,60,'VGND')
s.pin(850,0,'LO_RESERVED');s.wire((850,0),(920,0));s.nc(920,0)
s.pin(1100,0,'VDD');s.pin(1250,0,'VGND')
s.pin(70,500,'IF_RETURN','ipin');s.wire((70,500),(290,500));s.comp('pin_gain_cell','XGAIN2',350,500)
s.wire((410,500),(620,500));s.pin(500,500,'IF_OUT')
s.two('res','RFB2',350,320,'RFEED',1);s.wire((220,500),(220,320),(320,320));s.wire((380,320),(500,320),(500,500))
s.lab(350,440,'VDD');s.lab(350,560,'VGND')
s.two('capa','CIF',650,500,'CI',1);s.wire((680,500),(790,500));s.comp('if_booster','XBOOST1',850,500)
s.wire((910,500),(1070,500));s.lab(960,500,'boost1')
s.two('res','RBOOST1',850,320,'RG',1);s.wire((740,500),(740,320),(820,320));s.wire((880,320),(980,320),(980,500))
s.lab(850,440,'VDD');s.lab(850,560,'VGND')
s.two('capa','CGAIN',1100,500,'CI',1);s.wire((1130,500),(1240,500));s.comp('if_booster','XBOOST2',1300,500)
s.wire((1360,500),(1530,500));s.lab(1420,500,'det_in')
s.two('res','RBOOST2',1300,320,'RG',1);s.wire((1190,500),(1190,320),(1270,320));s.wire((1330,320),(1440,320),(1440,500))
s.lab(1300,440,'VDD');s.lab(1300,560,'VGND')
s.comp('envelope_detector','XDET',1630,500);s.wire((1730,500),(1870,500));s.pin(1870,500,'AUDIO','opin');s.lab(1630,420,'VDD');s.lab(1630,580,'VGND')
s.text(70,690,'The two additional IF gain cells provide sufficient swing for the MOS envelope detector.\nTheir input loading and the detector nonlinearity are included in the complete transistor simulation.\nRFEED, RG, CIN, CI and the detector/audio R/C are intended silicon components; PDK layouts remain future work.',.28)
s.save('receiver_core')
ports=[];body=['B 4 -150 -70 150 870 {}','T {@name} -100 -120 0 0 0.35 0.35 {}','T {IF filter\n+ gain\n+ detector\n+ audio} -30 160 0 0 0.32 0.32 {}']
for i,n in enumerate(('RF_TEST','LO_RESERVED','AUDIO','IF_DRIVE','IF_RETURN','IF_OUT')):
 y=i*160;ports.append((n,-220,y,{'RF_TEST':'in','IF_RETURN':'in','IF_DRIVE':'out','AUDIO':'out'}.get(n,'inout')));body.extend([f'L 4 -220 {y} -150 {y} {{}}',f'T {{{n}}} -140 {y-15} 0 0 0.23 0.23 {{}}'])
ports += [('VDD',0,-140,'inout'),('VGND',0,940,'inout')];body += ['L 4 0 -140 0 -70 {}','L 4 0 870 0 940 {}']
symbol('receiver_core',ports,body)

# Chip wrapper includes a path model for every analog signal.
s=Sch();s.text(30,-330,'IC1: all six analog pad/switch RC models + the silicon core',.42)
s.text(30,-270,'The RC paths model the TinyTapeout connection; they are not six extra RC networks to fabricate.\nDescend into XCORE for the silicon circuit, then into gain/detector blocks for transistor wiring.',.27)
s.comp('receiver_core','XCORE',850,0)
for i,n in enumerate(('rf_test','lo_reserved','audio_core','if_drive','if_return','if_out')):
 y=i*160;s.pin(60,y,f'io_a{i}');s.wire((60,y),(240,y));s.comp('tt_analog_path',f'XP{i}',300,y)
 s.wire((360,y),(630,y));s.lab(500,y,n);s.lab(300,y+60,'VGND')
s.pin(1100,-140,'VDD');s.wire((850,-140),(1100,-140))
s.pin(1100,940,'VGND');s.wire((850,940),(1100,940));s.save('receiver_chip')
ports=[];body=['B 4 -600 -200 600 200 {}','T {@name} -50 -270 0 0 0.55 0.55 {}',
 'A 4 0 -70 70 0 360 {}','T {TT} -45 -110 0 0 0.8 0.8 {}','T {SKY130 AM receiver} -230 30 0 0 0.4 0.4 {}','T {Stage 01: IF + detector} -230 80 0 0 0.32 0.32 {}']
for i,x in enumerate((-400,-240,-80,80,240,400)):
 ports.append((f'io_a{i}',x,260,'inout'));body += [f'L 4 {x} 200 {x} 260 {{}}',f'T {{io_a{i}}} {x-34} 160 0 0 0.3 0.3 {{}}']
ports += [('VDD',-680,-100,'inout'),('VGND',-680,100,'inout')];body += ['L 4 -680 -100 -600 -100 {}','L 4 -680 100 -600 100 {}','T {VDD} -590 -115 0 0 0.3 0.3 {}','T {GND} -590 85 0 0 0.3 0.3 {}']
symbol('receiver_chip',ports,body,ic=True)

# Board testbench, shared by AC and every AM stimulus selected in the include file.
s=Sch();s.text(30,-300,'455 kHz IF + MOS demodulator: external passive board and one TinyTapeout IC',.43)
s.text(30,-240,'Stage 01: inject IF at io_a0 (future RF input). io_a1 is tied low while its LO circuit is absent.\nio_a2 = DC-biased audio; io_a3/4 = IF drive/return; io_a5 = tuned load. All silicon is inside IC1.',.28)
s.comp('receiver_chip','IC1',800,0)
# VDD and ground on separate dedicated pins.
s.two('vsource','VSUPPLY',50,0,'VDDVAL');s.wire((50,-30),(50,-100),(120,-100));s.wire((50,30),(50,100),(120,100));s.ground(50,100)
# Input is a biased test generator, not a station-selecting RF front end.
s.comp('devices/bsource','BSTIM',80,500,'VAR=V FUNC="VDDVAL/2+amwave(A_LOW,M_LOW,FC_LOW,FM_LOW,time)+amwave(A_WANTED,M_WANTED,FC_WANTED,FM_WANTED,time)+amwave(A_HIGH,M_HIGH,FC_HIGH,FM_HIGH,time)" hide_texts=true')
s.wire((80,470),(80,350),(220,350));s.two('res','RSRC',250,350,'RSOURCE',1);s.wire((280,350),(400,350),(400,260));s.lab(80,350,'src');s.lab(400,310,'rf_test')
s.wire((80,530),(80,570));s.ground(80,570);s.text(30,610,'IF test source\nDC bias = VDD/2',.24)
s.wire((560,260),(560,300));s.ground(560,300)
s.wire((720,260),(720,330));s.two('res','RLOAD',720,360,'AUDIOLOAD');s.wire((720,390),(720,410));s.ground(720,410);s.lab(720,300,'audio')
# Chip drive to first transformer tap, through external DC-blocking capacitor.
s.wire((880,260),(880,480),(250,480),(250,620));s.two('capa','CB1',250,650,'CBLOCK');s.wire((250,680),(250,810),(510,810))
# Return and last resonant load each use their own chip connection.
s.wire((1040,260),(1040,430),(1570,430),(1570,570));s.two('capa','CLINK',1570,600,'CBLOCK');s.wire((1570,630),(1570,750),(1460,750))
s.wire((1200,260),(1200,350),(1800,350),(1800,420));s.two('capa','CB3',1800,450,'CBLOCK');s.wire((1800,480),(1800,560),(1800,750),(1810,750))
for name,x,num in [('T1',650,104),('T2',1300,106),('T3',1950,104)]:s.comp(f'can_42if{num}',name,x,780)
s.wire((510,750),(500,750),(500,560),(795,560));s.two('capa','CC1',825,560,'CCOUP',1);s.wire((855,560),(1150,560),(1150,750),(1160,750))
s.lab(500,560,'tank_a');s.lab(1150,560,'tank_b');s.lab(1800,560,'tank_load')
# Parallel tuning, estimated strays and damping, wired on each tank bus.
for node_x,xs,names,values in [(500,(350,450,550),('CTA','CSA','RDA'),('CTA1','CSTRAY','RDAMP')),
                              (1150,(980,1080,1180),('CTB','CSB','RDB'),('CTB1','CSTRAY','RDAMP')),
                              (1800,(1680,1760,1880),('CTL','CSL','RDL'),('CTL','CSTRAY','RDL'))]:
 s.wire((min(xs),560),(max(xs),560))
 for x,name,val in zip(xs,names,values):
  s.wire((x,560),(x,620));s.two('res' if name.startswith('R') else 'capa',name,x,650,val)
  s.wire((x,680),(x,700));s.ground(x,700)
# Transformer ground/unused terminals. These are not a PCB footprint drawing.
for x in (650,1300,1950):
 s.wire((x-140,870),(x-140,920));s.ground(x-140,920)
 s.wire((x+160,870),(x+160,920));s.ground(x+160,920)
s.nc(810,750);s.nc(1160,810);s.nc(1810,810);s.nc(2110,750)
s.text(300,1010,'External Xicon cans + alignment capacitors + coupling/blocking capacitors. Can drawings are electrical symbols, not footprints.\nT1/T3 unused secondaries and T2/T3 unused taps are intentional. T3 supplies the final resonant load through io_a5.',.27)
s.code('SETUP',40,1150,'.include receiver_params.inc\n.include receiver_signals.inc\n.include receiver_models.inc\n.temp {TEMP_C}')
s.code('CONTROL',900,1150,'.include receiver_control.inc')
s.text(40,1360,'Before netlisting/simulation: python scripts/run_stage01.py --prepare-only\nDefault GUI control shows input/IF spectra, recovered audio, and the audio spectrum after a quick transient.\nThe Python runner can run AC, reference timestep checks, tone sweeps and PVT screens without changing this drawing.',.28)
s.save('receiver_tb')

if __name__=='__main__':print('Wrote wired Xschem hierarchy and custom chip/can symbols.')
