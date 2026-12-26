#!/usr/bin/env python3
"""Construit le pack : PNG (512 px) et GLB (panneau + dos + poteau) depuis svg/, variantes du feu, CREDITS.md."""
import io, json, math, os, re, struct, copy
import resvg_py
from PIL import Image

idx = json.load(open('index.json'))
os.makedirs('png', exist_ok=True); os.makedirs('glb/panneaux', exist_ok=True); os.makedirs('glb/feux', exist_ok=True)

def clean(s):
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = re.sub(r'<metadata\b.*?</metadata>', '', s, flags=re.S)
    s = re.sub(r'<sodipodi:namedview\b[^>]*?(/>|>.*?</sodipodi:namedview>)', '', s, flags=re.S)
    return re.sub(r'\s(inkscape|sodipodi):[\w-]+="[^"]*"', '', s)

def width(c):   # largeur réelle de la plaque (m), gamme urbaine
    if c.startswith('EB'): return 1.2
    if re.match(r'(AB4|AB6|AB7|B30|B5[1-5])', c): return .7
    if c.startswith(('A', 'AK')): return .9
    if c.startswith('C'): return .6
    return .65

def write_glb(path, js, blob):
    j = json.dumps(js, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    blob += b'\0' * (-len(blob) % 4)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)))
        f.write(struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)

def sign_glb(path, code, png, w, h):
    blob = bytearray(); views = []; acc = []
    def view(b):
        blob.extend(b'\0' * (-len(blob) % 4)); views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(b)}); blob.extend(b); return len(views) - 1
    def attr(rows, typ):
        flat = [v for r in rows for v in r]
        a = {'bufferView': view(struct.pack('<%df' % len(flat), *flat)), 'componentType': 5126, 'count': len(rows), 'type': typ}
        if typ == 'VEC3': a['min'] = [min(c) for c in zip(*rows)]; a['max'] = [max(c) for c in zip(*rows)]
        acc.append(a); return len(acc) - 1
    def prim(P, N, I, mat, UV=None):
        at = {'POSITION': attr(P, 'VEC3'), 'NORMAL': attr(N, 'VEC3')}
        if UV: at['TEXCOORD_0'] = attr(UV, 'VEC2')
        acc.append({'bufferView': view(struct.pack('<%dH' % len(I), *I)), 'componentType': 5123, 'count': len(I), 'type': 'SCALAR'})
        return {'attributes': at, 'indices': len(acc) - 1, 'material': mat}
    y0, y1, x = 2.25, 2.25 + h, w / 2
    front = prim([(-x, y0, .045), (x, y0, .045), (x, y1, .045), (-x, y1, .045)], [(0, 0, 1)] * 4, [0, 1, 2, 0, 2, 3], 0, [(0, 1), (1, 1), (1, 0), (0, 0)])
    back = prim([(x, y0, .032), (-x, y0, .032), (-x, y1, .032), (x, y1, .032)], [(0, 0, -1)] * 4, [0, 1, 2, 0, 2, 3], 1, [(1, 1), (0, 1), (0, 0), (1, 0)])
    n, r, top = 12, .03, y1 - min(.1, h / 2); P = []; N = []; I = []
    for i in range(n + 1):
        a = i / n * 2 * math.pi; c, s = math.cos(a), math.sin(a)
        P += [(r * c, 0, r * s), (r * c, top, r * s)]; N += [(c, 0, s)] * 2
    for i in range(n):
        k = i * 2; I += [k, k + 1, k + 2, k + 2, k + 1, k + 3]
    pole = prim(P, N, I, 2)
    img = view(png)
    def pbr(rgb, **kw): return dict({'pbrMetallicRoughness': dict({'baseColorFactor': rgb + [1], 'metallicFactor': 0, 'roughnessFactor': .7})}, **kw)
    face = pbr([1, 1, 1], name='face', alphaMode='MASK'); face['pbrMetallicRoughness']['baseColorTexture'] = {'index': 0}
    # dos : gris uni découpé à la forme du panneau (texture grise qui reprend la transparence de la face)
    im = Image.open(io.BytesIO(png)).convert('RGBA'); grey = Image.new('RGBA', im.size, (140, 144, 147, 0)); grey.putalpha(im.getchannel('A'))
    o = io.BytesIO(); grey.save(o, 'PNG', optimize=True); img2 = view(o.getvalue())
    dos = pbr([1, 1, 1], name='dos', alphaMode='MASK'); dos['pbrMetallicRoughness']['baseColorTexture'] = {'index': 1}
    write_glb(path, {'asset': {'version': '2.0', 'generator': 'signalisation-france', 'copyright': code + ' : voir CREDITS.md (Wikimedia Commons)'},
        'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': code}], 'meshes': [{'name': code, 'primitives': [front, back, pole]}],
        'materials': [face, dos, pbr([.27, .28, .29], name='poteau')], 'images': [{'bufferView': img, 'mimeType': 'image/png'}, {'bufferView': img2, 'mimeType': 'image/png'}],
        'samplers': [{'wrapS': 33071, 'wrapT': 33071}], 'textures': [{'sampler': 0, 'source': 0}, {'sampler': 0, 'source': 1}],
        'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': len(blob) + (-len(blob) % 4)}]}, bytes(blob))

