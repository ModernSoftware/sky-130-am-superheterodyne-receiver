"""Hierarchy-derived device area screen, NOT a layout or a fit guarantee."""
import json,re,math,csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def evaluate(value,p):
 value=value.strip('{}')
 return float(eval(value,{'__builtins__':{}},p))

def inventory(text,p,root='receiver_stage03_core'):
 text=re.sub(r'\n\+\s*',' ',text)
 blocks={m[1]:m[2] for m in re.finditer(r'(?ms)^\.subckt (\S+) [^\n]*\n(.*?)^\.ends.*?$',text)}
 rows=[]
 def visit(block,path):
  for line in blocks[block].splitlines():
   z=line.split()
   if not z or not z[0].startswith('X'):continue
   attr=dict(re.findall(r'(\w+)=({[^}]+}|[^\s]+)',line))
   full=path+'/'+z[0]
   if 'stage03_cap' in z:
    c=evaluate(attr['CVAL'],p);side=(math.sqrt((.76e-15)**2+8e-15*c)-.76e-15)/4e-15+.025
    rows.append(dict(instance=full,type='MIM_m3',nominal=c,width_um=side,length_um=side,count=1,body_area_um2=side*side))
   elif 'stage03_res' in z:
    r=evaluate(attr['RVAL'],p);w=.35;length=(r-(-46.62/w/w+331.73/w+20.576))*w/2000
    if length<=0:raise ValueError('Invalid resistor geometry '+full)
    rows.append(dict(instance=full,type='xhigh_poly',nominal=r,width_um=w,length_um=length,count=1,body_area_um2=w*length))
   elif any('sky130_fd_pr__' in s for s in z):
    w=evaluate(attr['w'],p);l=evaluate(attr['l'],p);m=evaluate(attr.get('m','1'),p)
    rows.append(dict(instance=full,type='MOS_gate',nominal=0,width_um=w,length_um=l,count=m,body_area_um2=w*l*m))
   else:
    child=next((v for v in z[1:] if v in blocks),None)
    if child and child!='tt_analog_path':visit(child,full)
 visit(root,'CORE')
 return rows

def report(rows):
 totals={kind:sum(x['body_area_um2'] for x in rows if x['type']==kind) for kind in ('MIM_m3','xhigh_poly','MOS_gate')}
 # These explicit allowances are planning assumptions, not PDK-verified cell areas.
 poly=sum((x['length_um']+4.16)*1.2 for x in rows if x['type']=='xhigh_poly')
 active=totals['MOS_gate']*3
 planning=(totals['MIM_m3']*1.1+poly+active)*1.25
 return {'capacitance_pf':sum(x['nominal']*1e12 for x in rows if x['type']=='MIM_m3'),
 'device_body_areas_um2':totals,'planning_assumptions':{'poly_pitch_um':1.2,'poly_end_allowance_um':4.16,'MOS_gate_area_multiplier':3,'MIM_enclosure_multiplier':1.1,'routing_multiplier':1.25},
 'planning_area_um2':planning,'two_tiles_um2':160*225,'four_tiles_um2':334*225,
 'remaining_four_tile_planning_area_um2':334*225-planning,
 'warning':'Planning screen only: no DRC placement, extraction, matched layout, real oscillator or final TT wrapper. Not a fit guarantee; final fit requires Magic.'}

if __name__=='__main__':
 p=json.loads((ROOT/'config/stage03.json').read_text());rows=inventory((ROOT/'xschem/simulation/receiver_stage03_tb.spice').read_text(),p);r=report(rows)
 out=ROOT/'docs/stage03';out.mkdir(parents=True,exist_ok=True)
 (out/'area.json').write_text(json.dumps(r,indent=2)+'\n')
 with (out/'device_inventory.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 print(json.dumps(r,indent=2))
