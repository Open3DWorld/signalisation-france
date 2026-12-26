#!/usr/bin/env python3
"""Marquages au sol (vus de dessus, haut = sens de circulation) : SVG en mètres + PNG transparent."""
import os, resvg_py
os.makedirs('marquages/svg',exist_ok=True); os.makedirs('marquages/png',exist_ok=True)
W='#efede6'
def poly(p): return '<polygon points="%s" fill="%s"/>'%(' '.join('%g,%g'%q for q in p),W)
def rect(x,y,w,h): return '<rect x="%g" y="%g" width="%g" height="%g" fill="%s"/>'%(x,y,w,h,W)
def line(d,w=.25): return '<path d="%s" fill="none" stroke="%s" stroke-width="%g" stroke-linejoin="round"/>'%(d,W,w)
head=poly([(.75,0),(1.3,1.6),(.2,1.6)])
def side(s): # flèche tournante, s=-1 gauche
    x=.75+s*.55; tip=.75+s*1.2
    return line('M.75,3.2 Q.75,2.3 %g,2.3'%x,.3)+poly([(tip,2.3),(x-s*.05,1.7),(x-s*.05,2.9)])
M={
 'passage-pieton-6m':(6,2.5,''.join(rect(i,0,.5,2.5) for i in [x+.25 for x in range(6)])),
 'ligne-continue-10m':(.12,10,rect(0,0,.12,10)),
 'ligne-discontinue-13m':(.12,13,rect(0,0,.12,3)+rect(0,13/2-1.5,.12,3)+rect(0,10,.12,3)),
 'ligne-stop-3m':(3,.5,rect(0,0,3,.5)),
 'cedez-le-passage-3m':(3,.5,''.join(rect(i*.72,0,.5,.5) for i in range(4))),
 'triangle-cedez':(1.5,4,line('M.12,.1 L1.38,.1 L.75,3.8 Z',.16)),
 'fleche-tout-droit':(1.5,5,head+rect(.6,1.5,.3,3.5)),
 'fleche-gauche':(3,5,'<g transform="translate(1.5,0)">'+side(-1)+rect(.6,3.15,.3,1.85)+'</g>'),
 'fleche-droite':(3,5,side(1)+rect(.6,3.15,.3,1.85)),
 'fleche-tout-droit-gauche':(3,5,'<g transform="translate(1.5,0)">'+head+rect(.6,1.5,.3,3.5)+side(-1)+'</g>'),
 'fleche-tout-droit-droite':(3,5,head+rect(.6,1.5,.3,3.5)+side(1)),
 'velo':(1.6,2.0,''.join('<ellipse cx="%g" cy="1.35" rx=".33" ry=".56" fill="none" stroke="%s" stroke-width=".09"/>'%(x,W) for x in (.4,1.2))+line('M.4,1.35 L.62,.6 L1.02,.6 L.8,1.35 Z M.62,.6 L.8,1.35 M1.2,1.35 L.98,.3 L1.2,.3 M.45,.45 L.75,.45 M.62,.6 L.6,.45',.09)),
}
def letters(word):  # capitales allongées, tracées en segments (aucune police requise)
    G={'S':'M1,0 L0,0 L0,.5 L1,.5 L1,1 L0,1','T':'M0,0 L1,0 M.5,0 L.5,1','O':'M0,0 L1,0 L1,1 L0,1 Z','P':'M0,1 L0,0 L1,0 L1,.5 L0,.5','B':'M0,0 L.85,0 L.85,.5 L0,.5 M.85,.5 L1,.5 L1,1 L0,1 L0,0','U':'M0,0 L0,1 L1,1 L1,0'}
    lw,h,gap=.42,2.6,.2; s=''
    for i,c in enumerate(word):
        x=.1+i*(lw+gap)
        d=' '.join('%s%g,%g'%(t[0] if t[0] in 'ML' else '',x+float(t.lstrip('ML').split(',')[0])*lw,.1+float(t.split(',')[1])*h) if t!='Z' else 'Z' for t in G[c].split())
        s+=line(d,.14)
    return (len(word)*(lw+gap), h+.2, s)
M['mot-stop']=letters('STOP'); M['mot-bus']=letters('BUS')
for n,(w,h,body) in M.items():
    svg='<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %g %g">%s</svg>'%(round(w*100),round(h*100),w,h,body)
    open('marquages/svg/%s.svg'%n,'w').write(svg); open('marquages/png/%s.png'%n,'wb').write(bytes(resvg_py.svg_to_bytes(svg_string=svg)))
print(len(M))
