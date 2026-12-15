"""Rebuild the 05F service sheets from the archived netlist and parts inventory.

Run with Python 3.10+ from any directory. Only the print edition needs Inkscape
and pdfunite. Updating the two hierarchy views requires Xschem. Every service symbol has a netlist path. Orthogonal wire geometry
is checked for shorts, opens and unused terminals before writing the artwork.
"""
from collections import Counter, defaultdict
from pathlib import Path
from html import escape
from io import StringIO
import csv
import json
import math
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = json.loads((ROOT/'docs/stage05e/receiver/trial/nominal.json').read_text())['params']
DECK = (ROOT/'xschem/simulation/receiver_stage05e_tb.spice').read_text()
PARTS = list(csv.DictReader((ROOT/'docs/stage05f/devices.csv').read_text().splitlines()))
INK, DIM, GRID, PAPER = '#142f40', '#476071', '#c3d1d6', '#fffefa'
RF, LO, CTRL, EXT = '#006a68', '#a34b12', '#714284', '#165891'
W, H = 2000, 1360
V, G = 'vdd', '0'


def fmt(v, unit):
    for scale, prefix in [(1e6,'M'),(1e3,'k'),(1,''),(.001,'m'),(1e-6,'µ'),(1e-9,'n'),(1e-12,'p'),(1e-15,'f')]:
        if abs(v) >= scale*.999999:
            return f'{v/scale:.5g} {prefix}{unit}'
    return '0 '+unit


def flatten():
    """Keep the cans, follower models and analog pad paths as service components."""
    blocks, cards, ports = {}, [], {}
    blocks['board'] = cards
    for line in re.sub(r'\n\+\s*', ' ', DECK).splitlines():
        if line.startswith('.subckt '):
            _, name, *pins = line.split()
            ports[name], blocks[name] = pins, []
            cards = blocks[name]
        elif line.startswith(('X','C','R','L')):
            cards.append(line.split())
    flat = {}

    def visit(cell, prefix, portmap):
        def net(n):
            return portmap.get(n, prefix+':'+n if prefix else n)
        for card in blocks[cell]:
            ref, *items = card
            name = prefix+'/'+ref if prefix else ref
            attrs = {k:v for k,v in (item.split('=',1) for item in items if '=' in item)}
            data = [x for x in items if '=' not in x]
            model = data[-1] if ref.startswith('X') else ref[0]
            if not ref.startswith('X'):
                attrs['value']=data[-1]
            pins = [net(n) for n in data[:-1]]
            if model in blocks and model not in ('can_42if104','can_42if106','tt_analog_path','follower_s5b'):
                child = {'XIC1':'IC1', 'XCORE':'CORE'}.get(ref,name)
                visit(model,child,dict(zip(ports[model],pins,strict=True)))
            else:
                flat[name] = (model,pins,attrs)
    visit('board','',{})
    return flat


NET = flatten()
NUMBER, KIND, DETAIL = {}, {}, {}
counts = Counter()
for part in PARTS:
    path = part['instance']
    kind = {'MOS_gate':'Q', 'xhigh_poly':'R', 'MIM_m3':'C'}[part['type']]
    counts[kind] += 1
    NUMBER[path] = f'{kind}{counts[kind]:02}'
    KIND[path] = kind
    if kind == 'Q':
        pol = 'P' if '__pfet' in NET[path][0] else 'N'
        if NET[path][1][-1] != (V if pol=='P' else G):
            raise ValueError('Body connection '+path)
        DETAIL[path] = pol
    else:
        if kind=='R' and NET[path][1][-1]!=G:
            raise ValueError('Resistor substrate '+path)
        DETAIL[path] = fmt(float(part['nominal']), 'Ω' if kind=='R' else 'F')

paths, endpoints, rails, sheets, sheet_of = [], defaultdict(list), {}, {}, {}
records = {}
origin = {1:(0,0), 2:(W,0), 3:(W,H), 4:(0,H)}
font = 'DejaVu Sans,Arial,sans-serif'


def txt(x,y,s,size=16,fill=INK,anchor='start',bold=False):
    weight = 700 if bold else 400
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{font}" '
            f'font-size="{size}" font-weight="{weight}" fill="{fill}">{escape(str(s))}</text>')


def line(x,y,u,v,c=INK,w=2.2):
    return f'<path d="M{x} {y}L{u} {v}" fill="none" stroke="{c}" stroke-width="{w}"/>'


