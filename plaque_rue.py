#!/usr/bin/env python3
"""Plaque de rue bleue. Usage : python3 plaque_rue.py "Rue de la Loge" ["Place Jean Jaurès" ...]"""
import os, re, sys, unicodedata
from xml.sax.saxutils import escape
os.makedirs('plaques',exist_ok=True)
TYPE=r"^(Rue|Place|Avenue|Boulevard|Allée|Impasse|Passage|Esplanade|Quai|Cours|Chemin|Square|Pont|Montée|Traverse)\s+((?:de la |de l'|du |des |de |d')?)(.+)$"
def plaque(nom):
    m=re.match(TYPE,nom,re.I); haut=(m[1]+' '+m[2]).strip() if m else ''; bas=(m[3] if m else nom).upper()
    def t(s,y,size,maxw=500):
        fit=' textLength="%d" lengthAdjust="spacingAndGlyphs"'%maxw if len(s)*size*.66>maxw else ''
        return '<text x="280" y="%d" font-size="%d" font-weight="700" font-family="Times New Roman, Liberation Serif, serif" fill="#fff" text-anchor="middle"%s>%s</text>'%(y,size,fit,escape(s))
    body=(t(haut,128,68)+t(bas,238,78)) if haut else t(bas,193,84)
    svg='<svg xmlns="http://www.w3.org/2000/svg" width="560" height="330" viewBox="0 0 560 330"><rect width="560" height="330" rx="40" fill="#123f7c"/><rect x="18" y="18" width="524" height="294" rx="28" fill="none" stroke="#fff" stroke-width="7"/>%s</svg>'%body
    slug=re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFKD',nom).encode('ascii','ignore').decode().lower()).strip('-')
    open('plaques/%s.svg'%slug,'w').write(svg)
for n in sys.argv[1:] or ['Rue de la République','Place de la Mairie','Avenue Victor Hugo','Boulevard Jean Jaurès','Impasse des Oliviers','Chemin de la Fontaine']: plaque(n)
