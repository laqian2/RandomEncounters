#!/usr/bin/env python3
"""scenes.py dump.json 輸出前綴 [每頁幾張]：把測試伺服器裡真的實體畫成色塊圖"""
import json, sys, numpy as np, math
from render import *
M = dict(piglin=('e0a080', '7a4a2a'), piglin_brute=('e0a080', '3a2a20'), zombified_piglin=('c08a70', '6a7a40'), hoglin=('b07050', '7a4a38'), strider=('a03a3a', 'a03a3a'), magma_cube=('5a1a08', '5a1a08'), wither_skeleton=('2a2a2a', '2a2a2a'), enderman=('161616', '161616'), endermite=('3a2a4a', '3a2a4a'), axolotl=('f0a8c8', 'f0a8c8'), pig=('e8a0a0', 'e8a0a0'), sheep=('e4e0d8', 'e4e0d8'), cow=('4a3527', '4a3527'), parrot=('c0302a', 'c0302a'), wolf=('c8c4c0', 'c8c4c0'), goat=('d8d0c4', 'd8d0c4'), donkey=('7a6a5a', '7a6a5a'), rabbit=('a08060', 'a08060'), camel=('d8b070', 'd8b070'), turtle=('4a8a4a', '4a8a4a'), cave_spider=('1c3a48', '1c3a48'), villager=('bd8b72', '6b4a35'), wandering_trader=('bd8b72', '3a5a9a'), zombie=('5a8a4a', '2a8a8a'), skeleton=('c8c8c8', 'b0b0b0'), stray=('a8b8c0', '708088'), husk=('9a8a5a', '7a6a40'), spider=('3a3230', '3a3230'), creeper=('5aa84a', '5aa84a'), witch=('bd8b72', '4a2a5a'), llama=('d8c8a0', 'd8c8a0'), horse=('7a4a25', '7a4a25'), cat=('d08a40', 'd08a40'), chicken=('f0f0f0', 'f0f0f0'), slime=('6ac060', '6ac060'), pillager=('909a9a', '4a3a35'), vindicator=('909a9a', '303a40'), fox=('d87a2a', 'd87a2a'), polar_bear=('f0f0ec', 'f0f0ec'), drowned=('4a8a80', '3a6a70'))
G = dict(netherrack=(98, 38, 38), soul_sand=(81, 62, 51), soul_soil=(76, 58, 47), crimson_nylium=(131, 31, 31), warped_nylium=(43, 114, 101), basalt=(80, 79, 85), blackstone=(42, 36, 41), gravel=(131, 127, 126), end_stone=(219, 223, 158), nether_quartz_ore=(118, 66, 62), grass_block=(116, 148, 78), snow_block=(236, 242, 244), ice=(150, 185, 235), packed_ice=(141, 180, 250), sand=(219, 207, 163), red_sand=(190, 102, 33), podzol=(92, 64, 30))
def mob(e):
    x, y, z, w, h = e['m']; hd, bd = M.get(e['mob'], ('ff00ff', 'ff00ff')); out = []; r = rot(0, -e['y'], 0); four = e['mob'] in ('llama', 'horse', 'cat', 'fox', 'polar_bear', 'chicken', 'pig', 'sheep', 'cow', 'wolf', 'goat', 'donkey', 'rabbit', 'camel', 'turtle', 'parrot', 'axolotl', 'hoglin')
    def b(col, cx, cy, cz, sx, sy, sz):
        C['mob'+col] = col; m = np.eye(4); sz3 = np.array([sx, sy, sz]); m[:3, :3] = r*sz3; m[:3, 3] = np.array([x, y, z])+r@(np.array([cx, cy, cz])-sz3/2); out.append(('mob'+col, m, False))
    if e['mob'] in ('spider', 'slime', 'cave_spider', 'magma_cube', 'endermite'): b(bd, 0, h*.55, 0, w, h*.7, w); b('a02020' if e['mob'] == 'spider' else '305a2a', w*.2, h*.65, w*.5, w*.12, h*.15, .03); b('a02020' if e['mob'] == 'spider' else '305a2a', -w*.2, h*.65, w*.5, w*.12, h*.15, .03)
    elif four: b(bd, 0, h*.5, 0, w*.7, h*.35, w*1.1); [b(bd, a*w*.25, h*.17, c*w*.4, w*.16, h*.34, w*.16) for a in (-1, 1) for c in (-1, 1)]; b(hd, 0, h*.8, w*.6, w*.4, h*.35, w*.4)
    else: b(bd, 0, h*.38, 0, w*.85, h*.76, w*.5); b(hd, 0, h*.88, 0, w*.8, h*.25, w*.8); b('202020', 0, h*.9, w*.41, w*.5, h*.04, .02)
    return out
if __name__ == '__main__':
    D = json.load(open(sys.argv[1])); per = int(sys.argv[3]) if len(sys.argv) > 3 else 9; it = []
    for s in D:
        bx = []; 
        for e in s['e']:
            if 'mob' in e: bx += mob(e)
            else: bx.append((e['b'], np.array(e['m']).reshape(4, 4).T, e['l']))
        base = [g for g in s['g'] if abs(g[0]) < 5.5 and abs(g[2]) < 5.5]; gx = []
        for x, y, z, b in s['g']:
            if y > 3 or y < -3: continue
            c = '%02x%02x%02x' % G.get(b, (116, 148, 78)); k = 'gr'+c+str(int(abs(x*7+z*13)) % 3); f = 1+.03*(int(abs(x*7+z*13)) % 3-1); C[k] = '%02x%02x%02x' % tuple(min(255, int(int(c[i:i+2], 16)*f)) for i in (0, 2, 4)); m = np.eye(4); m[0, 0] = m[2, 2] = 1; m[:3, 3] = [x, y-1, z]; gx.append((k, m, False))
        # 從正面看：最近的展示物朝向
        yaw = s.get('yaw', 0); it.append((s['id']+f"  ({s['n']})", smooth(gx+bx, 600, 420, yaw=yaw-28, pitch=30, ctr=[0, .7, 0], span=11.5, gr=0)))
    for k in range(0, len(it), per): sheet(it[k:k+per], f'{sys.argv[2]}{k//per}.png', cols=3, W=600, H=420)