def rect(x,y,w,h,c,edge='none',r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" stroke="{edge}"/>'


def circle(x,y,r,c,edge='none'):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{edge}" stroke-width="2"/>'


def svg(w,h,body,title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
            f'<title>{escape(title)}</title>\n{body}\n</svg>\n')


def begin(n,title,sub):
    global page, art, under
    page = n
    art, under = [], []
    sheets[n] = (under,art)
    dx = 245 if n in (2,3) else 55
    under.extend([rect(0,0,W,H,PAPER),rect(18,18,W-36,H-36,'none',GRID),
                  line(dx,112,1950,112,GRID,1.6)])
    art.extend([txt(dx,59,f'0{n}    /    '+title,32,INK,bold=True),txt(dx,91,sub,17,DIM),
                txt(1940,54,'SKY130    /    AM RECEIVER',19,RF,'end',True),
                txt(1940,86,'05F     •     SERVICE DRAWINGS',15,DIM,'end')])


def note(x,y,title,*lines):
    art.append(txt(x,y,title,17,RF,bold=True))
    for i,t in enumerate(lines):
        art.append(txt(x,y+29+i*25,t,16,DIM))


def label(x,y,t,c=RF):
    art.append(txt(x,y,t,15,c,bold=True))


def footer(text):
    x=244 if page==2 else 52
    art.extend([line(x,1285,1940,1285,GRID,1.4),txt(x,1319,text,16,DIM),
                txt(1940,1319,f'05F   /   {page} of 4',16,RF,'end',True)])


def pt(x,y):
    a,b = origin[page]
    return (x+a,y+b)


def wire(*coords,c=INK):
    points = list(zip(coords[::2],coords[1::2],strict=True))
    for (x,y),(u,v) in zip(points,points[1:]):
        if x!=u and y!=v:
            raise ValueError(points)
        if (x,y)!=(u,v):
            paths.append((pt(x,y),pt(u,v)))
            under.append(line(x,y,u,v,c,2.5 if c!=INK else 2.1))


def power(x,y,top=True):
    net = V if top else G
    rails[pt(x,y)] = net
    if top:
        art.extend([line(x-13,y,x+13,y),txt(x,y-8,'VDD',13,INK,'middle',True)])
    else:
        for j in range(3):
            art.append(line(x-13+4*j,y+5*j,x+13-4*j,y+5*j))


def up(x,y,end=None):
    b = end if end is not None else y-24
    wire(x,y,x,b)
    power(x,b)


def down(x,y,end=None):
    b = end if end is not None else y+24
    wire(x,y,x,b)
    power(x,b,False)


def pins(path,points):
    if path in sheet_of:
        raise ValueError('Duplicated '+path)
    sheet_of[path] = page
    nets = NET[path][1]
    if path in KIND and KIND[path] in ('R','Q'):
        nets = nets[:-1]  # bulk ties checked above
    if NET[path][0] in ('tt_analog_path','follower_s5b'):
        assert nets[-1]==G
        nets = nets[:-1]
    for (x,y),net in zip(points,nets,strict=True):
        endpoints[pt(x,y)].append((net,path))


def board(path,ref,value,role='part'):
    records[path] = (ref,value,role)
    return path


def passive(path,x,y,u,v,rev=False,side=1,off=0,kind=None):
    """Draw a passive between two explicit endpoints. Label side is above or right."""
    internal = path in KIND
    if internal:
        ref,val = NUMBER[path],DETAIL[path]
        kind = KIND[path]
    else:
        ref,val,_ = records[path]
        kind = kind or NET[path][0]
    order = [(x,y),(u,v)]
    pins(path,order[::-1] if rev else order)
    assert x==u or y==v
    vertical = x==u
    mid = ((x+u)/2,(y+v)/2)
    a,b = mid
    col = INK if internal else EXT
    half = abs((v-y if vertical else u-x)/2)
    if kind=='C':
        shape='M-5 -15V15 M5 -15V15'
        d=5
    elif kind=='L':
        shape='M-32 0'+(' a8 8 0 0 1 16 0'*4)
        d=32
    else:
        shape='M-24 0l4 -8 8 16 8 -16 8 16 8 -16 8 16 4 -8'
        d=24
    assert half>=d, path
    shape+=f' M{-half} 0H{-d} M{d} 0H{half}'
    art.append(f'<path transform="translate({a} {b}) rotate({90 if vertical else 0})" d="{shape}" fill="none" stroke="{col}" stroke-width="2.3"/>')
    if vertical:
        dx,dy,anchor=19*side,-3+off,'start' if side==1 else 'end'
    else:
        dx,dy,anchor=off,(-34 if side==1 else 27),'middle'
    art.extend([txt(a+dx,b+dy,ref,16,col,anchor,True),txt(a+dx,b+dy+19,val,15,col,anchor)])


def mos(path,x,y,right=False,side=1):
    """D, G, S. Normal nMOS has drain above, pMOS has source above."""
    pol = DETAIL[path]
    dx = 1 if right else -1
    d = 1 if pol=='P' else -1
    pins(path,[(x,y+d*40),(x+dx*40,y),(x,y-d*40)])
    shape='M0 -40V-17H11 M0 40V17H11 M11 -23V-11 M11 -6V6 M11 11V23 M18 -22V22 M40 0H'+('28' if pol=='P' else '18')
    art.append(f'<path transform="translate({x} {y}) scale({dx} 1)" d="{shape}" stroke="{INK}" fill="none" stroke-width="2.5"/>')
    if pol=='P':
        art.append(circle(x+23*dx,y,5,PAPER,INK))
    i = -dx*side
    art.append(txt(x+13*i,y-4,NUMBER[path],16,INK,'start' if i==1 else 'end',True))
    art.append(txt(x+13*i,y+14,pol,12,DIM,'start' if i==1 else 'end',True))


def inverter(prefix,x,y):
    mos(prefix+'/XP',x,y-75)
    mos(prefix+'/XN',x,y+75)
    up(x,y-115)
    down(x,y+115)
    wire(x,y-35,x,y+35)
    wire(x-40,y-75,x-65,y-75,x-65,y+75,x-40,y+75)


def pad(n,x,y,vertical=False,rev=False):
    name='IC1/XP'+str(n)
    t=[(x,y-30),(x,y+30)] if vertical else [(x-30,y),(x+30,y)]
    # The path ports are PAD and CORE.
    pins(name,t[::-1] if rev else t)
    art.extend([rect(x-30,y-30 if vertical else y-16,60,60 if vertical else 32,EXT,'none',5),
                txt(x,y+6,'A'+str(n),17,'white','middle',True)])


def verify():
    """Split lines at T joins. A crossing with no endpoint stays insulated."""
    if len(set(NUMBER.values()))!=len(NUMBER) or len({r[0] for r in records.values()})!=len(records):
        raise ValueError('Duplicate drawing reference')
    if set(NET)!=set(sheet_of):
        raise ValueError(('Missing parts',set(NET)-set(sheet_of)))
    pts = set(endpoints)|set(rails)|{p for pair in paths for p in pair}
    parent={p:p for p in pts}
    def root(a):
        while parent[a]!=a:
            a=parent[a]
        return a
    directions=defaultdict(set)
    for (x,y),(u,v) in paths:
        hits=sorted((a,b) for a,b in pts if min(x,u)<=a<=max(x,u) and min(y,v)<=b<=max(y,v))
        for first,second in zip(hits,hits[1:]):
            parent[root(first)]=root(second)
            for f,s in ((first,second),(second,first)):
                directions[f].add((sign(s[0]-f[0]),sign(s[1]-f[1])))
    wired=defaultdict(set)
    nets=defaultdict(set)
    for xy,items in endpoints.items():
        for net,path in items:
            wired[root(xy)].add(net)
            nets[net].add(root(xy))
    for xy,net in rails.items():
        wired[root(xy)].add(net)
    errors=[]
    for key,vals in wired.items():
        if len(vals)>1:
            errors.append(('short',key,sorted(vals)))
    for net,groups in nets.items():
        if net in (V,G):
            if any(not any(root(k)==r and v==net for k,v in rails.items()) for r in groups):
                errors.append(('rail',net,[r for r in groups if not any(root(k)==r for k in rails)]))
        elif len(groups)!=1:
            errors.append(('open',net,groups))
    if errors:
        raise ValueError(errors)
    for (x,y),dirs in sorted(directions.items()):
        if len(dirs)+len(endpoints.get((x,y),()))>=3:
            for n,(a,b) in origin.items():
                if a<x<a+W and b<y<b+H:
                    sheets[n][1].append(circle(x-a,y-b,4.7,INK))
    print('Verified',len(sheet_of),'components,',len(nets),'nets,',len(PARTS),'core devices')


def sign(x):
    return (x>0)-(x<0)


def channel(prefix,x,y,det=False):
    """The two switching quads share topology but have different loads and drive."""
    def q(name,a,b,r=False):
        mos(prefix+'/X'+name,x+a,y+b,r)
    def r(name,a,b,u,v,rev=False,side=1):
        passive(prefix+'/X'+name,x+a,y+b,x+u,y+v,rev,side)
    def w(*coords,c=INK):
        wire(*(n+(y if i%2 else x) for i,n in enumerate(coords)),c=c)

    for i,a in enumerate((-250,-90,90,250)):
        q('S'+str(i+1),a,0,i%2==1)
    for a in (-250,250):
        w(a,-40,a,-120)
    w(-250,-120,250,-120)
    for a in (-90,90):
        w(a,-40,a,-70)
    w(-90,-70,90,-70)
    r('RLP',-250,-224,-250,-120)
    r('RLN',90,-224,90,-146)
    w(90,-146,90,-70)
    up(x-250,y-224)
    up(x+90,y-224)
    for a,b in ((-250,-90),(90,250)):
        w(a,40,a,80,b,80,b,40)
    w(-290,0,-320,0,-320,-320,30,-320,30,0,50,0,c=LO)
    w(-50,0,-30,0,-30,-280,320,-280,320,0,290,0,c=LO)
    if det:
        up(x-320,y-320)
    for a,dev in ((-170,'RF1'),(170,'RF2')):
        q(dev,a,160,a>0)
        w(a,80,a,120)
        w(a,200,a,230,0,230)
    w(-210,160,-300,160,-300,300,-240,300)
    r('RGB',-240,300,-106,300)
    w(-106,300,280,300,280,160,210,160)
    w(280,160,425,160)
    r('RVP',320,60,320,160)
    up(x+320,y+60,y+49)
    r('RVN',320,160,320,260)
    down(x+320,y+260)
    r('CVB',425,160,425,260)
    down(x+425,y+260)
    q('TAIL',0,445,True)
    w(0,230,0,405)
    down(x,y+485)
    q('BIAS',180,445)
    w(40,445,140,445)
    w(110,445,110,403,180,403,180,405)
    r('RBIAS',180,349,180,403)
    up(x+180,y+349,y+335)
    down(x+180,y+485)
    if det:
        r('CSH',-300,300,-300,410,False,-1)
        down(x-300,y+410)
        r('CRF',-425,160,-300,160,True)
    else:
        wire(x-250,y-120,W,y-120,c=RF)
        label(1810,y-132,'MIX OUT    →    02')


def front():
    begin(1,'Antenna, local oscillator and RF mixer',
          '1.000 MHz dial     /     1.455 MHz high-side injection     /     455 kHz difference')
    label(68,166,'01A     FERRITE ROD     /     DX SETTING',EXT)
    x=100
    art.append(circle(x,311,24,PAPER,EXT))
    art.append(txt(x,318,'∿',25,EXT,'middle'))
    down(x,335,399)
    wire(x,287,x,230,165,230)
    passive(board('XANT/RCOIL','Rcoil','25.13 Ω','loss model'),165,230,287,230,True)
    passive(board('XANT/L1','Lant','240 µH'),287,230,408,230,True)
    wire(408,230,787,230)
    for x,k,ref,v,role in [(445,'CT','Cant','92.27 pF','variable'),(555,'CS','Cs','8 pF','stray model'),
                           (676,'RATT','Ratt','100 MΩ','DX switch model')]:
        passive(board('XANT/'+k,ref,v,role),x,230,x,385)
        down(x,385)
    passive(board('CRFEXT','CRF','10 nF'),787,230,875,230,True)
    wire(875,230,909,230,909,275)
    pad(0,909,305,True)
    wire(909,335,909,640,1170,640,c=RF)
    note(65,465,'ANTENNA INPUT','The source represents induced EMF. The coil loss corresponds to Q = 60 at 1 MHz.',
         'DX opens the shunt. LOCAL selects 10 kΩ. The RF and LO capacitors tune together.')
    label(70,637,'01B     EXTERNAL TANK',EXT)
    wire(96,748,451,748)
    for x,k,ref,v,role in [(96,'CT','Ctune','114 pF','variable'),(211,'CS','Cboard','3 pF','stray model')]:
        passive(board('XTANK/'+k,ref,v,role),x,748,x,875)
        down(x,875)
    passive(board('XTANK/L1','Ltank','100 µH'),328,748,328,876)
    passive(board('XTANK/RLOSS','Rloss','18.28 Ω','loss model'),328,876,328,995)
    wire(118,995,328,995)
    passive(board('XTANK/RTOP','Rtop','4.7 kΩ'),118,940,118,995,side=-1)
    up(118,940,929)
    passive(board('XTANK/RBOT','Rbot','4.7 kΩ'),118,995,118,1105)
    down(118,1105)
    passive(board('XTANK/CBY','Cby','4.7 nF'),328,995,328,1105)
    down(328,1105)
    pad(1,481,748)
    osc='CORE/XOSC/'
    wire(511,748,540,748)
    passive(osc+'XCIN',540,748,605,748,True)
    wire(605,748,635,748,635,889,c=LO)
    inverter(osc+'X1',700,889)
    inverter(osc+'X2',850,889)
    wire(700,889,785,889,c=LO)
    wire(635,748,635,675)
    passive(osc+'XRBIAS',635,675,758,675,True)
    wire(758,675,758,889)
    wire(850,889,903,889,903,1125,710,1125)
    passive(osc+'XRFB',710,1125,540,1125)
    wire(540,1125,525,1125,525,748)
    passive(osc+'XRISO',903,889,1004,889,True)
    wire(1004,889,1035,889,1035,1010,1075,1010,c=LO)
    passive(osc+'XCEDGE',1006,889,1006,1040,side=-1)
    down(1006,1040)
    mix='CORE/XMIX'
    inverter(mix+'/XLO1',1140,1010)
    inverter(mix+'/XLO2',1300,1010)
    wire(1140,1010,1235,1010,c=LO)
    wire(1168,1010,1168,830,986,830,986,160,1150,160,c=LO)
    wire(1300,1010,1362,1010,1362,807,1043,807,1043,200,1440,200,c=LO)
    label(1056,149,'LO A',LO)
    label(1056,190,'LO B',LO)
    channel(mix,1470,480)
    note(1437,1078,'01C     SWITCHING QUAD','Two clock buffers provide complementary phases.',
         'The selected IF signal leaves the left load.','Trace MIX OUT into sheet 02.')
    note(62,1205,'READING THE SET','Dots join wires. Crossings without dots are insulated. Blue devices are external. A0–A5 are analog pad paths. N bodies and resistor substrates go to ground, P bodies to VDD.')
    footer('Nominal 1.8 V supply     •     Q references identify MOS instances     •     All resistor and capacitor values are nominal.')


def can(n,x,y):
    # Five ports in the order P1, P2, P3, S4, S6. Draw the tap to the left.
    name='XT'+str(n)
    model='42IF106' if n==2 else '42IF104'
    board(name,'T'+str(n),model)
    pins(name,[(x,y-110),(x-65,y),(x,y+110),(x+86,y-75),(x+86,y+75)])
    art.append(rect(x-35,y-91,155,182,'none',GRID,6))
    art.append(txt(x-16 if n==1 else x+16,y-150,'T'+str(n)+'   /   '+model,17,EXT,'end' if n==1 else 'start',True))
    for a,sign,turns in ((x,1,8),(x+86,-1,4)):
        rad=10
        shape=f'M{a} {y-turns*rad}'+f' a10 10 0 0 {1 if sign==1 else 0} 0 20'*turns
        art.append(f'<path d="{shape}" fill="none" stroke="{EXT}" stroke-width="2.6"/>')
    for a in (x+40,x+46):
        art.append(line(a,y-79,a,y+79,EXT,3))
    for a in (x,x+86):
        for s in (-1,1):
            end=110 if a==x else 75
            art.append(line(a,y+s*end,a,y+s*(80 if a==x else 40),EXT))
    art.extend([line(x-65,y,x,y,EXT),circle(x+19,y-82,4,EXT),circle(x+68,y-58,4,EXT)])
    for a,b,t in [(-20,-98,'1'),(-57,-9,'2'),(-21,109,'3'),(96,-62,'4'),(96,74,'6')]:
        art.append(txt(x+a,y+b,t,14,EXT,bold=True))
    down(x,y+110)
    down(x+86,y+75,y+134)
    if n!=1:
        art.extend([circle(x-65,y,4,PAPER,EXT),txt(x-75,y+5,'NC',13,EXT,'end')])
    if n!=2:
        art.extend([circle(x+86,y-75,4,PAPER,EXT),txt(x+98,y-99,'NC',13,EXT)])


def gain(name,x,y,deg=False):
    block = 'CORE/XIF/'+name
    mos(block+'/XP',x,y-76)
    mos(block+'/XN',x,y+76)
    wire(x,y-36,x,y+36)
    up(x,y-116)
    if deg:
        passive(block+'/XDEG',x,y+116,x,y+198)
        down(x,y+198)
    else:
        down(x,y+116)


def tuned():
    begin(2,'The 455 kHz network and its bias source',
          'External components in blue     /     dots mark the start of each winding     /     NC terminals stay open')
    can(1,432,402)
    can(2,960,402)
    can(3,1550,402)
    wire(432,292,432,177,745,177,c=EXT)
    passive(board('CC1','CC1','1.8 pF'),745,177,881,177,True)
    wire(881,177,960,177,960,292,c=EXT)
    wire(960,177,1368,177,c=EXT)
    wire(1550,292,1550,177,1915,177,c=EXT)
    for suffix,xx,ct,rd in [('A',(560,657,742),'176 pF','10 MΩ'),
                            ('B',(1167,1279,1368),'172.8 pF','10 MΩ'),
                            ('L',(1700,1800,1915),'172.5 pF','1 MΩ')]:
        for a,k,v,role in zip(xx,('CT','CS','RD'),(ct,'3 pF',rd),
                               ('tuning model','stray model','damping')):
            dev=k+suffix
            passive(board(dev,dev,v,role),a,177,a,354)
            down(a,354)
    wire(0,360,78,360,78,888,125,888,c=RF)
    label(94,349,'01    →    MIX OUT')
    pre='CORE/XIF/'
    passive(pre+'XCIN',125,888,251,888,True)
    wire(251,888,396,888,c=RF)
    gain('XGAIN1',436,812)
    wire(436,812,496,812,496,583,297,583,297,528,c=RF)
    pad(3,297,498,True)
    wire(297,468,297,402,305,402,c=EXT)
    passive(board('CB1','CB1','100 nF'),305,402,367,402)
    wire(275,888,275,1088,363,1088)
    passive(pre+'XRFB1',363,1088,470,1088,True)
    wire(470,1088,496,1088,496,812)
    wire(1046,327,1123,327,1123,572,829,572,829,654,c=EXT)
    passive(board('CLINK','CLINK','100 pF'),829,654,829,749,True)
    pad(4,829,779,True)
    wire(829,809,829,888,1046,888,c=RF)
    gain('XGAIN2',1086,812,True)
    wire(1086,812,1190,812,c=RF)
    wire(1190,812,1330,812,c=RF)
    pad(5,1360,812,rev=True)
    wire(1390,812,1440,812,1440,584,c=EXT)
    passive(board('CB3','CB3','100 nF'),1440,584,1440,476,side=-1)
    wire(1440,476,1440,220,1550,220,c=EXT)
    wire(915,888,915,1088,1008,1088)
    passive(pre+'XRFB2',1008,1088,1134,1088,True,off=-63)
    wire(1134,1088,1190,1088,1190,812)
    wire(1190,1088,1190,1162,97,1162,97,H,c=RF)
    label(199,1150,'IF OUT    →    03')
    wire(396,736,369,736,369,640,1860,640,c=CTRL)
    wire(1046,736,1018,736,1018,640,c=CTRL)
    label(572,625,'BP    /    SHARED PMOS BIAS',CTRL)
    bias=pre+'XBIAS/'
    passive(bias+'XREF',1624,760,1624,881)
    up(1624,760)
    mos(bias+'XN',1624,991)
    down(1624,1031)
    wire(1624,881,1624,951)
    wire(1584,991,1540,991,1540,912,1624,912,1750,912,1750,991,1820,991)
    mos(bias+'XP',1860,811)
    up(1860,771)
    mos(bias+'XS',1860,991)
    down(1860,1031)
    wire(1860,851,1860,951)
    wire(1820,811,1790,811,1790,884,1860,884,c=CTRL)
    wire(1860,640,1924,640,1924,884,1860,884,c=CTRL)
    wire(1924,884,1924,1228,170,1228,170,H,c=CTRL)
    label(233,1215,'BP    →    03',CTRL)
    # An explanatory equivalent, outside the circuit. All six instances use this model.
    art.append('<g transform="translate(-5 54)">')
    art.extend([rect(537,854,320,238,'#f1f6fa',GRID,6),
                txt(697,886,'A0–A5    /    each path',17,EXT,'middle',True),
                txt(563,929,'PAD',14,EXT),txt(829,929,'CORE',14,EXT,'end'),
                txt(697,929,'500 Ω',16,INK,'middle'),
                line(560,950,673,950),line(721,950,833,950),
                f'<path d="M673 950l4 -8 8 16 8 -16 8 16 8 -16 8 16 4 -8" fill="none" stroke="{INK}" stroke-width="2.3"/>'])
    for xx in (596,750):
        art.extend([circle(xx,950,4,INK),line(xx,950,xx,999),line(xx-17,999,xx+17,999),
                    line(xx-17,1009,xx+17,1009),line(xx,1009,xx,1062),
                    txt(xx+20,1009,'2.5 pF',16)])
        for j in range(3):
            art.append(line(xx-13+4*j,1062+5*j,xx+13-4*j,1062+5*j))
    art.append('</g>')
    note(556,735,'DRIVE','A3 drives the T1 tap.','Cans T1 and T2 couple','through CC1.')
    note(1253,940,'LOADED IF','A4 takes the T2 return.','A5 sees the T3 primary.','The booster stays on chip.')
    footer('T1 and T3 use the 82 + 74 turn primary and 7 turn secondary. T2 uses 103 + 50 and 27 turns. Pin numbers are electrical.')


def boost():
    begin(3,'IF gain, carrier recovery and AGC',
          'Two feedback stages     /     isolated signal path     /     channel gain set by the control voltage')
    pre='CORE/XIF/'
    wire(97,0,97,236,258,236,c=RF)
    label(114,191,'02   IF OUT')
    passive(pre+'XCIF',258,236,383,236,True)
    wire(383,236,465,236,465,494,497,494,c=RF)
    wire(170,0,170,156,1490,156,c=CTRL)
    label(181,141,'BP',CTRL)
    for x,name in [(537,'XBOOST1'),(999,'XBOOST2'),(1422,'XISOBUF')]:
        gain(name,x,418)
        wire(x-40,342,x-65,342,x-65,156,c=CTRL)
    wire(537,418,637,418,637,494,712,494,c=RF)
    passive(pre+'XCGAIN',712,494,812,494,True)
    passive(pre+'XRGAIN',812,494,918,494,True)
    wire(918,494,959,494,c=RF)
    wire(999,418,1091,418,1091,494,1159,494,c=RF)
    passive(pre+'XRISIN',1159,494,1285,494)
    wire(1285,494,1382,494,c=RF)
    for u,v,ref in [(465,637,'XRBOOST1'),(929,1091,'XRBOOST2'),(1310,1520,'XRISFB')]:
        wire(u,494,u,640)
        passive(pre+ref,u,640,v,640,True)
        wire(v,640,v,494)
    wire(1422,418,1520,418,1520,705,48,705,48,600,0,600,c=RF)
    label(123,692,'04    ←    ISOLATED IF')
    wire(1091,418,1091,256,1427,256)
    label(1110,242,'TO LIMITER')
    lim=pre+'XLIMIT/'
    passive(lim+'XCLIM',1427,256,1535,256,True)
    wire(1535,256,1655,256,1655,456,1675,456)
    inverter(lim+'XL1',1740,456)
    inverter(lim+'XL2',1892,456)
    wire(1740,456,1827,456,c=LO)
    wire(1655,256,1655,198)
    passive(lim+'XRFB',1655,198,1795,198,True)
    wire(1795,198,1795,456)
    wire(1892,456,1960,456,1960,125,222,125,222,330,0,330,c=LO)
    label(52,317,'04   ←   CARRIER',LO)
    agc=pre+'XAGC/'
    # Connect the variable shunt across the first feedback resistor.
    mos(agc+'XFB',529,804)
    wire(637,640,637,745,529,745,529,764,c=CTRL)
    wire(465,640,465,869,529,869,529,844,c=CTRL)
    wire(489,804,397,804,397,1010,778,1010,c=CTRL)
    label(416,990,'CTRL    /    GAIN REDUCTION',CTRL)
    # Top and bottom PMOS devices set the source-follower gate bias.
    mos(agc+'XTOP',165,872)
    mos(agc+'XBOT',165,1065)
    wire(125,872,90,872,90,1065,125,1065)
    down(90,1065,1130)
    up(165,832)
    down(165,1105,1130)
    wire(165,912,165,1025)
    mos(agc+'XFLOOR',305,934)
    wire(165,934,265,934)
    up(305,894)
    wire(305,974,305,1010,397,1010,c=CTRL)
    passive(agc+'XH',612,1010,612,1108)
    down(612,1108)
    mos(agc+'XPS',778,895,True)
    up(778,855)
    wire(778,935,778,1070,c=CTRL)
    mos(agc+'XSINK',778,1110,True)
    down(778,1150)
    wire(818,895,992,895)
    passive(agc+'XC',913,705,913,895,True)
    passive(agc+'XR',992,895,1120,895)
    mos(agc+'XPR',1235,844)
    up(1235,804)
    wire(1120,895,1235,895,1235,884)
    wire(1195,844,1157,844,1157,895)
    mos(agc+'XREF',1235,1110)
    wire(1235,895,1235,1070)
    down(1235,1150)
    mos(agc+'XFEED',1500,844,True)
    up(1500,804)
    mos(agc+'XMIRROR',1500,1110)
    down(1500,1150)
    wire(1500,884,1500,1070)
    wire(1460,1110,1410,1110,1410,970,1500,970)
    wire(818,1110,1195,1110)
    wire(993,1110,993,1196,1410,1196,1410,1110)
    wire(1540,844,1584,844,1584,156,1490,156,c=CTRL)
    note(1634,780,'03C     AGC LOOP','The isolated IF drives the','sense capacitor. The PMOS','detector charges the 12 pF','hold node. A current sink','provides release. The shunt','changes the first booster’s','closed-loop gain.')
    note(253,1199,'FOLLOW THE FEEDBACK','The control path changes gain after the tuned network. It acts on every carrier still present at IF OUT.')
    footer('The two lines entering 04 are the limited carrier and the regulated IF. The detector multiplies them to recover audio.')


def audio():
    begin(4,'Product detector, audio buffer and board filter',
          'Follow the two inputs from the right. The recovered audio travels left, then down through A2 to the external filter.')
    pre='CORE/XIF/XDET/'
    channel(pre+'XPRODUCT',1470,480,True)
    wire(W,330,1933,330,1933,200,1790,200,c=LO)
    label(1788,187,'CARRIER    ←    03',LO)
    wire(W,600,1970,600,1970,1010,1014,1010,1014,640,1045,640,c=RF)
    label(1668,995,'ISOLATED IF    ←    03')
    wire(1220,360,1117,360,c=RF)
    passive(pre+'XRLP1',1117,360,990,360,True)
    passive(pre+'XRLP2',990,360,900,360,True)
    wire(900,360,711,360,711,535,660,535,c=RF)
    passive(pre+'XCLP1',990,360,990,457)
    down(990,457)
    passive(pre+'XCLP2',726,360,726,457)
    down(726,457)
    passive(pre+'XRSHUNT',807,360,807,457)
    down(807,457)
    buf=pre+'XBUF/'
    mos(buf+'XBN',116,544)
    down(116,584)
    passive(buf+'XRREF',116,325,116,453)
    up(116,325)
    wire(116,453,116,504)
    wire(76,544,61,544,61,475,116,475,200,475,200,544,224,544)
    mos(buf+'XBPULL',264,544)
    down(264,584)
    mos(buf+'XBP',264,365)
    up(264,325)
    wire(264,405,264,504)
    wire(224,365,202,365,202,434,264,434)
    wire(202,365,202,175,745,175,745,244,835,244)
    mos(buf+'XL1',400,365,True)
    mos(buf+'XL2',620,365)
    up(400,325)
    up(620,325)
    wire(440,365,580,365)
    wire(470,365,470,448,400,448)
    wire(400,405,400,495)
    wire(620,405,620,495)
    mos(buf+'XI1',400,535)
    mos(buf+'XI2',620,535,True)
    wire(400,575,400,607,620,607,620,575)
    wire(507,607,507,693)
    mos(buf+'XTAIL',507,733)
    down(507,773)
    wire(200,544,200,733,467,733)
    mos(buf+'XOUTP',875,244)
    up(875,204)
    mos(buf+'XOUTN',875,765)
    down(875,805)
    wire(875,284,875,725)
    wire(620,450,681,450,681,765,835,765)
    passive(buf+'XRCOMP',681,634,784,634,True)
    passive(buf+'XCCOMP',784,634,875,634,True)
    wire(360,535,334,535,334,893,960,893,960,556,875,556,c=RF)
    wire(334,893,112,893,112,1080,c=RF)
    label(367,877,'UNITY FEEDBACK')
    label(65,153,'04A    AUDIO BUFFER')
    label(753,147,'04B    DETECTOR LOW-PASS')
    pad(2,112,1110,True,True)
    wire(112,1140,112,1165,330,1165,c=EXT)
    passive(board('RTERM','Rterm','100 kΩ','termination'),216,1165,216,1237)
    down(216,1237,1254)
    label(154,1149,'AUDIO PAD',EXT)
    for a,k,vf,vg in [(330,'A','3 nF','1.6 nF'),(1020,'B','11 nF','130 pF')]:
        def part(ref,v,role='filter'):
            return board('XLP/'+ref,ref,v,role)
        passive(part('R'+k+'1','33.2 kΩ'),a,1165,a+155,1165,True)
        passive(part('R'+k+'2','33.2 kΩ'),a+155,1165,a+318,1165,True)
        passive(part('CG'+k,vg),a+318,1165,a+318,1237)
        down(a+318,1237,1254)
        wire(a+155,1165,a+155,1079,a+255,1079,c=EXT)
        passive(part('CF'+k,vf),a+255,1079,a+408,1079,True)
        wire(a+408,1079,a+540,1079,a+540,1165,c=EXT)
        wire(a+318,1165,a+408,1165,c=EXT)
        name=part('XF'+k,'unity','follower model')
        pins(name,[(a+408,1165),(a+503,1165)])
        art.append(f'<path d="M{a+408} 1117l95 48 -95 48Z" fill="{PAPER}" stroke="{EXT}" stroke-width="2.6"/>')
        art.extend([txt(a+424,1171,'×1',18,EXT,bold=True),txt(a+409,1240,'XF'+k,17,EXT,bold=True)])
        wire(a+503,1165,a+690,1165,c=EXT)
    wire(1710,1165,1922,1165,c=EXT)
    passive(board('RLOAD','Rload','100 kΩ','test load'),1730,1165,1730,1237)
    down(1730,1237,1254)
    passive(board('CLINE','Cline','100 pF','test load'),1860,1165,1860,1237)
    down(1860,1237,1254)
    art.append(circle(1922,1165,5,PAPER,EXT))
    label(1742,1145,'FILTERED OUT',EXT)
    note(261,965,'04C    EXTERNAL LOW-PASS','Two unity-gain follower models. Choose and verify the physical amplifiers before assembly.')
    footer('Use a high-impedance load. The board carries the audio filter. A loudspeaker amplifier is outside this design.')


def lists():
    def save(filename,rows):
        buf = StringIO()
        csv.writer(buf,lineterminator='\n').writerows(rows)
        (HERE/filename).write_text(buf.getvalue(),encoding='utf-8')

    silicon = [['ref','sheet','instance','sky130_model','value_or_polarity',
                'width_um','length_um','m','terminals_in_netlist_order']]
    models={'stage03_res':'sky130_fd_pr__res_xhigh_po_0p35',
            'stage03_cap':'sky130_fd_pr__cap_mim_m3_1'}
    for row in PARTS:
        path = row['instance']
        model,ns,_ = NET[path]
        dims = [f'{float(row[k]):.8g}' for k in ('width_um','length_um','count')]
        silicon.append([NUMBER[path],sheet_of[path],path,models.get(model,model),DETAIL[path],
                        *dims,' '.join(ns)])
    save('silicon.csv',silicon)

    external=[['ref','sheet','instance','type','nominal_at_1_MHz','role','terminals_in_netlist_order']]
    for path,(ref,value,role) in records.items():
        model,ns,attributes = NET[path]
        if model in ('R','L','C'):
            key=attributes['value'].strip('{}')
            nominal = 2*math.pi*DATA['FTARGET']*DATA['LTANK']/DATA['QTANK'] if path=='XTANK/RLOSS' else DATA[key]
            number,unit=value.split()
            factor={'M':1e6,'k':1e3,'µ':1e-6,'n':1e-9,'p':1e-12}.get(unit[0],1)
            if unit[-1]!={'R':'Ω','L':'H','C':'F'}[model] or not math.isclose(float(number)*factor,nominal,rel_tol=0.00025):
                raise ValueError((path,nominal,value))
        elif model.startswith('can_') and model!='can_'+value.lower():
            raise ValueError((path,model,value))
        external.append([ref,sheet_of[path],path,model,value,role,' '.join(ns)])
    save('external.csv',external)


def floorplan():
    """A proportional area budget using the same allowances as the 05F review."""
    sys.path.insert(0,str(ROOT/'scripts'))
    from area_stage03 import report
    groups=defaultdict(list)
    for row in PARTS:
        path = row['instance']
        block = next((k for k in ('XOSC','XMIX','XLIMIT','XAGC','XBUF','XDET')
                      if k in path.split('/')), 'IF')
        groups[block].append({k:float(v) if k not in ('type','instance') else v for k,v in row.items()})
    area={k:report(g)['planning_area_um2'] for k,g in groups.items()}
    total=sum(area.values())
    if round(total)!=71033:
        raise ValueError('Review the block allowances against the frozen inventory')
    w,h=334,225
    body=[rect(0,0,1580,975,PAPER),
          txt(54,64,'Four-tile floorplan study',40,INK,bold=True),
          txt(54,109,'05F     /     2 × 2 planning envelope     /     area allocation before placement',24,DIM),
          line(54,138,1520,138,GRID),txt(565,192,'334 µm',23,INK,'middle',True)]
    scale=3
    x0,y0=64,216
    body.append(rect(x0,y0,w*scale,h*scale,'#e5ebed',INK))
    body.append('<g transform="translate(33 553) rotate(-90)">'+txt(0,0,'225 µm',22,INK,'middle',True)+'</g>')
    names={'XOSC':'Oscillator','XMIX':'RF mixer','IF':'IF gain and bias','XLIMIT':'Limiter',
           'XAGC':'AGC','XDET':'Product detector','XBUF':'Audio'}
    colors={'XOSC':'#fae3c7','XMIX':'#fae3c7','IF':'#cae7e5','XLIMIT':'#f2d0af',
            'XAGC':'#e4d9ef','XDET':'#d1e4f5','XBUF':'#d1e4f5'}
    def block(k,x,y,ww,hh):
        xx,yy=x0+scale*x,y0+scale*y
        cx,cy=xx+ww*scale/2,yy+hh*scale/2
        body.extend([rect(xx,yy,ww*scale,hh*scale,colors[k],PAPER),
                     txt(cx,cy-8,names[k],23,INK,'middle',True),
                     txt(cx,cy+27,f'{area[k]:,.0f} µm²',19,DIM,'middle')])

    # Keep the output chain on the right, the IF strip below the switching
    # stages and the LO at the left. Give AGC its own region against the IF.
    inside=w-6
    height=h-6
    right=(area['XDET']+area['XBUF'])/height
    rest=inside-right
    top=sum(area[k] for k in ('XOSC','XMIX','XAGC','XLIMIT'))/rest
    left=(area['XOSC']+area['XMIX'])/top
    block('XOSC',3,3,left,area['XOSC']/left)
    block('XMIX',3,3+area['XOSC']/left,left,area['XMIX']/left)
    x=3+left
    for k in ('XAGC','XLIMIT'):
        block(k,x,3,area[k]/top,top)
        x+=area[k]/top
    block('IF',3,h-3-area['IF']/rest,rest,area['IF']/rest)
    block('XDET',3+rest,3,right,area['XDET']/right)
    block('XBUF',3+rest,3+area['XDET']/right,right,area['XBUF']/right)
    for i,(t,v) in enumerate([('Planning rectangle',f'{w*h:,.0f} µm²'),
                              ('Core with allowances',f'{total:,.0f} µm²'),
                              ('Unallocated estimate',f'{w*h-total:,.0f} µm²   /   {(1-total/(w*h))*100:.1f}%')]):
        y=241+108*i
        body.extend([txt(1112,y,t,22,DIM),txt(1112,y+43,v,31,RF,bold=True)])
    body.extend([line(1112,534,1520,534,GRID),txt(1112,585,'Place first in Magic',24,INK,bold=True)])
    for i,t in enumerate(['C15  •  12 pF AGC hold','About 77.3 µm square','', 'R10, R12, R13, R18, R31',
                          '10 MΩ each, about 1.75 mm','of poly to fold per resistor.','','Check contacts, guards, routing','and shuttle keepouts.']):
        body.append(txt(1112,628+32*i,t,21,DIM))
    body.append(txt(65,942,'Block areas are proportional. Grey shows the residual budget. Positions, gaps and pad locations are unverified.',22,DIM))
    (HERE/'four-tiles.svg').write_text(svg(1580,975,'\n'.join(body),'05F four-tile planning study'),encoding='utf-8')


def hierarchy_views():
    """Print the shared Xschem hierarchy and apply the service drawing palette."""
    views = [('board', 'tb', 1420, '-380 -500 2340 1108'),
             ('core', 'core', 1830, '-450 -360 1360 1020')]
    for name, cell, height, bounds in views:
        path = HERE / (name + '.svg')
        with tempfile.TemporaryDirectory() as tmp:
            export = Path(tmp) / 'view.svg'
            command = f'xschem print svg {{{export}}} 2400 {height} {bounds}'
            subprocess.run(['xschem', '--rcfile', 'xschemrc', '-x', '-q', '-r',
                            '--tcl', 'set dark_colorscheme 0', '--command', command,
                            f'receiver_stage05e_{cell}.sch'], cwd=ROOT/'xschem', check=True)
            data = export.read_text()
        for original, new in [('#222222', INK), ('#229900', EXT), ('#0044ee', RF),
                              ('#666600', EXT), ('#ffffff', PAPER)]:
            data = data.replace(original, new)
        data = data.replace('stroke-width: 1.2;', 'stroke-width: 1.8;')
        data = data.replace('<style type="text/css">', '<style type="text/css">\ntext {font-family: DejaVu Sans, sans-serif;}')
        path.write_text('\n'.join(line.rstrip() for line in data.splitlines())+'\n',encoding='utf-8')


def publish():
    front()
    tuned()
    boost()
    audio()
    verify()
    lists()
    floorplan()
    poster=[]
    for n,(dx,dy) in origin.items():
        background,drawing=sheets[n]
        content='\n'.join(background+drawing)
        poster.append(f'<g transform="translate({dx} {dy})">\n{content}\n</g>')
    (HERE/'receiver.svg').write_text(svg(2*W,2*H,'\n'.join(poster),'05F • Full AM receiver'),encoding='utf-8')
    if '--xschem' in sys.argv:
        hierarchy_views()
    if '--pdf' in sys.argv:
        with tempfile.TemporaryDirectory() as folder:
            pages=[]
            for n,(background,drawing) in sheets.items():
                file=Path(folder)/f'page{n}.svg'
                file.write_text(svg(W,H,'\n'.join(background+drawing),f'05F • Sheet {n}'),encoding='utf-8')
                pages.append(file.with_suffix('.pdf'))
                subprocess.run(['inkscape',file,'-o',pages[-1]],check=True)
            subprocess.run(['pdfunite',*pages,HERE/'receiver.pdf'],check=True)


if __name__=='__main__':
    publish()
