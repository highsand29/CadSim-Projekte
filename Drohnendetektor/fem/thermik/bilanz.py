"""Unabhängige Energiebilanz eines Thermik-Laufs aus Knotentemperaturen (job.frd) und den Randbedingungen
in job.inp (DFLUX, FILM, RADIATE), Flächenintegral exakt für quadratische Dreiecke.
Aufruf: python bilanz.py runs/<tag>  ->  Summe der Randwärmeströme hinein; Soll = -Quelle (power_W)."""
import sys, re, numpy as np
sys.path.insert(0, '/home/user/Simulations/sim-toolchain')
from toolchain import ccx
from pathlib import Path
wd = Path(sys.argv[1])
nodes = ccx.read_nodes(wd/'mesh.inp')
# Elemente
el = {}; mode=False
for l in open(wd/'mesh.inp'):
    if l.startswith('*'):
        mode = l.upper().startswith('*ELEMENT'); continue
    if mode and l.strip():
        v=[int(x) for x in l.replace(',',' ').split()]; el[v[0]]=v[1:]
# T aus frd
T={}; inb=False
for l in open(wd/'job.frd'):
    if l.startswith('    1PSTEP'): pass
    if l.startswith(' -4  NDTEMP'): inb=True; T={}; continue
    if inb:
        if l.startswith(' -3'): inb=False; continue
        if l.startswith(' -1'): T[int(l[3:13])]=float(l[13:25])
FN={1:(0,1,2,4,5,6),2:(0,3,1,7,8,4),3:(1,3,2,8,9,5),4:(2,3,0,9,7,6)}
def faceint(e,f,fun):
    c=[el[e][i] for i in FN[f]]
    X=np.array([nodes[n] for n in c]); t=np.array([T[n] for n in c])
    # 6-Knoten-Dreieck, 3-Punkt-Gauss (Mittelkanten) -> exakt für quadr.
    A=0.5*np.linalg.norm(np.cross(X[1]-X[0],X[2]-X[0]))
    # Werte an Kantenmitten (Knoten 3,4,5) mit Gewicht 1/3 = exakt für quadratisch
    return A*np.mean([fun(t[i]) for i in (3,4,5)]), A
inp=open(wd/'job.inp').read()
sig=5.67e-14; tot=0; area={}
def surf(name): return ccx.read_surface(wd/'mesh.inp', name)
for blk,kind in [('*DFLUX','d'),('*FILM','f')]:
    for m in re.finditer(re.escape(blk)+r'\n((?: .*\n)+)', inp):
        for l in m.group(1).splitlines():
            p=[x.strip() for x in l.split(',')]
            if kind=='d' and p[1]=='S1':
                q=float(p[2]); s=sum(faceint(e,f,lambda x:1.0)[0] for e,f in surf(p[0])); tot+=q*s; print('dflux',p[0],q*s)
            if kind=='d' and p[1]=='BF':
                print('BF',p[0])
            if kind=='f':
                Ti,h=float(p[2]),float(p[3]); s=sum(faceint(e,f,lambda x:h*(x-Ti))[0] for e,f in surf(p[0])); tot-=s; print('film',p[0],-s)
m=re.search(r'\*RADIATE\n((?: .*\n)+)', inp); rad=0
for l in m.group(1).splitlines():
    p=[x.strip() for x in l.split(',')]; e=int(p[0]); f=int(p[1][1:]); Ti=float(p[2]); eps=float(p[3])
    rad-=faceint(e,f,lambda x:eps*sig*((x+273.15)**4-(Ti+273.15)**4))[0]
print('rad',rad); tot+=rad
print('Summe Rand (hinein)',tot)
