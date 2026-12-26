#!/usr/bin/env python3
"""pics.py dump.json...：從測試伺服器的真實資料畫 docs 的圖"""
import json, sys, numpy as np
from render import *; from scenes import mob, G
D = {}
for f in sys.argv[1:]:
    for s in json.load(open(f)): D.setdefault(s['id'], []).append(s)
def draw(s, W, H, span=10, pitch=26):
    bx = []
    for e in s['e']: bx += mob(e) if 'mob' in e else [(e['b'], np.array(e['m']).reshape(4, 4).T, e['l'])]
    g = []
    for x, y, z, b in s['g']:
        if abs(y) > 3: continue
        c = '%02x%02x%02x' % G.get(b, (116, 148, 78)); q = int(abs(x*7+z*13)) % 3; k = 'gr'+c+str(q); C[k] = '%02x%02x%02x' % tuple(min(255, int(int(c[i:i+2], 16)*(1+.03*(q-1)))) for i in (0, 2, 4)); m = np.eye(4); m[:3, 3] = [x, y-1, z]; g.append((k, m, False))
    return smooth(g+bx, W, H, yaw=s['yaw']-28, pitch=pitch, ctr=[0, .8, 0], span=span, gr=0)
def rough(s): return sum(abs(g[1]) for g in s['g'])-0.3*s['n']
def page(ids, file, cols, W, H, title, span=10):
    it = []; used = {}
    for i in ids:
        l = sorted(D[i], key=rough); n = used.get(i, 0); used[i] = n+1; it.append(draw(l[n % len(l)], W, H, span if i not in ('balloon.ready', 'balloon.sheep', 'sign.lookout') else 14))
    rows = (len(it)+cols-1)//cols; out = Image.new('RGB', (cols*W, rows*H+34), (150, 176, 196)); d = ImageDraw.Draw(out)
    for k, im in enumerate(it): out.paste(im, (k % cols*W, 34+k//cols*H))
    d.text((12, 6), title, fill=(30, 36, 44), font=font(18)); out.save(file)
O = HERE+'/../docs/'
page(['camp.traveller', 'inn.tea', 'sign.crossroads', 'balloon.ready', 'weather.mill', 'pot.cook' if 'pot.cook' in D else 'camp.hunter', 'shrine.pilgrim', 'camp.snowed', 'ice.fisher'], O+'encounters.png', 3, 500, 370, '色塊示意圖，不是遊戲截圖  Block-colour preview, not a game screenshot')
page(['mix.camp', 'mix.kitchen', 'mix.landmark', 'mix.cart', 'mix.garden', 'mix.winter', 'mix.camp', 'mix.kitchen', 'mix.workshop', 'mix.landmark', 'mix.cart', 'mix.beasts'], O+'mix.png', 4, 380, 300, '自由組合：同一套規則抽出來的 12 個  Free mix: twelve results from the same rules')
page(['tiny.castle', 'door.occupied', 'giant.boot', 'animals.court', 'fortune.chicken', 'balloon.sheep'], O+'absurd.png', 3, 500, 350, '離譜的：大約 100 個裡 4 個  The absurd ones: about 4 in 100', 8)
page(['fishing.stall', 'fishing.night', 'fishing.smokehouse', 'fishing.shore', 'peddler.scout', 'peddler.peddler', 'peddler.swap', 'peddler.llama', 'fishing.cats'], O+'trades.png', 3, 500, 370, '買賣的：色塊示意圖，不是遊戲截圖  Traders: block-colour preview, not a game screenshot')
page(['nether.camp', 'nether.icebar', 'nether.portal', 'piglin.market', 'piglin.toll', 'nether.spa', 'end.camp', 'end.wings', 'end.voidfish', 'ender.museum', 'ender.garden', 'ender.umbrellas'], O+'worlds.png', 3, 500, 370, '地獄和終界：色塊示意圖，不是遊戲截圖  Nether and End: block-colour preview, not a game screenshot')
