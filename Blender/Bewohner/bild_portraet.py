"""Portraet fuer das Gespraechsfenster, freigestellt: python bild_portraet.py <figur> [zielordner]"""
import sys; from bild import *
n=sys.argv[1]; Z=os.path.abspath(sys.argv[2] if len(sys.argv)>2 else '../../Spiel/bewohner/bild'); os.makedirs(Z,exist_ok=True)
setup(); c=getattr(leute,n)(); S=bpy.context.scene; S.render.threads_mode='FIXED'; S.render.threads=2; licht(S); S.render.film_transparent=True
next(x for x in bpy.data.worlds['w'].node_tree.nodes if x.type=='BACKGROUND').inputs[0].default_value=(.40,.38,.62,1)
hut={'krix':1.0,'jupp':.25,'wido':.35,'funkel':.45,'nubbi':.3,'grom':.1}.get(n,0); hoch=c.R*(4.7+hut*1.1); p=f'/tmp/p_{n}.png'
aufnahme(S,(0,c.H.y*.7,c.H.z+c.R*(1.35+hut)-hoch/2),hoch,.30,.03,(328,376),p,40,c.h/1.7); f=f'{Z}/{c.name}.webp'; Image.open(p).save(f,quality=84,method=6); os.remove(p); print(f,os.path.getsize(f))
