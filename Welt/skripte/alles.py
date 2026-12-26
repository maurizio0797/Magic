"""Baut alle Modelle der Welt: python alles.py <ordner> [name,name]"""
import sys,os,json,time
from concurrent.futures import ProcessPoolExecutor
import haeuser,orte,natur,bau
AUF=[('h',i) for i in range(len(haeuser.LISTE))]+[('o',i) for i in range(len(orte.ORTE))]+[('n',0)]
def eins(a):
    k,i=a; r=[haeuser.haus(**haeuser.LISTE[i])] if k=='h' else [orte.ORTE[i]()] if k=='o' else natur.alle(); out=[]
    for b in r: q=bau.Bau(b.name); q.fert=b.fert; q.licht=b.licht; q.box_=b.box_; q.extra=b.extra; q.r=None; out.append(q)
    return out
if __name__=='__main__':
    t=time.time(); ziel=sys.argv[1]
    with ProcessPoolExecutor(4) as ex: B=[b for r in ex.map(eins,AUF) for b in r]
    bau.speichern(B,f'{ziel}/bauten.glb'); json.dump({b.name:dict(licht=b.licht,box=b.box_,**b.extra) for b in B},open(f'{ziel}/bauten.json','w'),separators=(',',':'))
    print(' '.join(f'{b.name}:{len(b.fert[5])}' for b in B)); print('MB %.1f'%(os.path.getsize(f'{ziel}/bauten.glb')/1e6),'Sekunden %.0f'%(time.time()-t))
    if len(sys.argv)>2:
        for b in B: bau.speichern([b],f'{sys.argv[2]}/{b.name}.glb')
        N={b.name:b for b in B}
        for b in B:
            if b.name.endswith('_laub') and b.name[:-5] in N: bau.speichern([N[b.name[:-5]],b],f'{sys.argv[2]}/{b.name[:-5]}.glb')
