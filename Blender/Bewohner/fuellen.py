"""Fuellt die Luecken zwischen den Textur-Stuecken mit der Nachbarfarbe.
Sonst mischt die Grafikkarte aus der Entfernung Schwarz in die Raender."""
import numpy as np
from scipy.ndimage import distance_transform_edt,gaussian_filter
def fuell(a,leer,nah=16):
    if leer.all() or not leer.any(): return a
    d,i=distance_transform_edt(leer,return_indices=True); r=a[i[0],i[1]]
    w=np.dstack([gaussian_filter(r[:,:,c],nah/2) for c in range(3)]); t=np.clip((d-nah/2)/(nah/2),0,1)[:,:,None]   # weit weg weich: kleine Dateien
    return (r*(1-t)+w*t).astype('f4')
def alle(T):          # T: Name -> Bild (h,w,3), 0..1
    T=dict(T); T['BaseColor']=fuell(T['BaseColor'],T['BaseColor'].max(2)<=.5/255); T['ORM']=fuell(T['ORM'],T['ORM'][:,:,1]<=.5/255); return T
