"""Authoring aid for Stage 02 drawings; never invoked by simulation. Preserves Stage 01."""
from pathlib import Path
from schematic_utils import Sch, symbol, XD

def mos(s,name,x,y,w,l,pmos=False,flip=0):
 model='pfet' if pmos else 'nfet'
 p=f'spiceprefix=X model=sky130_fd_pr__{model}_01v8 w=\\{{{w}\\}} l=\\{{{l}\\}} m=1 extra="ad=\\{{{w}*.29\\}} as=\\{{{w}*.29\\}} pd=\\{{2*({w}+.29)\\}} ps=\\{{2*({w}+.29)\\}} nf=1"'
 s.comp('devices/pmos4' if pmos else 'devices/nmos4',name,x,y,p,flip=flip)

# One inverter; two instances form complementary on-chip LO drive.
s=Sch();s.text(30,-200,'SKY130 LO inverter (two instances inside the mixer)',.4)
s.pin(40,0,'IN','ipin');s.wire((40,0),(160,0),(160,-90),(200,-90));s.wire((160,0),(160,90),(200,90))
mos(s,'P',220,-90,'WLOP','LLO',True);mos(s,'N',220,90,'WLON','LLO')
s.wire((240,-60),(240,60));s.wire((240,0),(440,0));s.pin(440,0,'OUT','opin')
s.wire((240,-120),(240,-160));s.pin(240,-160,'VDD');s.wire((240,120),(240,160));s.pin(240,160,'VGND')
s.wire((240,-90),(330,-90));s.lab(330,-90,'VDD',1);s.wire((240,90),(330,90));s.lab(330,90,'VGND',1);s.save('lo_buffer')
symbol('lo_buffer',[('IN',-60,0,'in'),('OUT',60,0,'out'),('VDD',0,-60,'inout'),('VGND',0,60,'inout')],['L 4 -40 -35 -40 35 {}','L 4 -40 35 35 0 {}','L 4 35 0 -40 -35 {}','A 4 40 0 5 0 360 {}','L 4 -60 0 -40 0 {}','L 4 45 0 60 0 {}','L 4 0 -60 0 -16 {}','L 4 0 16 0 60 {}','T {@name} -45 -90 0 0 .25 .25 {}','T {LO} -25 -8 0 0 .2 .2 {}'])

s=Sch();s.text(30,-600,'Balanced MOS RF mixer: RF pair, switching quad, self-contained bias and complementary LO drive',.43)
s.text(30,-540,'No ideal multiplier or external bias source. LO source is a test fixture at the chip pin.\nCrossed output wires connect only where a junction is drawn; LO phase labels avoid long crossing gate wires.',.27)
s.wire((300,-360),(2100,-360));s.pin(1600,-360,'VDD')
# Loads and crossed differential current collection.
s.two('res','RLP',300,-230,'RMIX');s.wire((300,-360),(300,-260));s.wire((300,-200),(300,-60),(1320,-60),(1320,170))
s.wire((470,170),(470,-60));s.wire((300,-60),(100,-60));s.pin(100,-60,'OUT','opin')
s.two('res','RLN',900,-240,'RMIX');s.wire((900,-360),(900,-270));s.wire((900,-210),(900,-140),(770,-140),(770,170));s.wire((900,-140),(1020,-140),(1020,170));s.lab(900,-140,'mix_neg')
for name,x,g in [('S1',450,'lo_a'),('S2',750,'lo_b'),('S3',1000,'lo_a'),('S4',1300,'lo_b')]:
 mos(s,name,x,200,'WSW','LSW');s.wire((x-20,200),(x-50,200));s.lab(x-50,200,g)
 s.wire((x+20,200),(x+45,200),(x+45,240));s.lab(x+45,240,'VGND')
