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
    'K {type=subcircuit\nformat="'+('X@name' if ic else '@name')+' @pinlist @symname"\ntemplate="name='+('IC1' if 'chip' in name else 'T1' if ic else 'X1')+'"}','V {}','S {}','E {}']+body
 for pin,x,y,direction in ports:s.append(f'B 5 {x-2.5} {y-2.5} {x+2.5} {y+2.5} {{name={pin} dir={direction}}}')
 # Use four lines rather than layer-4 boxes: some Xschem themes fill boxes.
 outline=[]
 for line in s:
  if line.startswith('B 4 '):
   _,layer,x1,y1,x2,y2,_=line.split()
   outline.extend([f'L 4 {x1} {y1} {x2} {y1} {{}}',f'L 4 {x2} {y1} {x2} {y2} {{}}',f'L 4 {x2} {y2} {x1} {y2} {{}}',f'L 4 {x1} {y2} {x1} {y1} {{}}'])
  else:outline.append(line)
 (XD/(name+'.sym')).write_text('\n'.join(outline)+'\n')

