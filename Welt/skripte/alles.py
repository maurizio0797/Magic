"""Baut Kirchen, Tor, Buden und Zauberbaum: python alles.py ../../Spiel/daten"""
import sys,os,time
from concurrent.futures import ProcessPoolExecutor
import orte,natur,bau
AUF=[*range(len(orte.ORTE)),'baum']
def eins(a):
    r=natur.alle() if a=='baum' else [orte.ORTE[a]()]; out=[]
    for b in r: q=bau.Bau(b.name); q.fert=b.fert; q.r=None; out.append(q)
    return out
if __name__=='__main__':
    t=time.time(); ziel=sys.argv[1]
    with ProcessPoolExecutor(4) as ex: B=[b for r in ex.map(eins,AUF) for b in r]
    bau.speichern(B,f'{ziel}/bauten.glb')
    print(' '.join(f'{b.name}:{len(b.fert[5])}' for b in B)); print('MB %.1f'%(os.path.getsize(f'{ziel}/bauten.glb')/1e6),'Sekunden %.0f'%(time.time()-t))