s.wire((470,230),(470,360),(770,360),(770,230));s.wire((620,360),(620,470));s.lab(620,400,'rf_d1')
s.wire((1020,230),(1020,360),(1320,360),(1320,230));s.wire((1120,360),(1120,470));s.lab(1120,400,'rf_d2')
mos(s,'RF1',600,500,'WRF','LRF');mos(s,'RF2',1140,500,'WRF','LRF',flip=1)
s.wire((620,500),(660,500));s.lab(660,500,'VGND',1);s.wire((1120,500),(1080,500));s.lab(1080,500,'VGND')
s.wire((620,530),(620,650),(1120,650),(1120,530));s.wire((870,650),(870,770));s.lab(870,650,'tail')
# RF coupling and gate bias. One RF input; the other RF gate is AC grounded by CVB.
s.pin(40,500,'RF','ipin');s.wire((40,500),(270,500));s.two('capa','CRF',300,500,'CMIXIN',1);s.wire((330,500),(580,500));s.lab(460,500,'rf_gate')
s.wire((400,500),(400,580));s.two('res','RGB',400,610,'RGMIX');s.wire((400,640),(400,670));s.lab(400,670,'vb')
s.wire((1160,500),(1700,500),(1700,600),(1900,600));s.lab(1900,600,'vb')
s.two('res','RVP',1900,530,'RVMIX');s.wire((1900,500),(1900,460));s.lab(1900,460,'VDD')
s.wire((1900,560),(1900,640));s.two('res','RVN',1900,670,'RVMIX');s.wire((1900,700),(1900,980))
s.wire((1900,600),(2100,600),(2100,720));s.two('capa','CVB',2100,750,'CVMIX');s.wire((2100,780),(2100,980))
# Resistor-fed diode-connected MOS reference and mirrored tail current.
s.two('res','RBIAS',100,650,'RBIASMIX');s.lab(100,620,'VDD');s.wire((100,680),(100,770))
mos(s,'BIAS',80,800,'WBIASMIX','LBIASMIX');s.wire((60,800),(20,800),(20,720),(100,720));s.lab(100,720,'nb')
s.wire((100,800),(140,800));s.lab(140,800,'VGND',1)
mos(s,'TAIL',850,800,'WTAILMIX','LBIASMIX');s.wire((100,720),(320,720),(320,800),(830,800));s.wire((870,800),(930,800));s.lab(930,800,'VGND',1)
s.wire((100,830),(100,980),(2100,980));s.wire((870,830),(870,980));s.pin(1500,980,'VGND')
# Two inverter instances are transistor subcircuits, not ideal logic primitives.
s.pin(1720,100,'LO','ipin');s.wire((1720,100),(1840,100));s.comp('lo_buffer','XLO1',1900,100)
s.wire((1960,100),(2140,100));s.lab(2030,100,'lo_a');s.comp('lo_buffer','XLO2',2200,100)
s.wire((2260,100),(2380,100));s.lab(2380,100,'lo_b',1)
for x in (1900,2200):s.lab(x,40,'VDD');s.lab(x,160,'VGND')
s.text(30,1080,'OUT is one loaded mixer output; mix_neg remains internally terminated. Only RF and LO cross the chip boundary.\nR/C values are provisional ideal silicon passives. Matched MOS instances do not imply measured LO isolation or mismatch tolerance.',.28)
s.save('rf_mixer')
symbol('rf_mixer',[('RF',-140,-40,'in'),('LO',-140,60,'in'),('OUT',140,0,'out'),('VDD',0,-130,'inout'),('VGND',0,130,'inout')],['B 4 -100 -90 100 90 {}','L 4 -140 -40 -100 -40 {}','L 4 -140 60 -100 60 {}','L 4 100 0 140 0 {}','L 4 0 -130 0 -90 {}','L 4 0 90 0 130 {}','T {@name} -90 -165 0 0 .3 .3 {}','T {RF} -90 -55 0 0 .25 .25 {}','T {LO} -90 45 0 0 .25 .25 {}','T {MOS\nmixer} -25 -20 0 0 .32 .32 {}'])
# New core connects mixer to the unchanged Stage 01 circuit.
s=Sch();s.text(30,-300,'Stage 02 silicon: MOS mixer -> unchanged Stage 01 IF and detector',.42)
s.text(30,-240,'The controlled LO enters at LO_IN for this experiment. No physical oscillator, AGC or RF preselector is implemented here.',.27)
s.pin(50,-40,'RF_IN','ipin');s.wire((50,-40),(210,-40));s.pin(50,60,'LO_IN','ipin');s.wire((50,60),(210,60));s.comp('rf_mixer','XMIX',350,0)
s.lab(350,-130,'VDD');s.lab(350,130,'VGND');s.wire((490,0),(730,0));s.lab(590,0,'mix_out');s.comp('receiver_core','XIF',950,0)
s.wire((730,160),(670,160));s.lab(670,160,'VGND')
for y,n,k in [(320,'AUDIO','opin'),(480,'IF_DRIVE','opin'),(640,'IF_RETURN','ipin'),(800,'IF_OUT','iopin')]:s.wire((730,y),(520,y));s.pin(520,y,n,k)
s.pin(1260,-140,'VDD');s.wire((950,-140),(1260,-140));s.pin(1260,940,'VGND');s.wire((950,940),(1260,940));s.save('receiver_rf_core')
core=(XD/'receiver_core.sym').read_text().replace('RF_TEST','RF_IN').replace('LO_RESERVED','LO_IN').replace('IF filter\n+ gain\n+ detector\n+ audio','Mixer\n+ IF\n+ detector\n+ audio')
(XD/'receiver_rf_core.sym').write_text(core.replace('name=LO_IN dir=inout','name=LO_IN dir=in'))
chip=(XD/'receiver_chip.sch').read_text().replace('receiver_core.sym','receiver_rf_core.sym').replace('rf_test','rf_in').replace('lo_reserved','lo_in').replace('the silicon core','the RF/mixer/IF/audio core')
(XD/'receiver_rf_chip.sch').write_text(chip)
(XD/'receiver_rf_chip.sym').write_text((XD/'receiver_chip.sym').read_text().replace('Stage 01: IF + detector','Stage 02: RF mixer + IF + audio'))
# Reuse the tested external three-can board; replace only the test sources/chip.
board=(XD/'receiver_tb.sch').read_text().replace('receiver_chip.sym','receiver_rf_chip.sym').replace('455 kHz IF + MOS demodulator: external passive board and one TinyTapeout IC','RF -> MOS mixer -> 455 kHz IF -> audio; controlled LO testbench')
board=board.replace('Stage 01: inject IF at io_a0 (future RF input). io_a1 is tied low while its LO circuit is absent.','Stage 02: RF input at io_a0; controlled LO at io_a1. The actual oscillator and antenna preselector are future stages.')
board=board.replace('VDDVAL/2+amwave(A_LOW,M_LOW,FC_LOW,FM_LOW,time)+amwave(A_WANTED,M_WANTED,FC_WANTED,FM_WANTED,time)+amwave(A_HIGH,M_HIGH,FC_HIGH,FM_HIGH,time)','VDDVAL/2+amwave(A_LOW,M_LOW,FC_LOW,FM_LOW,time)+amwave(A_WANTED,M_WANTED,FC_WANTED,FM_WANTED,time)+amwave(A_HIGH,M_HIGH,FC_HIGH,FM_HIGH,time)')
board=board.replace('lab=rf_test','lab=rf_in').replace('IF test source','RF test source')
board=board.replace('N 560 260 560 300 {}\nC {devices/gnd.sym} 560 300 0 0 {name=g5 lab=0}', 'N 560 260 560 300 {}\nC {devices/vsource.sym} 560 330 0 0 {name=VLO value="PULSE(0 \\{VDDVAL*LO_LEVEL\\} 0 \\{LO_EDGE\\} \\{LO_EDGE\\} \\{0.5/FLO-LO_EDGE\\} \\{1/FLO\\})"}\nN 560 360 560 410 {}\nC {devices/gnd.sym} 560 410 0 0 {name=g5 lab=0}\nT {Controlled LO} 450 450 0 0 .24 .24 {}')
board=board.replace('receiver_params.inc','rf_params.inc').replace('receiver_signals.inc','rf_signals.inc').replace('receiver_models.inc','rf_models.inc').replace('receiver_control.inc','rf_control.inc').replace('scripts/run_stage01.py','scripts/run_stage02.py')
board=board.replace('Default GUI control shows input/IF spectra, recovered audio, and the audio spectrum after a quick transient.','Default GUI control shows RF/mixer/IF spectra, recovered audio, and audio spectrum after a transient.')
board=board.replace('The Python runner can run AC, reference timestep checks, tone sweeps and PVT screens without changing this drawing.', 'The Stage 02 scripts run LO selection, RF/image controls, numerical checks and operating-range screens.')
board=board.replace('name=VLO value=', 'hide_texts=true name=VLO value=')
board=board.replace('T {Controlled LO}', 'T {VLO: controlled LO}')
(XD/'receiver_rf_tb.sch').write_text(board)
print('Wrote Stage 02 hierarchy without changing Stage 01 drawings.')