failed = []
for e in idx:
    src = 'svg/' + e['file']; name = e['file'][:-4]
    try:
        s = open(src, encoding='utf-8').read()
        if '<metadata' in s or '<!--' in s: s = clean(s); open(src, 'w', encoding='utf-8').write(s)
        wide = e['w'] >= e['h']
        png = bytes(resvg_py.svg_to_bytes(svg_string=s, dpi=96, **({'width': 512} if wide else {'height': 512})))
        im = Image.open(io.BytesIO(png)).convert('RGBA'); assert im.getbbox()
        o = io.BytesIO(); im.save(o, 'PNG', optimize=True); png = o.getvalue()
        open('png/' + name + '.png', 'wb').write(png)
        w = width(e['code']); sign_glb('glb/panneaux/' + name + '.glb', e['code'], png, w, w * im.height / im.width)
    except Exception as x:
        failed.append((e['code'], str(x)[:100]))

# feu tricolore : modèle CC BY 4.0 de matsi_mus, mis à 3,3 m, un fichier par état
b = open('source/feu.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]
base = json.loads(b[20:20 + n]); binary = b[28 + n:]
k = 3.3 / 16.87
for state in ('rouge', 'orange', 'vert', 'eteint'):
    j = copy.deepcopy(base); j['nodes'].append({'name': 'echelle', 'scale': [k, k, k], 'children': list(j['scenes'][0]['nodes'])}); j['scenes'][0]['nodes'] = [len(j['nodes']) - 1]
    for m in j['materials']:
        p = m.setdefault('pbrMetallicRoughness', {}); nm = m.get('name', '')
        if nm.endswith('_light'):
            col = {'red_light': ('rouge', [1, .03, .02]), 'yellow_light': ('orange', [1, .45, 0]), 'green_light': ('vert', [0, 1, .25])}[nm]
            on = col[0] == state
            p['baseColorFactor'] = [c * (1 if on else .06) for c in col[1]] + [1]; m['emissiveFactor'] = col[1] if on else [0, 0, 0]
        elif nm in ('metall_pole', 'Material.001'):
            p['baseColorFactor'] = [.012, .016, .02, 1]; p['roughnessFactor'] = .5
    j['asset']['copyright'] = 'low poly Europe Traffic Light, matsi_mus, CC BY 4.0, modifié'
    write_glb('glb/feux/feu-tricolore-%s.glb' % state, j, binary)

with open('CREDITS.md', 'w') as f:
    f.write('# Crédits\n\n## Feu tricolore\n\n« low poly Europe Traffic Light » par [matsi_mus](https://sketchfab.com/matsi_mus), [source](https://sketchfab.com/3d-models/low-poly-europe-traffic-light-efb70b6a20ee4eab8b4d7958daae3614), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Modifié : échelle 3,3 m, couleurs, un fichier par état.\n\n## Panneaux (Wikimedia Commons)\n\n| Code | Auteur | Licence | Source |\n|---|---|---|---|\n')
    for e in sorted(idx, key=lambda e: e['code']):
        f.write('| %s | %s | %s | [fichier](%s) |\n' % (e['code'], (e['auteur'] or 'non indiqué').replace('|', '/').replace('\n', ' '), e['licence'], e['page']))
print('ok', len(idx) - len(failed), 'echecs', len(failed), failed[:15])
