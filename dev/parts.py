#!/usr/bin/env python3
"""產生 src/main/resources/parts/。改造型請改這裡，再跑 python3 dev/parts.py"""
import re, math, os
OUT = []
def n(v):
    s = f"{v:.3f}".rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s
class Part:
    def __init__(s, id, foot, note, **k): s.id, s.foot, s.note, s.k, s.p, s.spots = id, foot, note, k, [], []; OUT.append(s)
    def box(s, b, x, y, z, sx, sy, sz, rx=0, ry=0, rz=0, f=''):
        l = f"{b} {n(x)} {n(y)} {n(z)} | {n(sx)} {n(sy)} {n(sz)}"
        if rx or ry or rz: l += f" | {n(rx)} {n(ry)} {n(rz)}"
        if f: l += ('' if rx or ry or rz else ' | 0 0 0') + ' | ' + f
        s.p.append(l); return s
    def item(s, i, x, y, z, size, rx=0, ry=0, rz=0, f=''): return s.box('item:'+i, x, y, z, size, size, size, rx, ry, rz, f)
    def strip(s, b, a, c, w, t, f='', roll=0):
        """從 a 到 c 的長條，寬 w、厚 t"""
        d = [c[i]-a[i] for i in range(3)]; L = math.sqrt(sum(q*q for q in d))
        ry = math.degrees(math.atan2(d[0], d[2])); rx = -math.degrees(math.asin(max(-1, min(1, d[1]/L))))
        return s.box(b, *[(a[i]+c[i])/2 for i in range(3)], w, t, L, rx, ry, roll, f)
    def pole(s, a, c, t=0.09, b='$post[axis=z]', f=''): return s.strip(b, a, c, t, t, f)
    def spot(s, x, y, z, w, h, *do, once=False): s.spots.append((x, y, z, w, h, do, once)); return s

def disc(p, b, y, w, h, f=''):
    """正八角形：四塊長方形疊起來"""
    for i in range(4): p.box(b, 0, y, 0, w, h-0.002*i, w*0.4142, 0, i*45, 0, f)

def bedroll(p, x, z, yaw=0, b='$cloth'):
    p.box(b, x, 0.08, z, 0.75, 0.14, 1.75, 0, yaw)
    r = math.radians(yaw); p.box('white_wool', x-math.sin(r)*0.68, 0.19, z-math.cos(r)*0.68, 0.6, 0.12, 0.34, 0, yaw)

# ───────────── 住的地方 ─────────────
def a_tent(id, note, torn=False):
    p = Part(id, (1.5, 1.6), note); hw, hi = 1.3, 2.1
    for sd in (-1, 1):
        for k in range(2):
            for z in (-1, 0, 1):
                if torn and (sd, k, z) in ((1, 1, 1), (1, 1, 0), (-1, 1, -1)): continue
                t0, t1 = k/2, (k+1)/2
                a = (sd*hw*t0, hi*(1-t0), z*0.95); c = (sd*hw*t1, hi*(1-t1), z*0.95)
                if torn and (sd, k, z) == (1, 0, 1): c = (sd*0.42, 1.2, z*0.95+0.1)
                p.strip('$trim' if z == 0 else '$cloth', a, c, 0.95, 0.06)
        for e in (-1, 1):
            if torn and sd == 1 and e == 1: p.pole((1.9, 0.06, 1.7), (0.5, 0.12, 2.6)); continue
            p.pole((sd*(hw+0.02), 0, e*1.46), (-sd*0.16, hi+0.26, e*1.46))
    p.box('$post[axis=z]', 0, hi+0.02, 0, 0.09, 0.09, 3.2)
    if torn:
        p.box('$trim', 0.95, 0.05, 1.35, 1.0, 0.05, 0.8, 0, 24, 3); p.box('$cloth', -1.35, 0.04, -1.2, 0.7, 0.04, 0.9, 0, -30, -4)
        p.box('$cloth', 0, 0.35, -1.37, 2.1, 0.7, 0.05)
    else:
        for k in range(5): p.box('$trim', 0, hi*(k+0.5)/6, -1.37, 2*hw*(1-(k+1)/6), hi/6, 0.05)
        p.box('lantern[hanging=true]', 0, hi-0.36, 0.75, 0.5, 0.5, 0.5, f='glow')
    bedroll(p, -0.42, -0.25); p.spot(-0.42, 0, -0.25, 1.0, 0.5, 'rest')
    return p
a_tent('tent_a', 'A 字帳  Ridge tent')
a_tent('tent_torn', '被抓破的帳篷  Clawed-up tent', True)

p = Part('tent_lean', (1.7, 1.4), '單斜面遮雨布  Lean-to')
top, front, back = 2.05, 0.85, -1.25
for i, x in enumerate((-1.2, -0.4, 0.4, 1.2)):
    b = '$cloth' if i % 2 == 0 else '$trim'
    p.strip(b, (x, top, front), (x, 1.1, -0.15), 0.8, 0.06); p.strip(b, (x, 1.1, -0.15), (x, 0.02, back), 0.8, 0.06)
    p.strip(b, (x, top+0.02, front+0.02), (x, top-0.3, front+0.12), 0.8, 0.04)
for x in (-1.5, 1.5):
    p.pole((x, 0, front), (x, top+0.18, front), 0.1); p.pole((x, top, front), (x*1.08, 0, front+1.0), 0.03, 'oak_planks')
p.box('$post[axis=x]', 0, top, front, 3.3, 0.1, 0.1)
bedroll(p, 0.55, -0.15, 90); p.box('barrel[facing=up]', -1.0, 0.27, -0.1, 0.5, 0.54, 0.5)
p.spot(0.55, 0, -0.15, 1.3, 0.5, 'rest')

p = Part('tent_cone', (1.9, 1.9), '圓錐獸皮帳  Hide tipi')
N, R, H, TR = 9, 1.75, 2.75, 0.2
for i in range(N):
    a0 = math.pi/2 + 2*math.pi*i/N
    for k in range(3):
        if i == 0 and k < 2: continue
        t0, t1 = k/3, (k+1)/3; r0, r1 = R+(TR-R)*t0, R+(TR-R)*t1
        w = 2*math.tan(math.pi/N)*(r0*0.72+r1*0.28)
        p.strip('$trim' if k == 1 else '$cloth', (math.cos(a0)*r1, H*t1, math.sin(a0)*r1), (math.cos(a0)*r0, H*t0, math.sin(a0)*r0), w, 0.06)
for i in range(5):
    a = 2*math.pi*(i+0.25)/5; p.pole((math.cos(a)*1.55, 0.1, math.sin(a)*1.55), (-math.cos(a)*0.3, H+0.62, -math.sin(a)*0.3), 0.08)
# 掀開的門簾
p.strip('$cloth', (0.5, 1.6, 1.0), (0.95, 0.05, 1.75), 0.5, 0.05)
bedroll(p, 0, -0.55, 90); p.spot(0, 0, -0.4, 1.4, 0.5, 'rest')

p = Part('hammock', (2.1, 0.9), '吊床和遮陽布  Hammock under a tarp')
for x in (-1.9, 1.9):
    p.pole((x, 0, -0.5), (x, 2.3, 0.1), 0.11); p.pole((x, 0, 0.5), (x, 2.3, -0.1), 0.11)
pts = [(-1.85, 1.45), (-1.25, 0.95), (-0.6, 0.68), (0, 0.6), (0.6, 0.68), (1.25, 0.95), (1.85, 1.45)]
for i in range(6):
    a, c = pts[i], pts[i+1]; e = i in (0, 5)
    p.strip('oak_planks' if e else ('$trim' if i in (2, 3) else '$cloth'), (a[0], a[1], 0), (c[0], c[1], 0), 0.05 if e else 0.85, 0.05)
p.box('white_wool', -0.98, 0.95, 0, 0.3, 0.14, 0.6, 0, 0, -22)
p.box('$post[axis=x]', 0, 2.22, 0, 4.1, 0.08, 0.08)
for sd in (-1, 1):
    for x in (-0.95, 0.95): p.strip('$cloth' if x*sd > 0 else '$trim', (x, 2.27, 0), (x, 1.78, sd*0.95), 1.9, 0.05)
p.box('lantern[hanging=true]', 1.45, 1.95, 0, 0.45, 0.45, 0.45, f='glow')
p.spot(0, 0.4, 0, 1.6, 0.8, 'rest')

p = Part('tent_snow', (1.6, 1.7), '積雪的厚帳  Winter wall tent')
for sd in (-1, 1):
    p.box('$cloth', sd*1.3, 0.42, 0, 0.09, 0.84, 2.9)
    for z in (-0.97, 0, 0.97): p.strip('$trim' if z == 0 else '$cloth', (0, 1.85, z), (sd*1.42, 0.76, z), 0.97, 0.09)
    p.strip('snow_block', (sd*0.02, 1.93, -0.12), (sd*1.1, 1.1, -0.12), 2.5, 0.1)
    p.box('snow_block', sd*1.55, 0.1, -0.2, 0.45, 0.22, 2.3, 0, 0, -sd*14)
    p.box('$cloth', sd*0.82, 0.6, 1.4, 0.95, 1.2, 0.06)
    p.pole((sd*1.35, 0, 1.44), (-sd*0.14, 2.05, 1.44), 0.09)
p.box('$cloth', 0, 0.45, -1.42, 2.6, 0.9, 0.06); p.box('$cloth', 0, 1.1, -1.42, 1.9, 0.42, 0.06); p.box('$cloth', 0, 1.5, -1.42, 0.9, 0.42, 0.06)
p.box('$post[axis=z]', 0, 1.86, 0, 0.1, 0.1, 3.1)
p.box('lantern[hanging=true]', 0, 1.52, 0.9, 0.5, 0.5, 0.5, f='glow')
bedroll(p, -0.7, -0.35); bedroll(p, 0.6, -0.35, 0, '$trim'); p.box('polished_andesite', 0.7, 0.22, 0.85, 0.45, 0.44, 0.45); p.strip('polished_andesite', (0.75, 0.4, 0.85), (0.75, 2.2, 0.7), 0.13, 0.13)
p.spot(-0.7, 0, -0.35, 1.0, 0.5, 'rest'); p.k['smoke'] = (0.75, 2.3, 0.7)

p = Part('tent_dome', (1.6, 1.5), '樹枝和苔蘚的小窩  Branch and moss shelter')
for z, s in ((-1.1, 0.8), (-0.45, 1.0), (0.2, 1.0), (0.85, 0.9)):
    P = [(-1.25*s, 0), (-1.05*s, 0.95*s), (0, 1.6*s), (1.05*s, 0.95*s), (1.25*s, 0)]
    for i in range(4):
        p.strip('moss_block' if (i+int(z*10)) % 3 else '$leaf', (P[i][0], P[i][1], z), (P[i+1][0], P[i+1][1], z), 0.68, 0.1)
for z, s in ((1.2, 0.92),):
    P = [(-1.25*s, 0), (-1.05*s, 0.95*s), (0, 1.62*s), (1.05*s, 0.95*s), (1.25*s, 0)]
    for i in range(4): p.pole((*P[i], z), (*P[i+1], z), 0.1)
p.strip('moss_block', (0, 1.15, -1.35), (0, 0, -1.6), 1.7, 0.1)
bedroll(p, 0, -0.2); p.spot(0, 0, -0.2, 1.0, 0.5, 'rest')

# ───────────── 火 ─────────────
def fire(p, lit=True, s=1.0):
    p.box('campfire[lit=%s]' % str(lit).lower(), 0, 0.5*s, 0, s, s, s, f='glow' if lit else '')
    if lit: p.k['smoke'] = (0, 0.8, 0); p.k['sound'] = 'block.campfire.crackle'
p = Part('fire_logs', (1.7, 1.5), '營火和圓木  Fire with log seats'); fire(p)
p.box('$log[axis=x]', 0.1, 0.2, 1.35, 1.4, 0.4, 0.42, 0, 6); p.box('$log[axis=z]', -1.45, 0.2, 0.05, 0.42, 0.4, 1.3, 0, 8); p.box('$log[axis=z]', 1.4, 0.18, -0.1, 0.4, 0.36, 1.1, 0, -12)
p.spot(0, 0, 0, 1.2, 0.9, 'rest')
p = Part('fire_spit', (1.2, 1.0), '烤魚的營火  Fish over the fire'); fire(p)
for x in (-0.8, 0.8): p.pole((x, 0, -0.18), (x, 1.15, 0.05), 0.07); p.pole((x, 0, 0.22), (x, 1.15, -0.02), 0.07)
p.pole((-1.0, 1.08, 0), (1.0, 1.08, 0), 0.05)
for x, i in ((-0.42, 'cod'), (0.0, 'salmon'), (0.42, 'cod')): p.item(i, x, 0.86, 0, 0.45, 0, 90, 45)
p.box('$log[axis=y]', 0.3, 0.22, 1.1, 0.45, 0.44, 0.45); p.spot(0, 0, 0, 1.6, 1.2, 'rest')
p = Part('fire_stones', (1.2, 1.2), '石圈營火  Stone-ringed fire'); fire(p, s=0.85)
for i in range(8):
    a = i*math.pi/4+0.2; p.box(('cobblestone', 'andesite', 'mossy_cobblestone')[i % 3], math.cos(a)*0.72, 0.13, math.sin(a)*0.72, 0.36+0.06*(i % 2), 0.28, 0.32, 0, -math.degrees(a)+8*(i % 3), 6*(i % 2))
p.spot(0, 0, 0, 1.2, 0.9, 'rest')
p = Part('fire_cold', (1.2, 1.2), '熄掉的營火  Dead fire'); fire(p, False)
p.box('black_concrete_powder', 0.1, 0.02, 0.1, 1.3, 0.04, 1.1, 0, 20); p.box('$log[axis=z]', -0.9, 0.12, 0.5, 0.2, 0.2, 0.8, 0, 50); p.box('$log[axis=x]', 0.8, 0.09, 0.8, 0.7, 0.18, 0.18, 0, 30)
p.spot(0, 0, 0, 1.1, 0.6, 'say 灰燼還有一點溫度。 | The ashes are still a little warm. // 有人用樹枝在灰裡畫了一張笑臉。 | Someone drew a smiley in the ash with a stick.')

# ───────────── 擺設 ─────────────
p = Part('laundry', (1.4, 0.4), '晾衣繩  Clothesline')
for x in (-1.3, 1.3): p.pole((x, 0, 0), (x*1.04, 1.75, 0), 0.08); p.strip('$post[axis=x]', (x*1.04-0.2, 1.68, 0), (x*1.04+0.2, 1.68, 0), 0.05, 0.05)
p.pole((-1.33, 1.65, 0), (0, 1.52, 0), 0.025, 'white_wool'); p.pole((0, 1.52, 0), (1.33, 1.65, 0), 0.025, 'white_wool')
p.box('$cloth', -0.75, 1.24, 0.02, 0.5, 0.68, 0.03, 6); p.box('$trim', -0.05, 1.18, 0, 0.62, 0.66, 0.03, -8); p.box('light_gray_wool', 0.62, 1.32, 0.02, 0.16, 0.5, 0.03, 5); p.box('light_gray_wool', 0.86, 1.3, 0, 0.16, 0.5, 0.03, -9)
p.spot(0, 0.8, 0, 1.6, 0.9, 'say 兩隻襪子，花色不一樣。 | Two socks. They do not match. // 還濕濕的，主人應該沒走遠。 | Still damp. The owner cannot be far. // 標籤上寫著：不可漂白，不可丟進岩漿。 | The label says: do not bleach, do not throw in lava.')
p = Part('fish_rack', (1.0, 0.6), '曬魚架  Drying rack')
for x in (-0.85, 0.85): p.pole((x, 0, -0.35), (x, 1.5, 0.06), 0.07); p.pole((x, 0, 0.35), (x, 1.5, -0.06), 0.07)
p.pole((-1.0, 1.4, 0), (1.0, 1.4, 0), 0.06)
for i, x in enumerate((-0.6, -0.2, 0.2, 0.6)): p.item(('cod', 'salmon', 'tropical_fish', 'cod')[i], x, 1.12, 0, 0.5, 0, 90, 45)
p.spot(0, 0.7, 0, 1.4, 0.9, 'loot fish', once=True)
p = Part('map_table', (0.8, 0.6), '地圖桌  Map table')
p.box('$plank', 0, 0.72, 0, 1.4, 0.08, 0.9)
for x in (-0.58, 0.58):
    for z in (-0.34, 0.34): p.pole((x*1.1, 0, z*1.1), (x, 0.7, z), 0.08)
p.item('filled_map', -0.12, 0.77, 0.02, 0.8, 90, 0, 12); p.item('compass', 0.45, 0.78, 0.2, 0.34, 90, 0, -20); p.box('candle[candles=2,lit=true]', 0.45, 1.01, -0.22, 0.5, 0.5, 0.5, f='glow'); p.item('feather', -0.55, 0.78, -0.25, 0.35, 90, 0, 30)
p.spot(0, 0, 0, 1.4, 1.1, 'say 地圖上圈了一個地方，旁邊寫「絕對不要再來」。 | A spot is circled: "never coming back here". // 整張地圖拿反了。 | The map is upside down. // 上面畫滿了貓。 | It is covered in drawings of cats.')
p = Part('woodpile', (0.9, 0.5), '柴堆  Woodpile')
for r, xs in enumerate(((-0.55, -0.18, 0.19, 0.56), (-0.37, 0.0, 0.37), (-0.18, 0.19))):
    for i, x in enumerate(xs): p.box('$log[axis=z]', x, 0.17+r*0.32, 0.02*((i*7+r) % 3-1), 0.33, 0.33, 0.95-0.06*((i+r) % 3), 0, 0, 10*((i+r) % 3))
p.item('iron_axe', 0.0, 1.12, 0.15, 0.65, 0, 0, 150)
p.spot(0, 0, 0, 1.3, 1.1, 'loot wood', 'remove', once=True)
p = Part('supplies', (0.7, 0.6), '補給箱  Supplies')
p.box('barrel[facing=up]', -0.25, 0.35, -0.1, 0.68, 0.7, 0.68, 0, 12); p.box('barrel[facing=south]', 0.42, 0.24, 0.18, 0.48, 0.48, 0.48, 0, -20); p.item('bread', -0.25, 0.73, -0.1, 0.42, 90, 0, 30); p.box('$cloth', 0.42, 0.51, 0.18, 0.5, 0.05, 0.3, 0, -20)
p.spot(0, 0, 0, 1.3, 0.9, 'loot camp', 'say 你拿了一點，留了張紙條說謝謝。 | You take a little and leave a thank-you note.', 'remove', once=True)
p = Part('backpack', (0.4, 0.4), '背包  Backpack')
p.box('$cloth', 0, 0.3, 0, 0.5, 0.6, 0.32, -10); p.box('$trim', 0, 0.24, 0.2, 0.34, 0.26, 0.12, -10); p.box('brown_terracotta', 0, 0.57, -0.02, 0.54, 0.14, 0.38, -10); p.box('white_wool', 0, 0.72, -0.05, 0.62, 0.18, 0.18, -10)
p.spot(0, 0, 0, 0.7, 0.9, 'loot camp', 'remove', once=True)
p = Part('diary', (0.4, 0.4), '日記  Diary')
p.box('$log[axis=y]', 0, 0.22, 0, 0.55, 0.44, 0.55, 0, 20); p.item('writable_book', 0, 0.47, 0, 0.42, 90, 0, 25); p.box('candle[candles=1,lit=true]', 0.17, 0.62, -0.15, 0.36, 0.36, 0.36, f='glow')
p.spot(0, 0, 0, 0.8, 0.8, 'book diary', 'remove', once=True)
for id, q, note in (('diary_nether', 'nether', '燒焦的日記  Scorched diary'), ('diary_end', 'end', '終界日記  Diary from the End')):
    p = Part(id, (0.4, 0.4), note); p.box('$stone', 0, 0.2, 0, 0.5, 0.4, 0.5, 0, 20); p.item('writable_book', 0, 0.43, 0, 0.42, 90, 0, 25); p.box('candle[candles=1,lit=true]', 0.15, 0.58, -0.14, 0.36, 0.36, 0.36, f='glow'); p.spot(0, 0, 0, 0.8, 0.8, 'book '+q, 'remove', once=True)
p = Part('lamp_post', (0.4, 0.4), '掛燈的樹枝  Lantern on a branch')
p.pole((0, 0, 0), (0.05, 1.9, 0), 0.1); p.pole((0.05, 1.85, 0), (0.55, 2.0, 0), 0.07); p.box('lantern[hanging=true]', 0.48, 1.66, 0, 0.6, 0.6, 0.6, f='glow'); p.box('cobblestone', 0, 0.08, 0, 0.36, 0.18, 0.34, 0, 25)
p = Part('stool_table', (0.8, 0.6), '樹墩餐桌  Stump table')
p.box('$log[axis=y]', 0, 0.28, 0, 0.7, 0.56, 0.7, 0, 15); p.box('$log[axis=y]', -0.75, 0.17, 0.2, 0.36, 0.34, 0.36); p.box('$log[axis=y]', 0.72, 0.17, 0.25, 0.36, 0.34, 0.36, 0, 30)
p.item('mushroom_stew', -0.12, 0.72, 0.1, 0.36, 0, 20); p.item('bread', 0.16, 0.58, -0.1, 0.34, 90, 0, 40)
p = Part('rug', (1.0, 0.8), '地墊  Rug')
p.box('$cloth', 0, 0.02, 0, 1.8, 0.04, 1.2); p.box('$trim', 0, 0.035, 0, 1.4, 0.03, 0.85); p.box('$cloth', 0, 0.045, 0, 0.9, 0.03, 0.4)
p.item('book', 0.3, 0.075, 0.1, 0.35, 90, 0, 35)
p = Part('claw_marks', (1.0, 0.8), '抓痕和碎布  Claw marks')
for i in range(3): p.box('coarse_dirt', -0.3+i*0.28, 0.02, 0.0+i*0.05, 0.1, 0.04, 1.3, 0, 14)
p.box('$cloth', 0.7, 0.04, -0.4, 0.4, 0.04, 0.3, 0, 40, 5); p.item('bone', 0.6, 0.05, 0.4, 0.45, 90, 0, 10)
p.spot(0, 0, 0, 1.4, 0.3, 'say 抓痕很新。你最好小聲一點。 | The marks are fresh. Better keep quiet.')
p = Part('footprints', (0.6, 1.6), '腳印  Footprints')
for i in range(5): p.box('coarse_dirt', 0.2 if i % 2 else -0.2, 0.015, 1.4-i*0.7, 0.2, 0.03, 0.34, 0, 6 if i % 2 else -8)
p = Part('sleep_mask_tent', (1.0, 0.5), '門口的拖鞋和鬧鐘  Slippers and a clock')
p.box('pink_wool', -0.22, 0.07, 0, 0.18, 0.12, 0.36, 0, 8); p.box('pink_wool', 0.05, 0.07, 0.04, 0.18, 0.12, 0.36, 0, -10); p.box('$log[axis=y]', 0.62, 0.16, 0, 0.36, 0.32, 0.36); p.item('clock', 0.62, 0.48, 0.02, 0.34)
p.spot(0, 0, 0, 1.2, 0.7, 'say 鬧鐘設在十年後。 | The alarm is set for ten years from now.')

# ───────────── 貨車 ─────────────
def wheel(p, x, y, z, r=0.36, spin=False, ry=0):
    f = 'spin' if spin else ''
    p.box('$dark', x, y, z, r*1.55, r*1.55, 0.09, 0, ry, 0, f); p.box('$dark', x, y, z+0.004, r*1.55, r*1.55, 0.09, 0, ry, 45, f); p.box('$post[axis=z]', x, y, z+0.01, 0.16, 0.16, 0.16, 0, ry, 0, f)
def wagon(id, note, cover, spin=(), lost=(), foot=(2.1, 1.2)):
    p = Part(id, foot, note)
    for i in (-1, 0, 1): p.box('$plank', i*0.95, 0.74, 0, 0.95, 0.12, 1.5)
    for sd in (-1, 1): p.box('$dark', 0, 0.98, sd*0.74, 2.85, 0.36, 0.07)
    for sd in (-1, 1): p.box('$dark', sd*1.4, 0.94, 0, 0.07, 0.3, 1.45)
    w = 0
    for x in (-0.95, 0.95):
        p.box('$post[axis=z]', x, 0.42, 0, 0.1, 0.1, 1.75)
        for z in (-0.86, 0.86):
            if w not in lost: wheel(p, x, 0.42, z, spin=w in spin)
            w += 1
    p.pole((1.4, 0.6, 0.3), (2.6, 0.5, 0.12), 0.09); p.pole((1.4, 0.6, -0.3), (2.6, 0.5, -0.12), 0.09)
    cover(p); return p
def canvas(p):
    P = [(-0.74, 1.12), (-0.68, 1.72), (-0.34, 2.12), (0.34, 2.12), (0.68, 1.72), (0.74, 1.12)]
    for j, x in enumerate((-0.95, 0, 0.95)):
        for i in range(5): p.strip('$trim' if j == 1 else '$cloth', (x, P[i][1], P[i][0]), (x, P[i+1][1], P[i+1][0]), 0.95, 0.05)
def hay(p):
    for x, y, z, r in ((-0.8, 1.15, 0.2, 5), (0.1, 1.2, -0.2, -8), (0.85, 1.1, 0.15, 12), (-0.3, 1.7, 0, 20)): p.box('hay_block', x, y, z, 0.85, 0.65, 0.8, 0, r)
def barrels(p):
    for x in (-0.95, -0.15, 0.65): p.box('barrel[facing=south]', x, 1.14, 0, 0.7, 0.7, 1.1)
    for x in (-0.55, 0.25): p.box('barrel[facing=south]', x, 1.76, 0, 0.7, 0.66, 1.05)
    p.pole((-1.3, 1.5, 0.4), (1.0, 1.5, 0.4), 0.04, 'white_wool')
def vardo(p):
    p.box('$cloth', -0.05, 1.5, 0, 2.5, 0.95, 1.35); p.box('$trim', -0.05, 1.18, 0, 2.54, 0.12, 1.39); p.box('$trim', -0.05, 1.92, 0, 2.54, 0.1, 1.39)
    for sd in (-1, 1): p.strip('$dark', (-0.05, 2.38, 0), (-0.05, 1.98, sd*0.92), 2.9, 0.07)
    p.box('$plank', -0.05, 2.12, 0, 2.5, 0.3, 0.7)
    for sd in (-1, 1): p.box('shroomlight', -0.3, 1.58, sd*0.68, 0.42, 0.36, 0.05, f='glow'); p.box('$dark', -0.3, 1.58, sd*0.7, 0.05, 0.38, 0.05)
    p.box('$dark', 1.21, 1.5, 0, 0.05, 0.85, 0.55); p.box('lantern[hanging=true]', 1.4, 1.78, 0.45, 0.4, 0.4, 0.4, f='glow')
wagon('wagon_cover', '有布篷的貨車  Covered wagon', canvas, spin=(1,)); wagon('wagon_hay', '乾草車  Hay cart', hay, spin=(3,)); wagon('wagon_barrel', '酒桶車  Barrel cart', barrels, spin=(1,), lost=(3,)); wagon('wagon_vardo', '彩繪篷車  Painted caravan', vardo, spin=(3,), lost=(1,))
wagon('wagon_open', '空板車  Open cart', lambda p: p.box('$cloth', -0.9, 0.84, 0, 0.8, 0.08, 1.3))
p = Part('sled', (1.9, 0.9), '雪橇  Sled')
for z in (-0.5, 0.5):
    p.box('$dark', -0.1, 0.09, z, 2.6, 0.09, 0.1); p.pole((1.2, 0.09, z), (1.6, 0.5, z), 0.09, '$dark')
    for x in (-0.9, 0, 0.9): p.box('$post[axis=y]', x, 0.25, z, 0.07, 0.3, 0.07)
for z in (-0.4, 0, 0.4): p.box('$plank', -0.05, 0.42, z, 2.4, 0.07, 0.34)
p.box('barrel[facing=up]', -0.75, 0.76, 0, 0.62, 0.62, 0.62); p.box('$cloth', 0.15, 0.62, 0, 0.9, 0.34, 0.8, 0, 6); p.box('$trim', 0.15, 0.81, 0, 0.12, 0.05, 0.84, 0, 6); p.box('snow_block', -0.75, 1.1, 0, 0.66, 0.08, 0.66); p.box('$post[axis=y]', -1.3, 0.85, 0.42, 0.07, 0.9, 0.07); p.box('$post[axis=y]', -1.3, 0.85, -0.42, 0.07, 0.9, 0.07); p.box('$post[axis=z]', -1.3, 1.28, 0, 0.08, 0.08, 1.0)
p = Part('loose_wheel', (0.5, 0.5), '滾掉的輪子  Lost wheel'); wheel(p, 0, 0.12, 0); p.p = []
p.box('$dark', 0, 0.12, 0, 0.62, 0.62, 0.09, 82); p.box('$dark', 0, 0.12, 0, 0.62, 0.62, 0.092, 82, 0, 45); p.box('$post[axis=z]', 0, 0.14, 0, 0.16, 0.16, 0.18, 82)
def cargo(id, note, *pieces):
    p = Part(id, (0.4, 0.4), note)
    for q in pieces: p.box(*q[:-1], f=q[-1]) if isinstance(q[-1], str) and len(q) > 8 else p.box(*q)
    p.spot(0, 0, 0, 0.9, 0.8, 'cargo')
cargo('cargo_barrel', '滾出來的木桶  Spilled barrel', ('barrel[facing=south]', 0, 0.28, 0, 0.56, 0.56, 0.56, 0, 25, 18))
cargo('cargo_melon', '西瓜  Melon', ('melon', 0, 0.24, 0, 0.48, 0.48, 0.48, 8, 30, 12))
cargo('cargo_pumpkin', '南瓜  Pumpkin', ('pumpkin', 0, 0.25, 0, 0.5, 0.5, 0.5, 0, 50, 9), ('pumpkin', 0.3, 0.14, 0.3, 0.28, 0.28, 0.28, 0, 10))
cargo('cargo_sack', '麻布袋  Sack', ('$trim', 0, 0.22, 0, 0.5, 0.44, 0.4, 0, 15, 6), ('$trim', 0.03, 0.48, 0, 0.22, 0.14, 0.2, 0, 15, 14), ('brown_terracotta', 0.03, 0.43, 0, 0.24, 0.05, 0.22, 0, 15, 12))
cargo('cargo_books', '一疊書  Books', ('bookshelf', 0, 0.2, 0, 0.5, 0.4, 0.4, 0, 35), ('red_terracotta', 0.05, 0.44, 0, 0.34, 0.08, 0.26, 0, 60), ('green_terracotta', 0.02, 0.52, 0, 0.3, 0.07, 0.24, 0, 20))
cargo('cargo_pots', '花盆  Flower pots', ('potted_oxeye_daisy', -0.1, 0.45, 0, 0.9, 0.9, 0.9, 0, 10), ('potted_fern', 0.28, 0.12, 0.2, 0.7, 0.7, 0.7, 0, 0, 80))

# ───────────── 湯鍋 ─────────────
def ladle(p, x, y, z): p.pole((x, y, z), (x+0.28, y+0.62, z+0.1), 0.05)
p = Part('pot_tripod', (1.0, 1.0), '三腳架吊鍋  Tripod pot'); fire(p, s=0.9)
for i in range(3):
    a = math.pi/2+i*2*math.pi/3+0.5; p.pole((math.cos(a)*0.95, 0, math.sin(a)*0.95), (-math.cos(a)*0.08, 2.05, -math.sin(a)*0.08), 0.07)
p.pole((0, 1.95, 0), (0, 1.25, 0), 0.03, 'iron_block'); p.box('cauldron', 0, 0.98, 0, 0.72, 0.72, 0.72); p.box('$soup', 0, 1.22, 0, 0.6, 0.04, 0.6, f='soup'); ladle(p, 0.15, 1.15, 0)
p.spot(0, 0, 0, 1.2, 1.5, 'cook')
p = Part('pot_big', (1.2, 1.1), '石灶大鍋  Big pot on a stone hearth')
for i, (x, z) in enumerate(((-0.55, 0.0), (0.55, 0.0), (0, -0.55), (-0.5, -0.45), (0.5, -0.45), (-0.5, 0.42), (0.5, 0.42))): p.box(('cobblestone', 'mossy_cobblestone', 'andesite')[i % 3], x, 0.24, z, 0.44, 0.48, 0.44, 0, i*23)
p.box('campfire[lit=true]', 0, 0.35, 0.05, 0.7, 0.7, 0.7, f='glow'); p.box('cauldron', 0, 0.98, 0, 1.15, 1.0, 1.15); p.box('$soup', 0, 1.33, 0, 1.0, 0.04, 1.0, f='soup'); ladle(p, 0.25, 1.25, 0.1); p.box('$plank', 1.02, 0.32, 0.1, 0.4, 0.06, 0.9); p.box('$log[axis=y]', 1.02, 0.15, 0.1, 0.3, 0.3, 0.3)
p.k['smoke'] = (0, 1.4, 0); p.k['sound'] = 'block.campfire.crackle'; p.spot(0, 0, 0, 1.4, 1.5, 'cook')
p = Part('pot_witch', (1.0, 1.0), '巫婆鍋  Witch kettle')
p.box('soul_campfire[lit=true]', 0, 0.42, 0, 0.85, 0.85, 0.85, f='glow'); p.box('cauldron', 0, 0.8, 0, 0.95, 0.85, 0.95); p.box('$soup', 0, 1.1, 0, 0.8, 0.04, 0.8, f='soup')
for x, z, r in ((-0.85, 0.3, 0), (0.85, -0.2, 40)): p.box('purple_terracotta', x, 0.2, z, 0.3, 0.4, 0.3, 0, r); p.box('candle[candles=3,lit=true]', x, 0.65, z, 0.5, 0.5, 0.5, f='glow')
p.item('spider_eye', 0.7, 0.03, 0.7, 0.35, 90); p.item('red_mushroom', -0.6, 0.2, 0.8, 0.4); ladle(p, 0.2, 1.05, 0)
p.k['smoke'] = (0, 1.2, 0); p.spot(0, 0, 0, 1.2, 1.4, 'cook')
p = Part('pot_stall', (1.6, 1.2), '湯攤子  Soup stall'); 
for x in (-1.4, 1.4):
    p.pole((x, 0, 0.85), (x, 2.0, 0.85), 0.1); p.pole((x, 0, -0.75), (x, 2.4, -0.75), 0.1)
for i, x in enumerate((-1.2, -0.6, 0, 0.6, 1.2)):
    b = '$trim' if i % 2 else '$cloth'; p.strip(b, (x, 2.42, -0.85), (x, 1.95, 1.05), 0.6, 0.06); p.box(b, x, 1.82, 1.06, 0.6, 0.26, 0.04)
p.box('$plank', 0, 0.86, 0.75, 2.9, 0.1, 0.6); p.box('$dark', 0, 0.42, 0.8, 2.7, 0.8, 0.08)
p.box('cauldron', -0.55, 0.95, -0.15, 0.8, 0.75, 0.8); p.box('campfire[lit=true]', -0.55, 0.4, -0.15, 0.7, 0.7, 0.7, f='glow'); p.box('$soup', -0.55, 1.21, -0.15, 0.68, 0.04, 0.68, f='soup')
for x in (0.3, 0.65, 1.0): p.item('bowl', x, 1.02, 0.8, 0.34, 20)
p.box('lantern[hanging=true]', 0.7, 1.72, 0.9, 0.45, 0.45, 0.45, f='glow'); p.k['smoke'] = (-0.55, 1.4, -0.15); p.spot(-0.4, 0, 0.1, 1.5, 1.6, 'cook')
p = Part('pot_clay', (1.0, 1.0), '陶甕土灶  Clay oven pot')
for i in range(8):
    a = i*math.pi/4; p.box('terracotta' if i % 2 else 'brown_terracotta', math.cos(a)*0.5, 0.3, math.sin(a)*0.5, 0.44, 0.6, 0.3, 0, 90-math.degrees(a), 0) if i != 2 else None
p.box('campfire[lit=true]', 0, 0.3, 0, 0.6, 0.6, 0.6, f='glow'); p.box('terracotta', 0, 0.9, 0, 0.7, 0.55, 0.7); p.box('terracotta', 0, 0.9, 0, 0.7, 0.5, 0.7, 0, 45); p.box('orange_terracotta', 0, 1.2, 0, 0.56, 0.1, 0.56, 0, 20); p.box('$soup', 0, 1.26, 0, 0.44, 0.03, 0.44, 0, 20, 0, 'soup')
p.box('terracotta', 0.9, 0.2, 0.45, 0.3, 0.4, 0.3, 0, 20); p.box('terracotta', 0.9, 0.44, 0.45, 0.18, 0.1, 0.18, 0, 20); p.k['smoke'] = (0, 1.35, 0); p.spot(0, 0, 0, 1.2, 1.4, 'cook')
p = Part('spice_rack', (0.7, 0.4), '香料架  Herb rack')
for x in (-0.6, 0.6): p.pole((x, 0, 0), (x, 1.5, 0), 0.07)
p.pole((-0.7, 1.42, 0), (0.7, 1.42, 0), 0.06)
for i, x in enumerate((-0.42, -0.14, 0.14, 0.42)): p.item(('beetroot', 'dried_kelp', 'carrot', 'wheat')[i], x, 1.18, 0, 0.42, 0, 0, (180, 0, 135, 180)[i])
p.spot(0, 0.7, 0, 1.0, 0.8, 'loot herbs', 'remove', once=True)
p = Part('veg_crate', (0.6, 0.5), '一箱菜  Vegetable crate')
p.box('composter', 0, 0.3, 0, 0.8, 0.6, 0.7, 0, 10)
for x, z, i, r in ((-0.18, 0.05, 'carrot', 30), (0.1, -0.1, 'potato', 0), (0.2, 0.12, 'beetroot', -40), (-0.05, -0.15, 'carrot', 80)): p.item(i, x, 0.6, z, 0.38, 60, r, 0)
p.spot(0, 0, 0, 0.9, 0.8, 'loot herbs', 'remove', once=True)

# ───────────── 神龕 ─────────────
p = Part('shrine_wood', (1.0, 1.0), '木造小祠  Wooden shrine')
p.box('cobblestone', 0, 0.15, 0, 1.6, 0.3, 1.4); p.box('stone_bricks', 0, 0.36, 0, 1.2, 0.14, 1.1)
for x in (-0.42, 0.42):
    for z in (-0.34, 0.34): p.box('$post[axis=y]', x, 0.85, z, 0.1, 0.86, 0.1)
p.box('$plank', 0, 0.85, -0.36, 0.8, 0.8, 0.06); p.box('$plank', 0, 0.47, 0, 0.95, 0.07, 0.8)
for sd in (-1, 1): p.strip('$dark', (0, 1.72, 0), (sd*0.82, 1.2, 0), 1.3, 0.09); p.strip('$dark', (sd*0.7, 1.26, 0), (sd*0.98, 1.2, 0), 1.36, 0.08)
p.box('$post[axis=z]', 0, 1.74, 0, 0.14, 0.12, 1.42); p.box('$dark', 0, 1.35, -0.2, 0.6, 0.3, 0.5)
p.box('white_wool', 0, 1.14, 0.42, 0.8, 0.06, 0.05); p.box('white_wool', -0.2, 1.02, 0.42, 0.1, 0.2, 0.02, 0, 0, 8); p.box('white_wool', 0.2, 1.02, 0.42, 0.1, 0.2, 0.02, 0, 0, -8)
p.box('candle[candles=1,lit=true]', -0.25, 0.75, 0.15, 0.5, 0.5, 0.5, f='glow'); p.box('potted_azalea_bush', 0.24, 0.72, 0.1, 0.45, 0.45, 0.45)
p.spot(0, 0, 0, 1.6, 1.9, 'offer')
p = Part('shrine_stone', (0.8, 0.8), '石燈龕  Stone lantern shrine')
p.box('mossy_cobblestone', 0, 0.12, 0, 1.2, 0.24, 1.2, 0, 8); p.box('stone_bricks', 0, 0.32, 0, 0.8, 0.18, 0.8, 0, 8); p.box('andesite', 0, 0.78, 0, 0.36, 0.76, 0.36, 0, 8); p.box('stone_bricks', 0, 1.2, 0, 0.72, 0.12, 0.72, 0, 8)
for x in (-0.24, 0.24):
    for z in (-0.24, 0.24): p.box('andesite', x*0.99-z*0.14, 1.45, z*0.99+x*0.14, 0.13, 0.4, 0.13, 0, 8)
p.box('lantern', 0, 1.6, 0, 0.7, 0.7, 0.7, f='glow'); p.box('mossy_stone_bricks', 0, 1.72, 0, 0.98, 0.14, 0.98, 0, 8); p.box('stone_bricks', 0, 1.86, 0, 0.66, 0.14, 0.66, 0, 8); p.box('andesite', 0, 2.0, 0, 0.3, 0.16, 0.3, 0, 8); p.box('moss_carpet', 0.2, 2.19, 0.4, 0.45, 0.8, 0.22, 0, 8)
p.spot(0, 0, 0, 1.2, 2.0, 'offer')
p = Part('shrine_stump', (1.0, 1.0), '老樹墩祭壇  Old stump altar')
p.box('$log[axis=y]', 0, 0.42, 0, 1.0, 0.84, 1.0, 0, 12); p.box('$log[axis=y]', 0, 0.4, 0, 1.0, 0.8, 1.0, 0, 57)
for i in range(5): a = i*2*math.pi/5+0.4; p.strip('$log[axis=z]', (math.cos(a)*0.5, 0.3, math.sin(a)*0.5), (math.cos(a)*1.05, 0.0, math.sin(a)*1.05), 0.26, 0.24)
p.box('moss_block', 0.05, 0.86, -0.05, 0.75, 0.05, 0.65, 0, 30)
for x, z, c in ((-0.32, -0.2, 3), (0.34, -0.25, 2), (0.3, 0.3, 1)): p.box(f'white_candle[candles={c},lit=true]', x, 1.17, z, 0.6, 0.6, 0.6, f='glow')
p.box('red_mushroom', -0.62, 0.62, 0.35, 0.5, 0.5, 0.5); p.item('amethyst_shard', 0, 1.02, 0.02, 0.4, 0, 20, 0); p.spot(0, 0, 0, 1.4, 1.4, 'offer')
p = Part('shrine_well', (1.0, 1.0), '許願井  Wishing well')
for i in range(8): a = i*math.pi/4; p.box(('cobblestone', 'mossy_cobblestone', 'stone_bricks')[i % 3], math.cos(a)*0.72, 0.36, math.sin(a)*0.72, 0.62, 0.72, 0.3, 0, 90-math.degrees(a))
p.box('cyan_concrete', 0, 0.42, 0, 1.1, 0.05, 1.1, 0, 22)
for x in (-0.85, 0.85): p.box('$post[axis=y]', x, 1.05, 0, 0.12, 2.1, 0.12)
p.box('$post[axis=x]', 0, 1.6, 0, 1.8, 0.12, 0.12)
for sd in (-1, 1): p.strip('$dark', (0, 2.45, 0), (0, 2.0, sd*0.75), 2.2, 0.08)
p.pole((0, 1.6, 0), (0, 1.15, 0), 0.03, 'white_wool'); p.box('barrel[facing=up]', 0, 1.0, 0, 0.3, 0.3, 0.3); p.spot(0, 0, 0, 1.8, 1.3, 'offer')
p = Part('shrine_cairn', (0.8, 0.8), '疊石堆  Balanced stones')
for i, (s, h, b) in enumerate(((1.1, 0.4, 'stone'), (0.86, 0.34, 'andesite'), (0.7, 0.3, 'mossy_cobblestone'), (0.5, 0.26, 'diorite'), (0.36, 0.22, 'stone'), (0.2, 0.16, 'andesite'))):
    y = sum((0.4, 0.34, 0.3, 0.26, 0.22, 0.16)[:i])+h/2; p.box(b, 0.05*((i*2) % 3-1), y, 0.04*((i*5) % 3-1), s, h, s*0.86, 0, i*37, (3, -4, 2, -3, 4, 0)[i])
p.pole((-0.7, 0, 0.1), (-0.55, 1.6, 0), 0.05)
for i, b in enumerate(('$cloth', 'white_wool', '$trim')): p.box(b, -0.42+i*0.02, 1.45-i*0.26, 0.02, 0.3-0.03*i, 0.2, 0.02, 0, 10*i, -8)
p.spot(0, 0, 0, 1.2, 1.8, 'offer')
p = Part('shrine_sand', (0.9, 0.9), '砂岩小神殿  Sandstone shrine')
p.box('smooth_sandstone', 0, 0.12, 0, 1.6, 0.24, 1.6); p.box('cut_sandstone', 0, 0.34, 0, 1.2, 0.2, 1.2)
for x in (-0.45, 0.45):
    for z in (-0.45, 0.45): p.box('smooth_sandstone', x, 0.9, z, 0.2, 0.92, 0.2)
p.box('chiseled_sandstone', 0, 1.45, 0, 1.3, 0.2, 1.3); p.box('smooth_sandstone', 0, 1.6, 0, 0.9, 0.14, 0.9); p.box('orange_terracotta', 0, 1.73, 0, 0.5, 0.14, 0.5); p.box('chiseled_sandstone', 0, 0.64, -0.1, 0.45, 0.4, 0.45); p.box('candle[candles=4,lit=true]', 0, 1.12, -0.1, 0.55, 0.55, 0.55, f='glow'); p.box('red_sand', 0.7, 0.1, 0.75, 0.8, 0.2, 0.6, 0, 20, 8); p.spot(0, 0, 0, 1.4, 1.8, 'offer')
p = Part('shrine_chicken', (0.9, 0.9), '雞神像  The Chicken Idol')
p.box('stone_bricks', 0, 0.2, 0, 1.4, 0.4, 1.4); p.box('chiseled_stone_bricks', 0, 0.55, 0, 0.9, 0.35, 0.9)
p.box('quartz_block', 0, 1.15, -0.02, 0.56, 0.5, 0.72); p.box('quartz_block', 0, 1.6, 0.36, 0.36, 0.56, 0.28); p.box('gold_block', 0, 1.62, 0.56, 0.36, 0.13, 0.18); p.box('red_terracotta', 0, 1.49, 0.53, 0.14, 0.16, 0.1); p.box('red_terracotta', 0, 1.93, 0.34, 0.08, 0.14, 0.26)
for x in (-1, 1): p.box('quartz_block', x*0.32, 1.17, -0.02, 0.09, 0.38, 0.56); p.box('gold_block', x*0.14, 0.81, 0.02, 0.07, 0.2, 0.07); p.box('black_concrete', x*0.182, 1.72, 0.4, 0.02, 0.08, 0.08)
for x, c in ((-0.55, 2), (0.55, 3)): p.box(f'candle[candles={c},lit=true]', x, 0.65, 0.5, 0.5, 0.5, 0.5, f='glow')
p.spot(0, 0, 0, 1.4, 2.0, 'offer')
p = Part('flower_ring', (1.1, 0.6), '供花  Flower offerings')
for i, (x, z, b) in enumerate(((-0.8, 0, 'potted_poppy'), (-0.3, 0.25, 'potted_oxeye_daisy'), (0.3, 0.2, 'potted_blue_orchid'), (0.8, -0.05, 'potted_cornflower'))): p.box(b, x, 0.4, z, 0.8, 0.8, 0.8, 0, i*20)
p = Part('stone_path', (0.5, 1.4), '踏石  Stepping stones')
for i in range(4): p.box(('stone', 'andesite', 'mossy_cobblestone', 'stone')[i], 0.12*(-1)**i, 0.03, 1.1-i*0.72, 0.5, 0.06, 0.4, 0, (i*41) % 60-25)
p = Part('incense', (0.4, 0.4), '香爐  Incense bowl')
p.box('polished_andesite', 0, 0.14, 0, 0.4, 0.28, 0.4); p.box('sand', 0, 0.29, 0, 0.32, 0.03, 0.32)
for x in (-0.07, 0, 0.07): p.box('red_terracotta', x, 0.44, 0.02*x, 0.02, 0.3, 0.02, x*60)
p.k['smoke'] = (0, 0.6, 0)

# ───────────── 野餐 ─────────────
def picnic(id, note, *food):
    p = Part(id, (1.4, 1.1), note)
    for i in range(4):
        for j in range(3):
            if (i+j) % 2 == 0: p.box('$cloth', -0.975+i*0.65, 0.045, -0.65+j*0.65, 0.65, 0.03, 0.65)
    p.box('$trim', 0, 0.025, 0, 2.6, 0.04, 1.95)
    for f in food: p.item(*f)
    p.box('composter', 0.95, 0.27, -0.6, 0.55, 0.46, 0.45, 0, 15); p.box('$plank', 0.95, 0.52, -0.6, 0.6, 0.05, 0.5, 0, 15, 12)
    p.spot(0, 0, 0, 1.8, 0.5, 'steal'); return p
picnic('picnic_classic', '野餐布  Picnic blanket', ('cake', 0, 0.3, 0, 0.55, 0, 15), ('bread', -0.7, 0.08, 0.3, 0.4, 90, 0, 30), ('apple', 0.45, 0.08, 0.35, 0.32, 90), ('rotten_flesh', -0.5, 0.08, -0.4, 0.42, 90, 0, 60), ('bone', 0.3, 0.08, -0.4, 0.42, 90))
picnic('picnic_tea', '下午茶  Tea party', ('cookie', -0.3, 0.08, 0.2, 0.3, 90), ('cookie', -0.1, 0.09, 0.3, 0.3, 90, 0, 40), ('potion', 0.4, 0.25, 0, 0.4, 0, 30), ('sweet_berries', -0.6, 0.08, -0.3, 0.36, 90), ('honey_bottle', 0.05, 0.25, -0.3, 0.4))
picnic('picnic_feast', '大餐  Big feast', ('cooked_chicken', 0, 0.1, 0.1, 0.55, 90), ('pumpkin_pie', -0.65, 0.09, 0.25, 0.45, 90, 0, 20), ('cooked_beef', 0.6, 0.09, 0.3, 0.45, 90, 0, -30), ('melon_slice', -0.4, 0.09, -0.4, 0.38, 90), ('golden_carrot', 0.3, 0.09, -0.35, 0.35, 90))
p = Part('parasol', (0.9, 0.9), '洋傘  Parasol')
p.pole((0, 0, 0), (0.12, 2.3, 0), 0.07)
for i in range(8): a = i*math.pi/4; p.strip('$cloth' if i % 2 else '$trim', (0.12+math.cos(a)*0.1, 2.32, math.sin(a)*0.1), (0.12+math.cos(a)*0.98, 1.98, math.sin(a)*0.98), 0.58, 0.04)
p.box('$plank', 0.12, 2.38, 0, 0.12, 0.12, 0.12)
p = Part('guitar', (0.5, 0.4), '靠著圓木的吉他  Guitar on a log')
p.box('$log[axis=x]', 0, 0.2, -0.15, 1.1, 0.4, 0.4); p.box('orange_terracotta', 0, 0.3, 0.17, 0.36, 0.32, 0.1, -18); p.box('orange_terracotta', 0, 0.55, 0.1, 0.28, 0.24, 0.1, -18); p.box('$dark', 0, 0.86, 0.0, 0.07, 0.5, 0.05, -18); p.box('black_concrete', 0, 0.4, 0.2, 0.11, 0.11, 0.03, -18)
p.spot(0, 0, 0, 1.0, 1.0, 'sound block.note_block.guitar', 'say 走音了。大家都看著你。 | Out of tune. Everyone is looking at you. // 你彈了一小段，有根骨頭跟著打拍子。 | You strum a little. A bone taps along.')
p = Part('bones_game', (0.6, 0.5), '骨頭保齡球  Bone bowling')
for i, (x, z) in enumerate(((0, 0.25), (-0.18, 0), (0.18, 0), (-0.36, -0.25), (0, -0.25), (0.36, -0.25))): p.box('bone_block[axis=y]', x, 0.16, z, 0.1, 0.32, 0.1)
p.box('polished_blackstone', 0.1, 0.13, 0.62, 0.25, 0.25, 0.25, 20, 45)

# ───────────── 迷你村 ─────────────
def tiny_house(id, note, wall, base, roof, w=0.9, d=0.75, h=0.5, chimney=True, tower=False):
    p = Part(id, (w/2+0.15, d/2+0.15), note)
    p.box(base, 0, 0.06, 0, w+0.06, 0.12, d+0.06); p.box(wall, 0, 0.12+h/2, 0, w, h, d)
    for x in (-1, 1):
        for z in (-1, 1): p.box('$post[axis=y]', x*w/2, 0.12+h/2, z*d/2, 0.09, h, 0.09)
    y = 0.12+h; r = w*0.42
    for sd in (-1, 1): p.strip(roof, (0, y+r, 0), (sd*(w/2+0.12), y-0.06, 0), d+0.22, 0.07)
    p.box(wall, 0, y+r*0.2, 0, w*0.72, r*0.4, d-0.02); p.box(wall, 0, y+r*0.55, 0, w*0.34, r*0.35, d-0.02)
    p.box('$dark', w*0.18, 0.12+0.15, d/2+0.01, 0.16, 0.3, 0.03); p.box('shroomlight', -w*0.2, 0.12+h*0.6, d/2+0.01, 0.16, 0.16, 0.03, f='glow')
    if chimney: p.box('cobblestone', -w*0.28, y+r*0.75, -d*0.2, 0.13, 0.4, 0.13)
    p.spot(0, 0, 0, w, h+r+0.1, 'tiny'); return p
tiny_house('tiny_house_a', '迷你木屋  Tiny cottage', '$plank', 'cobblestone', '$dark')
tiny_house('tiny_house_b', '迷你白牆屋  Tiny plaster house', '$trim', 'stone_bricks', '$cloth', 0.75, 0.9, 0.6)
tiny_house('tiny_house_c', '迷你長屋  Tiny longhouse', '$trim', 'cobblestone', '$dark', 0.8, 1.25, 0.42)
p = Part('tiny_tower', (0.45, 0.45), '迷你鐘樓  Tiny bell tower')
p.box('cobblestone', 0, 0.45, 0, 0.6, 0.9, 0.6); p.box('$plank', 0, 0.94, 0, 0.7, 0.07, 0.7)
for x in (-0.26, 0.26):
    for z in (-0.26, 0.26): p.box('$post[axis=y]', x, 1.14, z, 0.07, 0.36, 0.07)
p.box('gold_block', 0, 1.16, 0, 0.17, 0.17, 0.17); p.box('$dark', 0, 1.36, 0, 0.78, 0.1, 0.78); p.box('$dark', 0, 1.46, 0, 0.52, 0.12, 0.52); p.box('$dark', 0, 1.58, 0, 0.24, 0.16, 0.24); p.box('$dark', 0, 0.15, 0.3, 0.18, 0.3, 0.03); p.box('shroomlight', 0, 0.62, 0.3, 0.12, 0.18, 0.03, f='glow')
p.spot(0, 0, 0, 0.7, 1.6, 'sound block.bell.use', 'say 噹。整個村子都瞪著你。 | Ding. The whole village glares at you.')
p = Part('tiny_well', (0.3, 0.3), '迷你水井  Tiny well')
p.box('cobblestone', 0, 0.1, 0, 0.42, 0.2, 0.42); p.box('cyan_concrete', 0, 0.2, 0, 0.28, 0.02, 0.28)
for x in (-0.17, 0.17): p.box('$post[axis=y]', x, 0.32, 0, 0.04, 0.3, 0.04)
p.box('$dark', 0, 0.49, 0, 0.5, 0.05, 0.42)
p = Part('tiny_farm', (0.6, 0.5), '迷你農田  Tiny farm')
p.box('$log[axis=x]', 0, 0.05, 0, 1.1, 0.1, 0.85); p.box('brown_terracotta', 0, 0.09, 0, 0.98, 0.06, 0.73); p.box('cyan_concrete', 0, 0.115, 0, 0.98, 0.02, 0.1)
for z in (-0.24, 0.24):
    for x in (-0.3, 0.05, 0.38): p.box('wheat[age=7]' if z < 0 else 'carrots[age=7]', x, 0.26, z, 0.3, 0.32, 0.3)
p.spot(0, 0, 0, 1.0, 0.4, 'say 「那是我們一整年的糧食！」 | "That is our food for the whole year!"')
p = Part('tiny_castle', (1.1, 1.0), '迷你城堡  Tiny castle')
p.box('stone_bricks', 0, 0.3, 0, 1.4, 0.6, 1.1); p.box('stone_bricks', 0, 0.75, -0.2, 0.7, 0.5, 0.6)
for x in (-0.75, 0.75):
    for z in (-0.6, 0.6):
        p.box('cobblestone', x, 0.5, z, 0.36, 1.0, 0.36); p.box('$cloth', x, 1.08, z, 0.42, 0.18, 0.42); p.box('$cloth', x, 1.24, z, 0.22, 0.18, 0.22)
for x in (-0.45, -0.15, 0.15, 0.45): p.box('stone_bricks', x, 0.66, 0.5, 0.15, 0.13, 0.1)
p.box('$dark', 0, 0.2, 0.56, 0.3, 0.4, 0.04); p.box('$dark', 0, 1.2, -0.2, 0.03, 0.5, 0.03); p.box('$cloth', 0.14, 1.36, -0.2, 0.26, 0.16, 0.02)
for x in (-0.18, 0.18): p.box('shroomlight', x, 0.8, 0.11, 0.09, 0.15, 0.03, f='glow')
p.spot(0, 0, 0, 1.7, 1.3, 'say 城門上掛著牌子：「巨人與推銷員勿入」。 | A sign on the gate: "No giants or salespeople". // 小小的國王從窗戶對你揮拳頭。 | A tiny king shakes his fist at you from a window.')
p = Part('tiny_scaffold', (0.6, 0.5), '迷你工地  Tiny building site')
p.box('cobblestone', 0, 0.05, 0, 0.9, 0.1, 0.7); p.box('$plank', -0.2, 0.28, -0.3, 0.45, 0.36, 0.06); p.box('$plank', -0.42, 0.22, 0, 0.06, 0.25, 0.6)
for x in (-0.42, 0.42):
    for z in (-0.32, 0.32): p.box('$post[axis=y]', x, 0.45, z, 0.06, 0.9, 0.06)
p.box('$post[axis=x]', 0, 0.88, -0.32, 0.95, 0.05, 0.05); p.box('$post[axis=x]', 0, 0.88, 0.32, 0.95, 0.05, 0.05); p.box('$plank', 0.62, 0.05, 0.3, 0.12, 0.08, 0.5, 0, 15); p.box('$plank', 0.64, 0.12, 0.3, 0.12, 0.06, 0.45, 0, -8)
p.spot(0, 0, 0, 1.0, 0.9, 'say 工頭說已經蓋了三年，還差屋頂。 | The foreman says three years in, just the roof left.')
p = Part('tiny_lamp', (0.15, 0.15), '迷你路燈  Tiny street lamp')
p.box('$post[axis=y]', 0, 0.25, 0, 0.05, 0.5, 0.05); p.box('lantern', 0, 0.63, 0, 0.32, 0.32, 0.32, f='glow')
p = Part('tiny_path', (1.6, 0.3), '迷你小路  Tiny road')
p.box('coarse_dirt', 0, 0.015, 0, 3.0, 0.04, 0.34); p.box('coarse_dirt', 0.5, 0.012, 0, 0.32, 0.04, 1.6)

# ───────────── 一扇門 ─────────────
def door(id, note, wood, frame, *extra):
    p = Part(id, (0.8, 0.5), note)
    p.box(f'{wood}[half=lower,facing=south,hinge=left]', 0, 0.55, 0.4, 1, 1, 1, f='door'); p.box(f'{wood}[half=upper,facing=south,hinge=left]', 0, 1.55, 0.4, 1, 1, 1, f='door')
    for x in (-0.57, 0.57): p.box(frame+'[axis=y]' if 'log' in frame else frame, x, 1.05, 0, 0.16, 2.1, 0.26)
    p.box(frame+'[axis=x]' if 'log' in frame else frame, 0, 2.13, 0, 1.4, 0.18, 0.3); p.box('stone_bricks', 0, 0.025, 0.05, 1.2, 0.05, 0.7)
    for e in extra: p.box(*e[:-1], f=e[-1]) if e[-1] == 'glow' else (p.item(*e[1:]) if e[0] == 'item' else p.box(*e))
    p.spot(0, 0, 0, 1.1, 2.1, 'knock'); return p
mat = ('$cloth', 0, 0.03, 0.75, 0.8, 0.05, 0.45)
lamp = ('lantern[hanging=true]', 0.78, 1.72, 0.25, 0.45, 0.45, 0.45, 0, 0, 0, 'glow'); arm = ('$dark', 0.72, 1.95, 0.12, 0.08, 0.06, 0.32)
door('door_oak', '溫馨小門  Cosy door', 'oak_door', 'stripped_oak_log', mat, lamp, arm, ('potted_red_tulip', -0.85, 0.42, 0.25, 0.85, 0.85, 0.85))
door('door_dark', '陰森的門  Gloomy door', 'dark_oak_door', 'polished_blackstone_bricks', ('soul_lantern[hanging=true]', 0.78, 1.72, 0.25, 0.45, 0.45, 0.45, 0, 0, 0, 'glow'), arm, ('cobweb', -0.45, 1.95, 0.2, 0.5, 0.5, 0.5), ('potted_dead_bush', -0.85, 0.42, 0.25, 0.85, 0.85, 0.85))
door('door_cherry', '粉紅小門  Pink door', 'cherry_door', 'stripped_cherry_log', mat, lamp, arm, ('potted_cherry_sapling', -0.85, 0.42, 0.25, 0.85, 0.85, 0.85))
door('door_copper', '高級大門  Fancy door', 'copper_door', 'polished_andesite', ('red_terracotta', 0, 0.03, 1.2, 0.8, 0.05, 1.6), lamp, arm, ('potted_bamboo', -0.85, 0.42, 0.25, 0.85, 0.85, 0.85), ('potted_bamboo', 0.95, 0.42, 0.35, 0.85, 0.85, 0.85))
door('door_moss', '長滿青苔的門  Mossy door', 'mangrove_door', 'mossy_cobblestone', ('moss_block', 0.2, 2.25, 0, 0.8, 0.1, 0.34), ('moss_block', -0.6, 0.12, 0.2, 0.4, 0.24, 0.4, 0, 20), ('potted_fern', 0.85, 0.42, 0.2, 0.85, 0.85, 0.85), ('hanging_roots', -0.3, 1.8, 0.2, 0.6, 0.6, 0.6))
p = Part('mailbox', (0.3, 0.3), '信箱  Mailbox')
p.box('$post[axis=y]', 0, 0.45, 0, 0.1, 0.9, 0.1); p.box('$cloth', 0, 1.02, 0, 0.3, 0.26, 0.46); p.box('$cloth', 0, 1.14, 0, 0.22, 0.1, 0.46, 0, 0, 0); p.box('red_terracotta', 0.17, 1.16, -0.08, 0.03, 0.22, 0.06); p.item('paper', 0, 1.03, 0.24, 0.24, 20)
p.spot(0, 0.6, 0, 0.6, 0.8, 'book letter', once=True)
p = Part('fence_bit', (0.9, 0.2), '一小段柵欄  A bit of fence')
for x in (-0.75, -0.25, 0.25, 0.75): p.box('$trim', x, 0.38, 0, 0.12, 0.76, 0.06)
for y in (0.25, 0.55): p.box('$trim', 0, y, -0.03, 1.8, 0.08, 0.04)
p = Part('garden_gnome', (0.3, 0.3), '花園地精  Garden gnome')
p.box('blue_terracotta', 0, 0.16, 0, 0.26, 0.32, 0.22); p.box('white_terracotta', 0, 0.4, 0, 0.2, 0.18, 0.18); p.box('white_wool', 0, 0.32, 0.1, 0.18, 0.2, 0.06); p.box('red_terracotta', 0, 0.53, 0, 0.24, 0.1, 0.22); p.box('red_terracotta', 0, 0.63, -0.02, 0.15, 0.13, 0.14); p.box('red_terracotta', 0, 0.74, -0.04, 0.07, 0.12, 0.07)
p.spot(0, 0, 0, 0.5, 0.9, 'say 你確定它剛剛面向另一邊。 | You are sure it was facing the other way. // 它眨眼了嗎？ | Did it just blink?')

# ───────────── 冰釣 ─────────────
def icehole(p, x, z):
    p.box('blue_ice', x, 0.02, z, 1.0, 0.05, 1.0, 0, 20); p.box('black_concrete', x, 0.035, z, 0.66, 0.05, 0.66, 0, 20); p.box('cyan_concrete', x, 0.045, z, 0.6, 0.05, 0.6, 0, 65)
    for i in range(6): a = i*math.pi/3; p.box('snow_block', x+math.cos(a)*0.62, 0.07, z+math.sin(a)*0.62, 0.36, 0.16+0.05*(i % 2), 0.28, 0, 90-math.degrees(a), 5)
p = Part('ice_hut', (1.6, 1.6), '冰釣木屋  Fishing hut')
for x in (-1.3, 1.3): p.box('$plank', x, 0.95, -0.15, 0.09, 1.75, 2.3)
p.box('$plank', 0, 0.95, -1.28, 2.6, 1.75, 0.09); p.box('$plank', -0.95, 0.95, 1.0, 0.7, 1.75, 0.09); p.box('$plank', 0.95, 0.95, 1.0, 0.7, 1.75, 0.09); p.box('$plank', 0, 1.7, 1.0, 1.2, 0.28, 0.09)
for x in (-1.3, 1.3):
    for z in (-1.28, 1.0): p.box('$post[axis=y]', x, 0.95, z, 0.14, 1.9, 0.14)
for sd in (-1, 1): p.strip('$dark', (0, 2.45, -0.14), (sd*1.62, 1.72, -0.14), 2.75, 0.09); p.strip('snow_block', (0, 2.54, -0.14), (sd*1.35, 1.93, -0.14), 2.6, 0.11)
for z in (-1.28, 1.0): p.box('$plank', 0, 1.99, z, 1.9, 0.3, 0.08); p.box('$plank', 0, 2.24, z, 0.9, 0.22, 0.08)
p.box('black_concrete', 0, 0.03, -0.2, 0.7, 0.05, 0.7, 0, 45); p.box('cyan_concrete', 0, 0.04, -0.2, 0.64, 0.05, 0.64); p.box('$log[axis=y]', -0.75, 0.2, -0.3, 0.4, 0.4, 0.4); p.item('fishing_rod', 0.45, 0.75, -0.3, 0.9, 0, 0, 0); p.box('lantern[hanging=true]', 0, 1.6, 0.3, 0.55, 0.55, 0.55, f='glow')
p.box('polished_andesite', 0.95, 0.25, -0.9, 0.5, 0.5, 0.5); p.box('polished_andesite', 0.95, 1.6, -0.9, 0.15, 2.4, 0.15); p.k['smoke'] = (0.95, 2.9, -0.9); p.spot(0, 0, -0.2, 1.2, 0.6, 'fish')
p = Part('ice_open', (1.3, 1.2), '露天冰洞  Open-air fishing hole'); icehole(p, 0, 0.3)
p.box('$log[axis=y]', -0.95, 0.2, -0.45, 0.42, 0.4, 0.42); p.box('$cloth', -0.95, 0.42, -0.45, 0.46, 0.05, 0.46); p.pole((0.7, 0, -0.5), (0.35, 0.55, -0.1), 0.07); p.pole((0.2, 0, -0.55), (0.5, 0.55, -0.1), 0.07); p.item('fishing_rod', 0.4, 0.8, -0.1, 0.9, 0, 90, 0); p.box('barrel[facing=up]', 0.95, 0.25, -0.75, 0.46, 0.5, 0.46); p.spot(0, 0, 0.3, 1.4, 0.6, 'fish')
p = Part('ice_igloo', (1.8, 1.8), '冰屋  Igloo')
rs = [(1.55, 0), (1.45, 0.62), (1.1, 1.18), (0.55, 1.55)]
for k in range(3):
    m = (10, 9, 7)[k]
    for i in range(m):
        a = math.pi/2+2*math.pi*(i+(0 if k == 0 else 0.5*(k % 2)))/m
        if k == 0 and i == 0: continue
        r0, y0 = rs[k]; r1, y1 = rs[k+1]; p.strip('packed_ice' if (k, i) in ((1, 2), (1, 7)) else 'snow_block', (math.cos(a)*r1, y1, math.sin(a)*r1), (math.cos(a)*r0, y0, math.sin(a)*r0), 2*math.tan(math.pi/m)*(r0*0.6+r1*0.4), 0.16)
p.box('snow_block', 0, 1.57, 0, 0.98, 0.16, 0.98, 0, 20)
for sd in (-1, 1): p.box('snow_block', sd*0.55, 0.45, 1.65, 0.18, 0.9, 0.6)
p.box('snow_block', 0, 0.95, 1.65, 1.25, 0.18, 0.62); p.box('black_concrete', 0, 0.03, -0.1, 0.7, 0.05, 0.7, 0, 45); p.box('cyan_concrete', 0, 0.04, -0.1, 0.62, 0.05, 0.62); p.box('soul_lantern[hanging=true]', 0, 1.3, 0.1, 0.5, 0.5, 0.5, f='glow'); bedroll(p, -0.75, -0.35, 20); p.spot(0, 0, 0, 1.2, 0.6, 'fish')
p = Part('ice_screen', (1.5, 1.3), '擋風布和冰洞  Hole behind a windbreak'); icehole(p, 0, 0.45)
for i, (a, c) in enumerate((((-1.4, 0.2), (-0.9, -0.75)), ((-0.9, -0.75), (0, -1.0)), ((0, -1.0), (0.9, -0.75)), ((0.9, -0.75), (1.4, 0.2)))):
    ry = math.degrees(math.atan2(c[0]-a[0], c[1]-a[1])); L = math.hypot(c[0]-a[0], c[1]-a[1]); p.box('$cloth' if i % 2 else '$trim', (a[0]+c[0])/2, 0.75, (a[1]+c[1])/2, 0.05, 1.35, L, 0, ry)
for x, z in ((-1.4, 0.2), (-0.9, -0.75), (0, -1.0), (0.9, -0.75), (1.4, 0.2)): p.box('$post[axis=y]', x, 0.8, z, 0.08, 1.6, 0.08)
p.box('$log[axis=x]', 0, 0.18, -0.5, 0.9, 0.36, 0.36); p.item('fishing_rod', 0.55, 0.7, 0.0, 0.9, 0, 90, 0); p.spot(0, 0, 0.45, 1.4, 0.6, 'fish')
p = Part('snowman', (0.5, 0.5), '雪人  Snowman')
p.box('snow_block', 0, 0.32, 0, 0.7, 0.64, 0.7); p.box('snow_block', 0, 0.85, 0, 0.52, 0.5, 0.52); p.box('snow_block', 0, 1.25, 0, 0.4, 0.38, 0.4); p.box('$dark', 0, 1.46, 0, 0.54, 0.05, 0.54); p.box('$dark', 0, 1.6, 0, 0.32, 0.26, 0.32); p.box('orange_terracotta', 0, 1.23, 0.28, 0.07, 0.07, 0.22)
for x in (-0.09, 0.09): p.box('black_concrete', x, 1.32, 0.2, 0.05, 0.05, 0.03)
p.pole((-0.25, 0.9, 0), (-0.72, 1.2, 0.05), 0.05); p.pole((0.25, 0.9, 0), (0.72, 1.1, 0.12), 0.05); p.box('$cloth', 0, 1.06, 0, 0.5, 0.1, 0.5); p.box('$cloth', 0.13, 0.92, 0.27, 0.12, 0.3, 0.05)
p.spot(0, 0, 0, 0.8, 1.7, 'say 雪人不說話，但看起來很冷。 | The snowman says nothing, but looks cold. // 你跟它握手，它的手掉了。你趕快插回去。 | You shake its hand. It comes off. You quickly put it back.')
p = Part('snow_blob', (0.7, 0.6), '雪堆  Snow drift')
p.box('snow_block', 0, 0.12, 0, 1.1, 0.26, 0.8, 0, 15, 4); p.box('snow_block', 0.2, 0.24, 0.05, 0.6, 0.24, 0.5, 0, 40, -6); p.pole((-0.2, 0.1, 0), (-0.25, 0.95, 0.05), 0.05); p.box('$cloth', -0.1, 0.84, 0.05, 0.3, 0.18, 0.02)

# ───────────── 路標 ─────────────
def signpost(id, note, h, arms, *extra):
    p = Part(id, (0.5, 0.5), note, arms=arms); p.pole((0, 0, 0), (0.03, h, 0.02), 0.15); p.box('$dark', 0.03, h+0.04, 0.02, 0.24, 0.08, 0.24, 0, 20)
    for i in range(3): p.box(('cobblestone', 'mossy_cobblestone', 'andesite')[i], math.cos(i*2.1)*0.2, 0.1, math.sin(i*2.1)*0.2, 0.28, 0.22, 0.26, 0, i*40)
    for e in extra: e(p)
    p.spot(0, 0, 0, 0.9, h, 'gossip'); return p
signpost('sign_post', '路標  Signpost', 2.6, (2.3, 1.95, 1.6))
signpost('sign_tall', '高路標和提燈  Tall signpost with a lantern', 3.0, (2.7, 2.35, 2.0, 1.65), lambda p: (p.pole((0, 1.3, 0), (-0.5, 1.42, 0), 0.06), p.box('lantern[hanging=true]', -0.46, 1.12, 0, 0.5, 0.5, 0.5, f='glow')))
signpost('sign_old', '歪掉的老路標  Crooked old signpost', 2.3, (2.0, 1.6), lambda p: (p.box('moss_block', 0.02, 0.5, 0.06, 0.2, 0.4, 0.12), p.box('red_mushroom', 0.35, 0.22, 0.25, 0.45, 0.45, 0.45)))
p = Part('sign_arm', (0.3, 0.3), '路標的指標，會自己指向真的方向  An arm that points the real way')
p.box('$plank', 0, 0, 0.66, 0.07, 0.24, 1.25); p.box('$plank', 0, 0, 1.33, 0.068, 0.17, 0.17, 45)
p = Part('notice_board', (1.1, 0.4), '公布欄  Notice board')
for x in (-0.95, 0.95): p.box('$post[axis=y]', x, 1.0, 0, 0.12, 2.0, 0.12)
p.box('$plank', 0, 1.25, 0, 1.85, 1.1, 0.07)
for sd in (-1, 1): p.strip('$dark', (0, 2.28, 0), (0, 2.0, sd*0.34), 2.3, 0.06)
for x, y, r, b in ((-0.6, 1.45, 4, 'white_wool'), (-0.1, 1.3, -6, 'bone_block'), (0.4, 1.5, 3, 'white_wool'), (0.62, 1.05, -4, 'bone_block'), (-0.5, 0.95, 7, 'bone_block')): p.box(b, x, y, 0.045, 0.34, 0.36, 0.015, 0, 0, r); p.box('red_terracotta', x, y+0.15, 0.058, 0.04, 0.04, 0.02)
p.item('filled_map', 0.1, 0.98, 0.05, 0.42, 0, 0, 5); p.spot(0, 0.5, 0, 1.8, 1.4, 'gossip')
p = Part('bench', (0.8, 0.4), '長椅  Bench')
for x in (-0.6, 0.6): p.box('$log[axis=z]', x, 0.17, 0, 0.18, 0.34, 0.4)
p.box('$plank', 0, 0.38, 0, 1.6, 0.08, 0.42); p.pole((-0.62, 0.38, -0.2), (-0.62, 0.95, -0.32), 0.08); p.pole((0.62, 0.38, -0.2), (0.62, 0.95, -0.32), 0.08); p.box('$plank', 0, 0.78, -0.29, 1.6, 0.24, 0.05, -12)
p.spot(0, 0, 0, 1.5, 0.9, 'rest')
p = Part('watch_tower', (1.0, 1.0), '瞭望台  Lookout', tall=6, view=1.5)
for x in (-1, 1):
    for z in (-1, 1): p.pole((x*0.85, 0, z*0.85), (x*0.62, 3.1, z*0.62), 0.13)
for a, c in (((-0.8, 0.5, 0.8), (0.68, 2.2, 0.68)), ((0.8, 0.5, -0.8), (-0.68, 2.2, -0.68)), ((0.8, 0.5, 0.8), (0.68, 2.2, -0.68)), ((-0.8, 0.5, -0.8), (-0.68, 2.2, 0.68))): p.pole(a, c, 0.07)
p.box('$plank', 0, 3.1, 0, 1.6, 0.1, 1.6)
for x in (-1, 1): p.box('$post[axis=z]', x*0.75, 3.62, 0, 0.07, 0.07, 1.55); p.box('$post[axis=x]', 0, 3.62, x*0.75, 1.55, 0.07, 0.07)
for x in (-1, 1):
    for z in (-1, 1): p.box('$post[axis=y]', x*0.75, 4.05, z*0.75, 0.09, 1.9, 0.09)
for r, y in ((2.0, 5.02), (1.4, 5.16), (0.7, 5.3)): p.box('$cloth' if r != 1.4 else '$trim', 0, y, 0, r, 0.15, r)
for i in range(7): p.box('$plank', 0.0, 0.35+i*0.42, 1.0-i*0.045, 0.5, 0.06, 0.09)
for x in (-0.27, 0.27): p.pole((x, 0, 1.06), (x, 3.15, 0.74), 0.07)
p.box('lantern[hanging=true]', 0, 4.7, 0, 0.6, 0.6, 0.6, f='glow'); p.spot(0, 0, 0.6, 1.4, 2.4, 'gossip')
p = Part('sky_flag', (0.4, 0.4), '小旗杆  Little flagpole')
p.pole((0, 0, 0), (0, 2.6, 0), 0.07); p.box('$cloth', 0.36, 2.35, 0, 0.7, 0.4, 0.03, 0, 8); p.box('$trim', 0.36, 2.35, 0, 0.7, 0.13, 0.035, 0, 8); p.box('andesite', 0, 0.08, 0, 0.4, 0.18, 0.4, 0, 30)

# ───────────── 驛站 ─────────────
p = Part('tea_stall', (1.8, 1.4), '茶棚  Tea stall', tall=4)
for x in (-1.6, 1.6): p.box('$post[axis=y]', x, 1.05, 1.1, 0.13, 2.1, 0.13); p.box('$post[axis=y]', x, 1.35, -1.0, 0.13, 2.7, 0.13)
for i in range(5): p.strip('$cloth' if i % 2 == 0 else '$trim', (-1.44+i*0.72, 2.72, -1.2), (-1.44+i*0.72, 2.05, 1.35), 0.73, 0.06)
p.box('$plank', 0, 0.05, 0, 3.4, 0.1, 2.4); p.box('$plank', 0, 1.3, -1.02, 3.1, 0.07, 0.3); p.box('$plank', 0, 1.8, -1.02, 3.1, 0.07, 0.3)
for x, y, b in ((-1.1, 1.45, 'brown_terracotta'), (-0.75, 1.43, 'orange_terracotta'), (-0.3, 1.46, 'cyan_terracotta'), (0.5, 1.45, 'red_terracotta'), (1.0, 1.44, 'brown_terracotta'), (-0.6, 1.95, 'green_terracotta'), (0.2, 1.95, 'white_terracotta'), (0.8, 1.96, 'light_blue_terracotta')): p.box(b, x, y, -1.02, 0.22, 0.24, 0.2, 0, x*30)
p.box('$dark', 0, 0.52, 0.2, 2.4, 0.84, 0.5); p.box('$plank', 0, 0.97, 0.2, 2.6, 0.08, 0.66); p.box('campfire[lit=true]', 0.75, 1.2, 0.2, 0.42, 0.42, 0.42, f='glow'); p.box('iron_block', 0.75, 1.45, 0.2, 0.26, 0.22, 0.26); p.box('iron_block', 0.93, 1.48, 0.2, 0.16, 0.06, 0.06, 0, 0, 30)
for x in (-0.8, -0.45, -0.1): p.box('white_terracotta', x, 1.07, 0.32, 0.12, 0.12, 0.12)
p.box('lantern[hanging=true]', -1.35, 1.82, 1.1, 0.5, 0.5, 0.5, f='glow'); p.box('lantern[hanging=true]', 1.35, 1.82, 1.1, 0.5, 0.5, 0.5, f='glow'); p.k['smoke'] = (0.75, 1.7, 0.2); p.spot(0, 0.9, 0.2, 1.6, 0.7, 'effect saturation 1', 'effect regeneration 6', 'say 你喝了一杯熱茶。 | You have a cup of hot tea.')
p = Part('hitching', (1.4, 0.7), '拴馬樁和飼料槽  Hitching rail and trough')
for x in (-1.2, 0, 1.2): p.box('$post[axis=y]', x, 0.55, -0.4, 0.13, 1.1, 0.13)
p.box('$post[axis=x]', 0, 1.0, -0.4, 2.7, 0.1, 0.1); p.box('$dark', 0, 0.2, 0.25, 1.9, 0.1, 0.6)
for z in (-0.04, 0.54): p.box('$plank', 0, 0.36, z, 1.9, 0.36, 0.07)
for x in (-0.95, 0.95): p.box('$plank', x, 0.36, 0.25, 0.07, 0.36, 0.6)
p.box('hay_block', -0.4, 0.38, 0.25, 0.95, 0.26, 0.48); p.box('cyan_concrete', 0.52, 0.4, 0.25, 0.8, 0.1, 0.5); p.box('$dark', 0.06, 0.36, 0.25, 0.06, 0.34, 0.55); p.item('lead', 0.7, 0.8, -0.32, 0.5); p.spot(0, 0, 0.2, 1.8, 1.0, 'feed')
p = Part('anvil_bench', (0.8, 0.7), '鐵匠的砧  Travelling smithy')
p.box('$log[axis=y]', -0.25, 0.24, 0, 0.6, 0.48, 0.6, 0, 15); p.box('anvil[facing=north]', -0.25, 0.74, 0, 0.55, 0.55, 0.55, 0, 15); p.box('stone_bricks', 0.55, 0.3, -0.15, 0.6, 0.6, 0.6); p.box('campfire[lit=true]', 0.55, 0.82, -0.15, 0.5, 0.45, 0.5, f='glow'); p.item('iron_pickaxe', 0.55, 0.32, 0.22, 0.5, -10, 0, 20); p.item('iron_ingot', -0.6, 0.04, 0.45, 0.35, 90); p.k['smoke'] = (0.55, 1.2, -0.15); p.spot(-0.1, 0, 0, 1.4, 1.2, 'mend')
p = Part('mine_cart', (1.0, 0.8), '礦車和一小段軌道  Mine cart on a bit of rail')
for x in (-0.8, -0.27, 0.27, 0.8): p.box('$dark', x, 0.05, 0, 0.16, 0.08, 1.0)
for z in (-0.32, 0.32): p.box('iron_block', 0, 0.12, z, 2.0, 0.06, 0.06)
p.box('polished_andesite', 0, 0.35, 0, 1.0, 0.1, 0.7)
for z in (-0.35, 0.35): p.box('polished_andesite', 0, 0.58, z, 1.1, 0.5, 0.07); p.box('$dark', -0.35, 0.22, z, 0.2, 0.2, 0.06); p.box('$dark', 0.35, 0.22, z, 0.2, 0.2, 0.06)
for x in (-0.52, 0.52): p.box('polished_andesite', x, 0.58, 0, 0.07, 0.5, 0.7)
for x, z, b, r in ((-0.25, 0.1, 'coal_ore', 20), (0.2, -0.1, 'iron_ore', 50), (0.05, 0.15, 'coal_ore', 70), (0.3, 0.12, 'copper_ore', 10)): p.box(b, x, 0.72, z, 0.34, 0.32, 0.34, 10, r, 8)
p.spot(0, 0, 0, 1.2, 1.0, 'loot miner', once=True)
p = Part('cushions', (0.9, 0.7), '坐墊和矮桌  Cushions and a low table')
p.box('$plank', 0, 0.26, 0, 0.8, 0.07, 0.55); 
for x in (-0.32, 0.32): p.box('$dark', x, 0.12, 0, 0.08, 0.24, 0.45)
for x, z, b in ((-0.68, 0.1, '$cloth'), (0.68, -0.05, '$trim'), (0.05, 0.55, '$cloth')): p.box(b, x, 0.07, z, 0.42, 0.13, 0.42, 0, x*25)
p.box('white_terracotta', -0.15, 0.35, 0.05, 0.11, 0.11, 0.11); p.box('brown_terracotta', 0.12, 0.38, -0.05, 0.2, 0.17, 0.2, 0, 20)

# ───────────── 占卜 ─────────────
p = Part('fortune_tent', (1.5, 1.4), '占卜帳  Fortune tent', tall=4)
for x in (-1.3, 1.3):
    for z in (-1.15, 1.15): p.box('$post[axis=y]', x, 1.0, z, 0.1, 2.0, 0.1)
for i in range(4): p.box('$cloth' if i % 2 == 0 else '$trim', -0.98+i*0.65, 1.0, -1.17, 0.65, 2.0, 0.05)
for sd in (-1, 1):
    for z in (-0.86, -0.29): p.box('$trim' if z < -0.5 else '$cloth', sd*1.32, 1.0, z, 0.05, 2.0, 0.57)
    p.strip('$cloth', (sd*1.28, 2.0, 1.2), (sd*1.05, 0.1, 1.22), 0.42, 0.05, roll=90)
for r, y, b in ((2.95, 2.05, '$cloth'), (2.2, 2.2, '$trim'), (1.45, 2.36, '$cloth'), (0.7, 2.54, '$trim')): p.box(b, 0, y, 0, r, 0.17, r*0.9)
p.box('gold_block', 0, 2.74, 0, 0.16, 0.2, 0.16, 0, 45); p.box('$dark', 0, 0.35, 0.15, 0.9, 0.7, 0.6); p.box('$cloth', 0, 0.72, 0.15, 1.15, 0.05, 0.85); p.box('$cloth', 0, 0.52, 0.58, 1.15, 0.4, 0.04)
p.box('polished_blackstone', 0, 0.78, 0.2, 0.22, 0.08, 0.22); p.box('amethyst_block', 0, 0.95, 0.2, 0.27, 0.27, 0.27, 45, 45, 0, 'glow'); p.box('purple_candle[candles=3,lit=true]', -0.38, 0.99, 0.1, 0.5, 0.5, 0.5, f='glow'); p.item('paper', 0.35, 0.76, 0.3, 0.26, 90, 0, 20); p.item('paper', 0.42, 0.77, 0.15, 0.26, 90, 0, -30)
p.box('soul_lantern[hanging=true]', 0, 1.7, -0.5, 0.5, 0.5, 0.5, f='glow'); p.spot(0, 0, 0.35, 1.3, 1.2, 'effect luck 180', 'gossip')
p = Part('star_table', (0.7, 0.7), '星盤桌  Star chart table')
p.box('$log[axis=y]', 0, 0.35, 0, 0.3, 0.7, 0.3); disc(p, 'polished_andesite', 0.73, 1.1, 0.08); disc(p, 'blue_terracotta', 0.775, 0.9, 0.03); 
for i in range(7): p.box('gold_block', math.cos(i*2.4)*0.09*(i % 4+0.6), 0.8, math.sin(i*2.4)*0.09*(i % 4+0.6), 0.05, 0.02, 0.05, 0, i*30)
p.pole((-0.35, 0.8, -0.2), (0.25, 1.35, 0.2), 0.1, 'gold_block'); p.spot(0, 0, 0, 1.0, 1.3, 'gossip')
p = Part('card_rug', (0.9, 0.7), '攤在地上的牌  Cards on a rug')
p.box('$cloth', 0, 0.02, 0, 1.6, 0.04, 1.1)
for i, x in enumerate((-0.5, -0.17, 0.17, 0.5)): p.box('white_wool', x, 0.05, 0.05*(-1)**i, 0.24, 0.02, 0.36, 0, 8*(i-1.5)); p.box(('red_terracotta', 'gold_block', 'blue_terracotta', 'green_terracotta')[i], x, 0.062, 0.05*(-1)**i, 0.12, 0.012, 0.16, 0, 8*(i-1.5)+45)
p.box('candle[candles=2,lit=true]', 0.65, 0.29, -0.4, 0.5, 0.5, 0.5, f='glow'); p.spot(0, 0, 0, 1.4, 0.4, 'gossip')

# ───────────── 看天 ─────────────
p = Part('sundial', (0.8, 0.8), '日晷  Sundial')
p.box('stone_bricks', 0, 0.12, 0, 1.4, 0.24, 1.4, 0, 0); p.box('andesite', 0, 0.45, 0, 0.6, 0.45, 0.6); disc(p, 'smooth_stone', 0.71, 1.15, 0.1); p.strip('gold_block', (0, 0.76, 0.3), (0, 1.12, -0.28), 0.05, 0.12)
for i in range(8): a = i*math.pi/4; p.box('polished_blackstone', math.cos(a)*0.42, 0.77, math.sin(a)*0.42, 0.05, 0.02, 0.12, 0, 90-math.degrees(a))
p.spot(0, 0, 0, 1.3, 1.2, 'sky sun')
p = Part('windmill', (1.1, 1.1), '小風車  Little windmill', tall=5, view=1.4, axle=(0, 2.75, 0.82))
for i, (y, w) in enumerate(((0.35, 1.8), (0.95, 1.6), (1.55, 1.42), (2.15, 1.26), (2.72, 1.12))): disc(p, 'stone_bricks' if i == 0 else ('white_terracotta' if i % 2 else 'light_gray_terracotta'), y, w, 0.62)
for r, y in ((1.35, 3.1), (0.95, 3.3), (0.5, 3.5)): p.box('$dark', 0, y, 0, r, 0.22, r)
p.box('$dark', 0, 0.55, 0.9, 0.45, 0.95, 0.06); p.box('shroomlight', 0, 1.6, 0.71, 0.24, 0.26, 0.05, f='glow'); p.box('$post[axis=z]', 0, 2.75, 0.65, 0.16, 0.16, 0.5); p.box('$dark', 0, 2.75, 0.84, 0.26, 0.26, 0.12, f='spin')
for i in range(4):
    a = i*math.pi/2+0.4; c, s_ = math.cos(a), math.sin(a); d = math.degrees(a)
    p.box('$dark', c*0.85, 2.75+s_*0.85, 0.84, 1.7, 0.07, 0.05, 0, 0, d, 'mill'); p.box('$trim', c*1.0-s_*0.17, 2.75+s_*1.0+c*0.17, 0.83, 1.25, 0.32, 0.03, 0, 0, d, 'mill')
p.spot(0, 0, 0, 1.7, 2.2, 'whirl')
p = Part('wind_chimes', (0.9, 0.4), '風鈴架  Wind chimes', sound='block.amethyst_block.chime', hang=1.97)
for x in (-0.8, 0.8): p.box('$post[axis=y]', x, 1.0, 0, 0.1, 2.0, 0.1)
p.box('$post[axis=x]', 0, 2.02, 0, 1.9, 0.1, 0.14); p.box('$dark', 0, 2.1, 0, 2.1, 0.06, 0.3)
for i, x in enumerate((-0.55, -0.28, 0, 0.28, 0.55)): L = (0.5, 0.7, 0.9, 0.65, 0.45)[i]; p.pole((x, 1.97, 0), (x, 1.75, 0), 0.02, 'white_wool', 'sway'); p.box(('gold_block', 'amethyst_block', 'copper_block', 'amethyst_block', 'gold_block')[i], x, 1.75-L/2, 0, 0.08, L, 0.08, f='sway'); p.box('$cloth', x, 1.75-L-0.16, 0, 0.13, 0.2, 0.02, 6-3*i, f='sway')
p.spot(0, 0.8, 0, 1.5, 1.2, 'chime')
p = Part('weather_vane', (0.6, 0.6), '風向雞  Weathercock', axle=(0, 1.9, 0))
p.box('cobblestone', 0, 0.12, 0, 0.6, 0.24, 0.6, 0, 20); p.box('$post[axis=y]', 0, 1.0, 0, 0.09, 1.7, 0.09); p.box('iron_block', 0, 1.7, 0, 0.9, 0.04, 0.04); p.box('iron_block', 0, 1.7, 0, 0.04, 0.04, 0.9)
p.box('gold_block', 0, 2.0, 0, 0.07, 0.24, 0.4); p.box('gold_block', 0, 2.2, 0.2, 0.065, 0.24, 0.13); p.box('red_terracotta', 0, 2.36, 0.2, 0.05, 0.1, 0.13); p.box('gold_block', 0, 2.17, 0.31, 0.05, 0.05, 0.1); p.box('gold_block', 0, 2.13, -0.24, 0.06, 0.3, 0.14, -25); p.box('gold_block', 0, 1.82, 0, 0.05, 0.16, 0.05)
p.k['watch'] = True; p.spot(0, 0, 0, 0.8, 2.3, 'sky change')
p = Part('rain_gauge', (0.6, 0.5), '雨量筒和筆記  Rain gauge and notes')
p.box('$plank', 0, 0.62, 0, 0.9, 0.07, 0.6)
for x in (-0.36, 0.36): p.box('$post[axis=y]', x, 0.3, 0, 0.08, 0.6, 0.45)
p.box('glass', -0.22, 0.88, 0, 0.18, 0.44, 0.18); p.box('cyan_concrete', -0.22, 0.75, 0, 0.13, 0.17, 0.13); p.item('writable_book', 0.2, 0.67, 0.05, 0.4, 90, 0, 15); p.item('clock', 0.32, 0.8, -0.18, 0.26); p.spot(0, 0, 0, 1.0, 1.1, 'sky rain')

# ───────────── 熱氣球 ─────────────
def basket(p, x, y, z, rx=0, ry=0, tilt=0):
    p.box('$dark', x, y+0.06, z, 1.1, 0.1, 1.1)
    for sd in (-1, 1): p.box('$plank', x+sd*0.55, y+0.42, z, 0.08, 0.72, 1.1); p.box('$plank', x, y+0.42, z+sd*0.55, 1.1, 0.72, 0.08); p.box('$cloth', x+sd*0.55, y+0.8, z, 0.12, 0.08, 1.2); p.box('$cloth', x, y+0.8, z+sd*0.55, 1.2, 0.08, 0.12)
p = Part('balloon_up', (1.0, 1.0), '拴著的熱氣球  Tethered balloon', tall=9, view=2.2); basket(p, 0, 0, 0)
prof = [(0.55, 2.3), (1.35, 3.1), (1.97, 4.2), (1.93, 5.3), (1.3, 6.3), (0.35, 6.85)]
for k in range(5):
    (r0, y0), (r1, y1) = prof[k], prof[k+1]
    for i in range(10): a = 2*math.pi*(i+0.5)/10; p.strip('$cloth' if i % 2 else '$trim', (math.cos(a)*r1, y1, math.sin(a)*r1), (math.cos(a)*r0, y0, math.sin(a)*r0), 2*math.tan(math.pi/10)*(max(r0, r1)*0.75+min(r0, r1)*0.25)+0.02, 0.05)
p.box('$cloth', 0, 6.88, 0, 0.75, 0.08, 0.75, 0, 18)
for x in (-1, 1):
    for z in (-1, 1): p.pole((x*0.5, 0.82, z*0.5), (x*0.38, 2.35, z*0.38), 0.04, 'white_wool')
p.box('iron_block', 0, 1.75, 0, 0.35, 0.2, 0.35); p.box('campfire[lit=true]', 0, 2.05, 0, 0.5, 0.5, 0.5, f='glow'); p.pole((0.55, 0.5, 0.55), (0.95, 0, 0.95), 0.04, 'white_wool'); p.pole((-0.55, 0.5, 0.55), (-0.95, 0, 0.95), 0.04, 'white_wool')
p.spot(0, 0, 0, 1.4, 1.2, 'need fuel')
p = Part('balloon_down', (2.6, 1.7), '癱掉的熱氣球  Collapsed balloon'); 
hgt = lambda x, z: max(0.06, 0.95*math.exp(-((x+0.4)**2/1.6+z*z/0.9))+0.18*math.sin(x*2.3+z*1.7))
for i in range(7):
    x0, x1 = -2.5+i*0.55, -2.5+(i+1)*0.55
    for j, (z0, z1) in enumerate(((-1.4, -0.7), (-0.7, 0), (0, 0.7), (0.7, 1.4))):
        w = 1 if 0 < i < 6 else 0.6; xm = (x0+x1)/2; p.strip('$cloth' if i % 2 else '$trim', (xm, hgt(xm, z0*w), z0*w), (xm, hgt(xm, z1*w), z1*w), 0.6, 0.06)
q0 = len(p.p); basket(p, 1.95, 0.05, 0)
for z in (-0.4, 0.4): p.pole((1.4, 0.8, z), (0.9, 0.3, z*1.4), 0.04, 'white_wool')
p.spot(1.95, 0, 0, 1.4, 1.2, 'need fuel'); p.spot(-0.8, 0, 0, 2.0, 1.0, 'say 布還是溫的，像一隻很累的動物。 | The cloth is still warm, like some very tired animal.')
p = Part('sandbags', (0.6, 0.5), '沙袋  Sandbags')
for x, y, z, r in ((-0.3, 0.13, 0, 10), (0.15, 0.13, 0.12, -15), (0.42, 0.12, -0.2, 40), (-0.05, 0.36, 0.03, 25)): p.box('sandstone' if r != 40 else 'sand', x, y, z, 0.46, 0.25, 0.32, 0, r, 4)

# ───────────── 稻草人 ─────────────
def scarecrow(id, note, head, face, hat=True):
    p = Part(id, (0.5, 0.5), note, watch=True); p.box('$post[axis=y]', 0, 0.75, 0, 0.12, 1.5, 0.12); p.box('$post[axis=x]', 0, 1.32, 0, 1.7, 0.1, 0.1)
    p.box('$cloth', 0, 1.12, 0, 0.52, 0.72, 0.3); p.box('$trim', 0, 0.98, 0.155, 0.2, 0.18, 0.01, 0, 0, 12)
    for sd in (-1, 1): p.box('$cloth', sd*0.5, 1.3, 0, 0.52, 0.22, 0.22, 0, 0, -sd*6); p.box('hay_block', sd*0.82, 1.27, 0, 0.18, 0.14, 0.14, 0, 0, sd*20)
    p.box('hay_block', 0, 0.7, 0, 0.44, 0.2, 0.24); p.box(head, 0, 1.75, 0, 0.44, 0.42, 0.44)
    if face:
        for x in (-0.1, 0.1): p.box('black_concrete', x, 1.8, 0.225, 0.07, 0.08, 0.01, 0, 0, 45)
        p.box('black_concrete', 0, 1.65, 0.225, 0.22, 0.04, 0.01)
    if hat: p.box('hay_block', 0, 1.98, 0, 0.72, 0.05, 0.72); p.box('hay_block', 0, 2.1, 0, 0.38, 0.22, 0.38)
    p.spot(0, 0, 0, 0.8, 2.1, 'say 稻草。只是稻草。……對吧？ | Straw. Just straw. ...Right? // 你伸手碰它，它的手是暖的。 | You touch it. Its hand is warm. // 它的笑容好像跟剛才不一樣。 | Its smile looks different from before.'); return p
scarecrow('scarecrow', '稻草人  Scarecrow', 'hay_block', True); scarecrow('scarecrow_pumpkin', '南瓜頭稻草人  Pumpkin-headed scarecrow', 'carved_pumpkin[facing=south]', False, False)
def crops(id, note, crop, n1=4):
    p = Part(id, (1.2, 0.8), note)
    for z in (-0.5, 0, 0.5): p.box('coarse_dirt', 0, 0.03, z, 2.3, 0.07, 0.34)
    for z in (-0.5, 0, 0.5):
        for i in range(n1): p.box(crop, -0.85+i*0.57, 0.36 if 'pumpkin' not in crop else 0.2, z, 0.6 if 'pumpkin' not in crop else 0.36, 0.62 if 'pumpkin' not in crop else 0.32, 0.6 if 'pumpkin' not in crop else 0.36, 0, (i*37+z*50) % 40) if (i+z*2) % 3 or 'pumpkin' not in crop else None
    p.spot(0, 0, 0, 1.8, 0.6, 'loot field', once=True); return p
crops('crops_wheat', '野麥田  Wild wheat', 'wheat[age=7]'); crops('crops_carrot', '胡蘿蔔田  Carrot patch', 'carrots[age=7]'); crops('crops_pumpkin', '南瓜田  Pumpkin patch', 'pumpkin')
p = Part('hay_stack', (0.8, 0.8), '乾草堆  Haystack')
for y, w, r in ((0.3, 1.4, 0), (0.75, 1.15, 25), (1.12, 0.8, 50), (1.4, 0.45, 10)): p.box('hay_block', 0, y, 0, w, 0.5, w, 0, r)
p.item('iron_hoe', 0.65, 0.6, 0.45, 1.0, 0, 40, 10); p.spot(0, 0, 0, 1.4, 1.5, 'say 你在裡面找到一根針。你把它放了回去。 | You find a needle. You put it back.')

# ───────────── 陷阱 ─────────────
def cage(id, note, s, h, b='iron_block'):
    p = Part(id, (s/2+0.1, s/2+0.1), note); p.box('$dark', 0, 0.04, 0, s+0.1, 0.08, s+0.1); p.box('$dark', 0, h, 0, s+0.1, 0.09, s+0.1); m = int(s/0.3)
    for i in range(m+1):
        t = -s/2+s*i/m
        for sd in (-1, 1): p.box(b, t, h/2, sd*s/2, 0.045, h, 0.045)
        if 0 < i < m:
            for sd in (-1, 1): p.box(b, sd*s/2, h/2, t, 0.045, h, 0.045)
    p.box('gold_block', 0.05, h*0.5, s/2+0.04, 0.16, 0.18, 0.06); p.spot(0, 0, 0, s+0.25, h+0.1, 'free'); return p
cage('cage_small', '小籠子  Small cage', 1.2, 1.15); cage('cage_tall', '關人的籠子  Man-sized cage', 1.35, 2.15, '$post[axis=y]')
p = Part('cocoon', (0.7, 0.7), '蜘蛛繭  Cocoon')
for y, w, r in ((0.25, 0.55, 0), (0.65, 0.8, 30), (1.1, 0.85, 10), (1.52, 0.65, 40), (1.85, 0.35, 20)): p.box('white_wool', 0, y, 0, w, 0.48, w, 0, r)
for i in range(5): a = i*1.26; p.pole((0, 1.5, 0), (math.cos(a)*1.2, 0.02, math.sin(a)*1.2), 0.03, 'white_wool')
p.box('cobweb', 0.55, 0.45, 0.4, 0.8, 0.8, 0.8); p.box('cobweb', -0.5, 0.4, -0.3, 0.7, 0.7, 0.7); p.spot(0, 0, 0, 1.0, 2.0, 'free')
p = Part('cheese_trap', (0.9, 0.9), '超級可疑的陷阱  An extremely obvious trap')
p.box('composter', 0, 1.0, 0, 1.5, 1.3, 1.5, -24); p.pole((0.0, 0, 0.62), (0.0, 0.85, 0.55), 0.08); p.item('cake', 0, 0.25, 0.05, 0.6, 0, 10); p.pole((0, 0.05, 0.62), (0.75, 0.04, 0.85), 0.03, 'white_wool'); p.spot(0, 0, 0.2, 1.4, 1.0, 'free')
p = Part('bait', (0.4, 0.4), '誘餌  Bait'); p.item('sweet_berries', 0, 0.05, 0, 0.4, 90, 0, 20); p.item('sweet_berries', 0.25, 0.05, 0.2, 0.35, 90, 0, 70); p.item('bone', -0.2, 0.05, 0.2, 0.4, 90, 0, 110)

# ───────────── 小船 ─────────────
def boat(p, b='$plank', y=0.0):
    p.box('$dark', 0, y+0.12, 0, 1.9, 0.12, 0.72)
    for sd in (-1, 1): p.box(b, 0, y+0.36, sd*0.5, 2.1, 0.42, 0.09, sd*14); p.strip(b, (1.0, y+0.36, sd*0.5), (1.65, y+0.48, 0), 0.09, 0.42)
    p.box(b, -1.05, y+0.36, 0, 0.09, 0.44, 0.95)
    for x in (-0.55, 0.35): p.box('$plank', x, y+0.4, 0, 0.26, 0.06, 0.92)
p = Part('rowboat', (1.7, 0.9), '擱淺的小船  Stranded rowboat'); boat(p); p.pole((-0.2, 0.62, 0.55), (0.9, 0.06, 1.25), 0.06); p.box('$plank', 0.95, 0.06, 1.3, 0.42, 0.05, 0.18, 0, -32); p.box('sand', -0.5, 0.05, 0.75, 1.2, 0.16, 0.4, 0, 5, 3); p.item('potion', 0.35, 0.56, 0.1, 0.36, 0, 30); p.spot(0, 0, 0, 1.6, 0.8, 'book bottle', once=True)
p = Part('sailboat', (1.7, 0.9), '破帆小船  Boat with a torn sail', tall=4); boat(p); p.box('$post[axis=y]', 0.1, 1.65, 0, 0.1, 2.9, 0.1); p.box('$post[axis=z]', 0.1, 2.85, 0, 0.07, 0.07, 1.6)
for z, w, h in ((-0.52, 0.5, 1.5), (0, 0.5, 1.75), (0.52, 0.5, 1.1)): p.box('$trim' if z else '$cloth', 0.16, 2.8-h/2, z, 0.03, h, w, 0, 0, 4)
p.box('$cloth', 0.1, 3.02, 0.2, 0.02, 0.18, 0.4); p.box('barrel[facing=up]', -0.62, 0.66, 0.05, 0.42, 0.46, 0.42, 0, 15, 4); p.box('$cloth', 0.72, 0.55, -0.05, 0.4, 0.3, 0.42, 0, -12, 5); p.spot(0, 0, 0, 1.6, 0.9, 'loot boat', once=True)
p = Part('crab_pots', (0.7, 0.6), '蟹籠和漁網  Crab pots and a net')
for x, z, r in ((-0.3, 0, 10), (0.35, 0.1, -20)): p.box('$post[axis=x]', x, 0.05, z, 0.5, 0.06, 0.45, 0, r); p.box('$post[axis=x]', x, 0.42, z, 0.5, 0.06, 0.45, 0, r); [p.box('$post[axis=y]', x+a*0.2, 0.23, z+c*0.18, 0.05, 0.4, 0.05, 0, r) for a in (-1, 1) for c in (-1, 1)]
p.item('cod', -0.3, 0.14, 0, 0.34, 90, 0, 60); p.item('salmon', 0.33, 0.14, 0.1, 0.34, 90, 0, 20); p.box('cobweb', 0.0, 0.2, 0.5, 0.9, 0.3, 0.5); p.spot(0, 0, 0, 1.2, 0.7, 'loot fish', once=True)
p = Part('anchor', (0.5, 0.5), '生鏽的錨  Rusty anchor')
p.box('polished_blackstone', 0, 0.75, 0, 0.12, 1.3, 0.12, 0, 0, 14); p.box('polished_blackstone', -0.12, 1.2, 0, 0.6, 0.1, 0.1, 0, 0, 14); p.pole((0.14, 0.15, 0), (0.62, 0.45, 0), 0.12, 'polished_blackstone'); p.pole((0.14, 0.15, 0), (-0.32, 0.25, 0), 0.12, 'polished_blackstone'); p.box('sand', 0.1, 0.05, 0, 0.9, 0.16, 0.6, 0, 20)

# ───────────── 半埋 ─────────────
p = Part('stone_head', (1.3, 1.2), '半埋的石像頭  Half-buried stone head', tall=4, view=1.4)
b1, b2 = '$stone', '$stone2'
p.box(b1, 0, 0.75, -0.1, 1.7, 1.7, 1.5, 0, 0, 9); p.box(b2, -0.15, 1.72, -0.1, 1.8, 0.35, 1.6, 0, 0, 9); p.box(b1, -0.02, 0.85, 0.72, 0.32, 0.8, 0.35, 0, 0, 9); p.box(b2, -0.1, 1.3, 0.72, 1.35, 0.2, 0.2, 0, 0, 9)
for x in (-0.42, 0.38): p.box('black_concrete', x, 1.03+x*0.12, 0.655, 0.32, 0.2, 0.02, 0, 0, 9)
p.box(b2, 0.08, 0.3, 0.7, 0.75, 0.14, 0.12, 0, 0, 9)
for sd in (-1, 1): p.box(b1, sd*0.92, 0.85+sd*0.14, -0.1, 0.18, 0.6, 0.4, 0, 0, 9)
p.box('moss_block', -0.5, 1.93, 0, 0.7, 0.06, 0.9, 0, 0, 9); p.box('$soil', 0.75, 0.12, 0.7, 1.1, 0.35, 0.8, 0, 25, 6); p.box('$soil', -0.8, 0.1, 0.6, 1.0, 0.28, 0.9, 0, -20, -5); p.spot(0, 0, 0.1, 1.9, 1.9, 'dig relic', once=True)
p = Part('stone_hand', (0.9, 0.9), '伸出地面的石手  Stone hand', tall=4, view=1.3)
p.box('$stone', 0, 0.55, 0, 0.9, 1.1, 0.55); p.box('$stone2', 0, 0.12, 0, 1.05, 0.3, 0.7)
for x, h, r in ((-0.34, 0.85, 8), (-0.11, 1.0, 2), (0.12, 0.95, -3), (0.35, 0.72, -9)): p.box('$stone', x*1.12, 1.05+h/2, 0, 0.19, h, 0.24, 0, 0, r)
p.pole((0.42, 0.65, 0.05), (0.9, 1.25, 0.15), 0.24, '$stone'); p.box('$soil', 0.4, 0.08, 0.5, 1.0, 0.24, 0.6, 0, 20, 5); p.box('moss_block', -0.2, 1.05, 0.29, 0.4, 0.3, 0.04); p.spot(0, 0, 0, 1.2, 2.0, 'dig relic', once=True)
p = Part('columns', (1.6, 1.0), '倒塌的石柱  Fallen columns')
for y in (0.35, 1.0): p.box('$stone', -1.1, y, -0.3, 0.6, 0.66, 0.6, 0, 0); p.box('$stone', -1.1, y, -0.3, 0.6, 0.655, 0.6, 0, 45)
p.box('$stone2', -1.1, 0.08, -0.3, 0.95, 0.16, 0.95); p.box('$stone', -1.05, 1.42, -0.27, 0.5, 0.3, 0.5, 8, 20, 10)
for x, r in ((-0.1, 8), (0.6, 14), (1.25, 2)): p.box('$stone', x, 0.29, 0.35-x*0.15, 0.62, 0.58, 0.58, 0, r); p.box('$stone', x, 0.29, 0.35-x*0.15, 0.615, 0.58, 0.58, 45, r)
p.box('moss_block', 0.6, 0.62, 0.25, 0.5, 0.05, 0.4, 0, 14); p.box('$soil', 0.55, 0.07, 0.72, 0.9, 0.22, 0.5, 0, 15, 5); p.spot(0.5, 0, 0.3, 1.6, 0.8, 'dig relic', once=True)
p = Part('old_robot', (1.0, 0.9), '生鏽的老魔像  Rusted golem')
p.box('exposed_copper', 0, 0.75, 0, 1.0, 0.9, 0.6, -8); p.box('weathered_copper', 0, 1.42, 0.08, 0.5, 0.5, 0.5, 14); p.box('exposed_copper', 0, 1.32, 0.38, 0.12, 0.24, 0.12, 14)
for x in (-0.12, 0.12): p.box('redstone_block', x, 1.46, 0.34, 0.08, 0.06, 0.02, 14, 0, 0, 'glow')
for sd in (-1, 1): p.pole((sd*0.6, 1.05, 0), (sd*0.75, 0.15, 0.45), 0.24, 'weathered_copper'); p.box('oxidized_copper', sd*0.28, 0.17, 0.5, 0.32, 0.32, 0.95)
p.box('moss_block', -0.2, 1.22, -0.1, 0.6, 0.06, 0.5, -8); p.box('poppy', 0.75, 0.55, 0.5, 0.8, 0.8, 0.8); p.spot(0, 0, 0.1, 1.3, 1.7, 'need spark')
p = Part('rope_bridge', (0.9, 1.7), '繩橋殘骸  Remains of a rope bridge')
for x in (-0.7, 0.7):
    for z in (-1.5,): p.box('$log[axis=y]', x, 0.8, z, 0.2, 1.6, 0.2)
    P = [(1.45, -1.5), (0.95, -0.8), (0.6, 0.0), (0.32, 0.8), (0.05, 1.5)]
    for i in range(4): p.pole((x, P[i][0], P[i][1]), (x*(1-0.04*i), P[i+1][0], P[i+1][1]), 0.05, 'white_wool')
for i in range(7):
    if i == 4: continue
    z = -1.3+i*0.42; y = max(0.05, 0.75-0.13*i); p.box('$plank', 0.05*(-1)**i, y, z, 1.25, 0.06, 0.26, 10, 5*(-1)**i, 4*(i % 3-1))
p.spot(0, 0, 0, 1.4, 1.0, 'say 對岸呢？附近根本沒有河。 | Where is the other side? There is no river here.')
p = Part('dig_site', (1.0, 0.8), '挖掘坑  Dig site')
p.box('$soil', 0, 0.02, 0, 1.9, 0.05, 1.4)
for x in (-0.95, 0.95):
    for z in (-0.7, 0.7): p.box('$post[axis=y]', x, 0.2, z, 0.06, 0.4, 0.06)
for z in (-0.7, 0.7): p.box('white_wool', 0, 0.32, z, 1.9, 0.02, 0.02)
for x in (-0.95, 0.95): p.box('white_wool', x, 0.32, 0, 0.02, 0.02, 1.4)
p.item('brush', 0.5, 0.07, 0.3, 0.45, 90, 0, 40); p.box('terracotta', -0.3, 0.1, 0.05, 0.4, 0.2, 0.35, 20, 30, 15); p.item('bone', -0.1, 0.06, -0.35, 0.5, 90, 0, 80); p.box('bone_block[axis=x]', 0.35, 0.08, -0.25, 0.5, 0.12, 0.12, 0, 20); p.spot(0, 0, 0, 1.6, 0.4, 'dig relic', once=True)

# ───────────── 巨人 ─────────────
p = Part('giant_mug', (0.9, 0.9), '巨人的杯子  Giant mug', view=1.3)
for i in range(8): a = i*math.pi/4; p.box('white_terracotta' if i % 2 else 'light_gray_terracotta', math.cos(a)*0.7, 0.85, math.sin(a)*0.7, 0.6, 1.7, 0.12, 0, 90-math.degrees(a))
p.box('white_terracotta', 0, 0.06, 0, 1.0, 0.12, 1.0, 0, 22); p.box('brown_terracotta', 0, 1.35, 0, 1.0, 0.05, 1.0, 0, 22); p.box('white_terracotta', 1.05, 1.3, 0, 0.55, 0.16, 0.2); p.box('white_terracotta', 1.25, 0.9, 0, 0.16, 0.85, 0.2); p.box('white_terracotta', 1.05, 0.5, 0, 0.55, 0.16, 0.2); p.k['smoke'] = (0, 1.6, 0); p.spot(0, 0, 0, 1.6, 1.7, 'say 還是熱的。不管是誰的，他很快就會回來。 | Still hot. Whoever owns it will be back soon.', 'effect speed 30')
p = Part('giant_fork', (0.6, 2.0), '巨人的叉子  Giant fork')
p.box('iron_block', 0, 0.1, -0.7, 0.22, 0.12, 2.4); p.box('iron_block', 0, 0.13, 0.65, 0.85, 0.12, 0.4, -6)
for x in (-0.34, -0.11, 0.12, 0.35): p.box('iron_block', x, 0.2, 1.35, 0.11, 0.1, 1.1, -5)
p.spot(0, 0, 0, 1.2, 0.5, 'say 你試著舉起來。沒有用。 | You try to lift it. No.')
p = Part('giant_bread', (1.4, 0.9), '咬過的巨大麵包  Giant bitten loaf', view=1.2)
for x, w, h in ((-0.95, 0.5, 0.85), (-0.45, 0.55, 1.05), (0.1, 0.6, 1.1), (0.6, 0.5, 0.95)): p.box('orange_terracotta', x, h/2, 0, w, h, 1.4-abs(x)*0.25); p.box('brown_terracotta', x, h+0.02, 0, w*0.5, 0.07, 1.0, 0, 18)
for z, x in ((-0.4, 0.95), (0, 0.8), (0.4, 0.98)): p.box('smooth_sandstone', x, 0.4, z, 0.35, 0.75, 0.42, 0, z*30)
p.box('orange_terracotta', 1.35, 0.1, 0.5, 0.25, 0.18, 0.22, 0, 30); p.box('orange_terracotta', 1.25, 0.07, -0.55, 0.16, 0.12, 0.16, 0, 60); p.spot(0, 0, 0, 1.8, 1.2, 'loot giant', once=True)
p = Part('giant_boot', (1.4, 0.8), '巨人的靴子  Giant boot', tall=4, view=1.4)
p.box('brown_terracotta', -0.55, 1.35, 0, 1.0, 1.9, 1.0); p.box('brown_terracotta', 0.35, 0.55, 0, 1.6, 0.7, 1.0); p.box('brown_terracotta', 1.0, 0.45, 0, 0.55, 0.52, 0.9); p.box('black_terracotta', 0.3, 0.12, 0, 2.1, 0.24, 1.12); p.box('$cloth', -0.55, 2.3, 0, 1.15, 0.28, 1.15); p.box('black_concrete', -0.55, 2.46, 0, 0.8, 0.02, 0.8)
for y in (0.95, 1.3, 1.65): p.box('white_wool', -0.03, y, 0, 0.05, 0.06, 0.6, 12)
p.box('$dark', -0.55, 0.62, 0.52, 0.42, 0.75, 0.05); p.box('shroomlight', -0.55, 1.5, 0.52, 0.3, 0.3, 0.04, f='glow'); p.box('cobblestone', -0.8, 2.75, -0.2, 0.2, 0.6, 0.2); p.k['smoke'] = (-0.8, 3.1, -0.2); p.spot(-0.3, 0, 0, 1.7, 2.3, 'tiny')
p = Part('giant_prints', (0.9, 1.6), '巨大的腳印  Giant footprints')
for x, z in ((-0.4, 0.75), (0.4, -0.75)):
    p.box('coarse_dirt', x, 0.015, z, 0.75, 0.04, 1.1); p.box('coarse_dirt', x, 0.015, z-0.72, 0.6, 0.04, 0.3)
    for i in range(4): p.box('coarse_dirt', x-0.3+i*0.2, 0.015, z+0.68, 0.14, 0.04, 0.16)
p = Part('giant_dice', (0.7, 0.7), '巨人的骰子  Giant die')
p.box('quartz_block', 0, 0.55, 0, 1.1, 1.1, 1.1, 0, 18); 
for x, z in ((0, 0), (-0.28, -0.28), (0.28, 0.28)): q = rot = math.radians(18); p.box('red_terracotta', x*math.cos(q)+z*math.sin(q), 1.105, -x*math.sin(q)+z*math.cos(q), 0.2, 0.02, 0.2, 0, 18)
for x, y in ((-0.25, 0.8), (0.25, 0.3), (0.25, 0.8), (-0.25, 0.3)): p.box('black_concrete', x*math.cos(q)+0.555*math.sin(q), y, -x*math.sin(q)+0.555*math.cos(q), 0.18, 0.18, 0.02, 0, 18)
p.spot(0, 0, 0, 1.2, 1.2, 'say 你推了一下。沒動。你宣布自己擲出了三。 | You push it. Nothing. You declare that you rolled a three.')

# ───────────── 動物的事 ─────────────
p = Part('court_bench', (1.1, 0.6), '法官席  The bench')
p.box('$dark', 0, 0.5, 0, 1.7, 1.0, 0.5); p.box('$plank', 0, 1.03, 0, 1.9, 0.08, 0.7); p.box('$plank', 0, 0.5, 0.27, 1.2, 0.6, 0.04); p.box('gold_block', 0, 0.52, 0.3, 0.22, 0.22, 0.02, 0, 0, 45); p.box('$dark', 0.6, 1.12, 0.1, 0.24, 0.1, 0.1, 0, 25); p.box('$post[axis=x]', 0.42, 1.12, 0.15, 0.3, 0.04, 0.04, 0, 25); p.item('writable_book', -0.5, 1.09, 0.05, 0.36, 90, 0, 10)
p.spot(0, 0, 0, 1.6, 1.2, 'say 你翻了翻案卷。全部都是「咕」。 | You leaf through the case files. They all say "cluck".')
p = Part('stage', (1.5, 1.0), '小舞台  Little stage', tall=4)
p.box('$plank', 0, 0.16, 0, 2.8, 0.32, 1.7); p.box('$dark', 0, 0.16, 0.87, 2.85, 0.33, 0.05)
for x in (-1.35, 1.35): p.box('$post[axis=y]', x, 1.35, -0.7, 0.1, 2.1, 0.1); p.box('$cloth', x*0.86, 1.3, -0.68, 0.42, 1.9, 0.1)
p.box('$trim', 0, 1.3, -0.76, 2.3, 1.9, 0.04); p.box('$cloth', 0, 2.3, -0.66, 2.9, 0.3, 0.14); p.box('lantern', -1.2, 0.55, 0.65, 0.45, 0.45, 0.45, f='glow'); p.box('lantern', 1.2, 0.55, 0.65, 0.45, 0.45, 0.45, f='glow'); p.spot(0, 0.3, 0, 1.8, 0.4, 'sound block.note_block.bell', 'say 你鞠了個躬。有一隻羊鼓掌。 | You take a bow. One sheep claps.')
p = Part('flower_arch', (1.1, 0.5), '花拱門  Flower arch')
for x in (-0.95, 0.95): p.box('$post[axis=y]', x, 1.0, 0, 0.1, 2.0, 0.1); [p.box(('cherry_leaves', 'azalea_leaves', 'flowering_azalea_leaves')[(i+int(x > 0)) % 3], x+0.06*(-1)**i, 0.25+i*0.45, 0.04*(-1)**i, 0.32, 0.4, 0.32, 0, i*30) for i in range(5)]
for i, (x, y) in enumerate(((-0.7, 2.15), (-0.3, 2.32), (0.1, 2.36), (0.45, 2.28), (0.8, 2.1))): p.box(('flowering_azalea_leaves', 'cherry_leaves', 'azalea_leaves')[i % 3], x, y, 0, 0.45, 0.32, 0.36, 0, i*25, (20, 10, 0, -10, -22)[i])
p.box('$trim', 0, 0.02, 1.0, 0.7, 0.03, 1.8)
p = Part('loot_nest', (0.8, 0.8), '藏寶的窩  Treasure nest')
for i in range(9): a = i*0.7; p.box('$log[axis=x]' if i % 2 else '$post[axis=x]', math.cos(a)*0.55, 0.1+0.05*(i % 3), math.sin(a)*0.55, 0.75, 0.1, 0.1, 0, -math.degrees(a)+80+(i % 3)*12, 6*(i % 3-1))
p.box('hay_block', 0, 0.06, 0, 0.9, 0.1, 0.9, 0, 20); p.box('gold_block', 0.1, 0.17, 0.05, 0.16, 0.14, 0.16, 0, 30); p.item('clock', -0.18, 0.17, 0.1, 0.3, 70); p.item('spyglass', 0.05, 0.18, -0.2, 0.4, 90, 0, 60); p.item('emerald', 0.25, 0.15, -0.1, 0.24, 80); p.item('golden_helmet', -0.12, 0.2, -0.12, 0.34, 60); p.spot(0, 0, 0, 1.2, 0.5, 'steal')

# ───────────── 釣魚和小買賣 ─────────────
p = Part('fish_stall', (1.8, 1.3), '魚攤  Fish stall', tall=4)
for x in (-1.55, 1.55): p.pole((x, 0, 0.85), (x, 2.0, 0.85), 0.1); p.pole((x, 0, -0.85), (x, 2.45, -0.85), 0.1)
for i in range(6): p.strip('$trim' if i % 2 else '$cloth', (-1.45+i*0.58, 2.5, -1.0), (-1.45+i*0.58, 1.98, 1.15), 0.585, 0.05); p.box('$trim' if i % 2 else '$cloth', -1.45+i*0.58, 1.87, 1.15, 0.585, 0.24, 0.04, 10)
p.box('$plank', 0, 0.38, 0.3, 2.7, 0.76, 0.75); p.box('$dark', 0, 0.1, 0.69, 2.74, 0.1, 0.03); p.box('$dark', 0, 0.62, 0.69, 2.74, 0.08, 0.03)
p.box('snow_block', 0, 0.86, 0.32, 2.5, 0.16, 0.8, 10); p.box('packed_ice', -0.95, 0.93, 0.15, 0.3, 0.16, 0.3, 10, 25); p.box('packed_ice', 0.35, 0.94, 0.08, 0.24, 0.16, 0.26, 10, -30)
for i, x in enumerate((-1.02, -0.68, -0.34, 0.0, 0.34)): p.item(('cod', 'cod', 'salmon', 'salmon', 'tropical_fish')[i], x, 0.95-0.03*(i % 2), 0.42, 0.46, 100, 0, 38+7*(i % 3))
p.box('$dark', 0.98, 0.98, 0.3, 0.4, 0.08, 0.4); p.box('iron_block', 0.98, 1.16, 0.3, 0.06, 0.3, 0.06); p.box('iron_block', 0.98, 1.31, 0.3, 0.46, 0.05, 0.05, 0, 0, 9); p.box('gold_block', 0.77, 1.2, 0.3, 0.18, 0.03, 0.18); p.box('gold_block', 1.19, 1.26, 0.3, 0.18, 0.03, 0.18); p.item('cod', 0.77, 1.26, 0.3, 0.24, 90, 40)
p.pole((-1.5, 2.12, -0.55), (1.5, 2.12, -0.55), 0.05)
for i, x in enumerate((-1.1, -0.65, 0.15, 0.7, 1.15)): p.item(('salmon', 'cod', 'cod', 'pufferfish', 'salmon')[i], x, 1.86-0.04*(i % 2), -0.55, 0.42, 0, 12*(i % 3)-10, 45)
p.box('lantern[hanging=true]', -0.25, 1.86, 0.2, 0.45, 0.45, 0.45, f='glow'); p.box('barrel[facing=up]', -1.15, 0.27, -0.6, 0.5, 0.54, 0.5, 0, 12); p.spot(0, 0.3, 0.45, 2.2, 0.9, 'say 冰塊上的魚瞪著你。你先眨眼了。 | A fish on the ice stares at you. You blink first. // 秤有點歪，歪的方向對老闆有利。 | The scale is a little off, in the owner\'s favour. // 牌子寫：「今天的魚，昨天的價錢，前天的笑話。」 | A sign: today\'s fish, yesterday\'s prices, last week\'s jokes.')
p = Part('fish_crates', (0.8, 0.6), '冰魚箱  Crates of fish on ice')
def crate(p, x, y, z, w, r, fish):
    p.box('$plank', x, y+0.17, z, w, 0.34, 0.5, 0, r); p.box('$dark', x, y+0.08, z, w+0.03, 0.06, 0.53, 0, r); p.box('$dark', x, y+0.28, z, w+0.03, 0.06, 0.53, 0, r); p.box('snow_block', x, y+0.35, z, w-0.1, 0.05, 0.4, 0, r)
    for i, k in enumerate(fish): p.item(k, x-w/2+0.2+i*0.22, y+0.4+0.015*i, z, 0.36, 90, 0, r+45+15*(i % 2))
crate(p, -0.35, 0, 0.05, 0.75, 8, ('cod', 'cod', 'salmon')); crate(p, 0.45, 0, -0.05, 0.65, -14, ('salmon', 'salmon')); crate(p, 0.1, 0.36, -0.22, 0.7, 4, ('tropical_fish', 'cod', 'tropical_fish')); p.spot(0, 0, 0, 1.3, 0.9, 'loot fish', once=True)
p = Part('rod_stand', (0.9, 0.5), '釣竿架  Rod stand')
for x in (-0.75, 0.75): p.pole((x, 0, -0.25), (x, 1.05, 0), 0.07); p.pole((x, 0, 0.25), (x, 1.05, 0), 0.07)
p.box('$post[axis=x]', 0, 0.95, 0, 1.7, 0.07, 0.07); p.box('$dark', 0, 0.12, 0, 1.6, 0.08, 0.3)
for i, x in enumerate((-0.52, -0.17, 0.18, 0.53)): b = ('$post[axis=z]', 'oak_planks', '$dark', 'birch_planks')[i]; t = (2.0, 2.25, 1.85, 2.15)[i]; p.pole((x, 0.16, 0.1), (x+0.05*(i-1.5), t, -0.42-0.06*i), 0.045, b); p.box('$dark', x, 0.42, 0.05, 0.075, 0.4, 0.075, 18); p.box('iron_block', x, 0.66, 0.06, 0.1, 0.1, 0.12, 18); p.box('white_wool', x+0.05*(i-1.5), t-0.42, -0.42-0.06*i, 0.012, 0.84, 0.012); p.box(('red_wool', 'white_wool', 'red_wool', 'yellow_terracotta')[i], x+0.05*(i-1.5), t-0.87, -0.42-0.06*i, 0.08, 0.09, 0.08)
p.spot(0, 0, 0, 1.5, 1.6, 'say 四支釣竿，每支都有名字。最左邊那支叫「再一下」。 | Four rods, each with a name. The one on the left is called Just One More. // 線都理得很整齊，看得出來是個有耐心的人。 | Every line is neatly wound. This is a patient person. // 有一支沒有鉤子。旁邊寫著：「想休息的時候用。」 | One has no hook. A note says: for when I want to rest.')
p = Part('fish_tank', (0.9, 0.7), '活魚缸  Tank of live fish')
for x in (-0.6, 0.6): p.box('$dark', x, 0.2, 0, 0.18, 0.4, 0.8)
p.box('$plank', 0, 0.44, 0, 1.6, 0.09, 0.95); p.box('sand', 0, 0.53, 0, 1.36, 0.08, 0.72); p.box('light_blue_stained_glass', 0, 0.9, 0, 1.4, 0.8, 0.76)
for x in (-0.7, 0.7):
    for z in (-0.38, 0.38): p.box('$post[axis=y]', x, 0.92, z, 0.07, 0.9, 0.07)
for z in (-0.38, 0.38): p.box('$post[axis=x]', 0, 1.35, z, 1.47, 0.06, 0.07)
for x in (-0.7, 0.7): p.box('$post[axis=z]', x, 1.35, 0, 0.07, 0.06, 0.8)
for x, y, z, k, a in ((-0.36, 0.98, 0.12, 'tropical_fish', 10), (0.1, 0.8, -0.1, 'tropical_fish', 160), (0.4, 1.1, 0.1, 'pufferfish', -20), (-0.1, 1.15, -0.18, 'cod', 30)): p.item(k, x, y, z, 0.3, 0, a, -45 if a < 90 else 45)
p.box('moss_block', -0.5, 0.75, -0.22, 0.06, 0.42, 0.05, 6, 0, 8); p.box('moss_block', 0.55, 0.7, -0.15, 0.05, 0.32, 0.05, -5, 0, -8); p.box('cobblestone', 0.22, 0.61, 0.18, 0.2, 0.13, 0.17, 0, 30); p.spot(0, 0.4, 0, 1.5, 1.0, 'say 牠們排成一排看著你，像在等公車。 | They line up and look at you, as if waiting for a bus. // 你敲了敲玻璃。河豚敲了回來。 | You tap the glass. The pufferfish taps back. // 其中一條一直往左游，然後驚訝地發現牆。 | One keeps swimming left, then is surprised by the wall.')
p = Part('smoke_rack', (0.9, 0.8), '煙燻魚架  Smoking rack')
for x in (-0.7, 0.7):
    for z in (-0.5, 0.5): p.pole((x, 0, z), (x*0.8, 1.95, z*0.3), 0.075)
for y, z in ((1.05, 0.28), (1.05, -0.28), (1.5, 0.0)): p.pole((-0.78, y, z), (0.78, y, z), 0.045)
for i, x in enumerate((-0.45, -0.15, 0.15, 0.45)): p.item('cooked_salmon' if i % 2 else 'cooked_cod', x, 0.86, 0.28, 0.4, 0, 80+8*i, 45); p.item('cooked_cod' if i % 2 else 'cooked_salmon', x+0.06, 0.86, -0.28, 0.4, 0, 95-9*i, 45)
for x in (-0.3, 0.05, 0.38): p.item('cooked_salmon', x, 1.31, 0, 0.4, 0, 88, 45)
p.box('campfire[lit=true]', 0, 0.3, 0, 0.62, 0.55, 0.62, f='glow'); p.strip('$cloth', (0, 2.02, -0.02), (0, 1.55, 0.5), 1.45, 0.05); p.strip('$cloth', (0, 2.02, 0.02), (0, 1.55, -0.5), 1.45, 0.05)
p.k['smoke'] = (0, 1.7, 0); p.k['sound'] = 'block.campfire.crackle'; p.spot(0, 0, 0, 1.4, 1.5, 'loot smoked', once=True)
p = Part('buckets', (0.8, 0.5), '一排水桶  Buckets')
for i, (x, z, s2) in enumerate(((-0.5, 0.05, 1), (0.02, -0.1, 1.15), (0.5, 0.08, 0.95))):
    w = 0.38*s2
    for k in range(4): p.box('light_gray_wool' if i == 1 else '$plank', x, 0.2*s2, z, w, 0.4*s2, w*0.42, 0, k*45+i*9)
    p.box('cyan_concrete', x, 0.4*s2, z, w*0.62, 0.02, w*0.62, 0, 22+i*9); p.item(('salmon', 'tropical_fish', 'cod')[i], x+0.02, 0.44*s2, z, 0.34, 0, 40*i+20, (10, -50, 30)[i])
p.spot(0, 0, 0, 1.3, 0.8, 'say 水桶裡的魚探出頭，看了看天氣，又縮回去了。 | A fish pokes its head out, checks the weather, and goes back in. // 三桶水，兩條魚，一個不想解釋的人。 | Three buckets, two fish, and someone who will not explain.')
p = Part('trophy', (0.8, 0.5), '掛起來的大魚  The big one')
for x in (-0.75, 0.75): p.pole((x, 0, -0.3), (x*0.93, 2.35, 0), 0.09); p.pole((x, 0, 0.3), (x*0.93, 2.35, 0), 0.09)
p.box('$post[axis=x]', 0, 2.3, 0, 1.75, 0.1, 0.1); p.box('white_wool', 0, 2.12, 0, 0.03, 0.3, 0.03); p.item('salmon', 0, 1.35, 0, 1.45, 0, 12, 45); p.box('$plank', 0, 0.32, 0.12, 0.8, 0.26, 0.05, -14); p.item('gold_ingot', 0, 0.35, 0.17, 0.2, -14)
p.spot(0, 0.2, 0, 1.2, 1.9, 'say 牌子寫著：「本來更大，路上縮水了。」 | The sign says: it was bigger, it shrank on the way. // 尺只畫到牠的一半，後面用寫的：「還有很多」。 | The ruler reaches halfway. After that it just says: and lots more. // 近看，尾巴是縫上去的。 | Up close, the tail has been sewn on.')
p = Part('jetty', (1.3, 1.2), '釣魚的小平台  Fishing platform')
for x in (-0.9, 0.9):
    for z in (-0.85, 0.85): p.box('$log[axis=y]', x, 0.3, z, 0.2, 0.62 if z < 0 else 0.86, 0.2)
for i in range(6): p.box('$plank' if i % 3 else '$dark', 0, 0.4+0.006*(i % 2), -0.85+i*0.34, 2.2, 0.07, 0.31, 0, 1.5*((i*7) % 3-1))
p.box('$plank', -0.5, 0.72, -0.35, 0.5, 0.06, 0.5, 0, 20)
for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)): p.box('$post[axis=y]', -0.5+a*0.16, 0.57, -0.35+b*0.16, 0.06, 0.28, 0.06, 0, 20)
p.pole((0.15, 0.5, 0.5), (0.35, 1.5, 1.6), 0.045); p.box('white_wool', 0.35, 0.95, 1.6, 0.012, 1.1, 0.012); p.box('red_wool', 0.35, 0.38, 1.6, 0.1, 0.1, 0.1); p.box('$log[axis=y]', 0.15, 0.5, 0.45, 0.16, 0.22, 0.16); p.box('lantern', 0.9, 0.96, 0.85, 0.42, 0.42, 0.42, f='glow'); p.item('sweet_berries', 0.55, 0.47, -0.35, 0.26, 90); p.item('bread', 0.72, 0.47, -0.1, 0.3, 90, 0, 40)
p.spot(0, 0.3, 0, 1.8, 0.8, 'rest', 'say 你坐下來看著浮標。它沒有動。很好。 | You sit and watch the float. It does not move. Lovely. // 旁邊刻了很多正字，最後一格寫：「那是水草」。 | Tally marks cover the plank. The last one says: that was weed.')
p = Part('pack_frame', (0.7, 0.6), '貨郎的背架  Peddler\'s pack')
for x in (-0.42, 0.42): p.pole((x, 0, 0.32), (x, 2.0, -0.12), 0.07); p.pole((x, 0, -0.45), (x, 1.35, 0.0), 0.06)
for y in (0.35, 0.85, 1.35): p.box('$plank', 0, y, 0.28-y*0.16, 0.98, 0.05, 0.52)
p.box('barrel[facing=up]', -0.2, 0.58, 0.2, 0.4, 0.42, 0.4); p.box('$cloth', 0.24, 0.52, 0.2, 0.32, 0.3, 0.36, 0, 10); p.box('$trim', 0.2, 1.06, 0.12, 0.42, 0.38, 0.38, 0, -8); p.box('bookshelf', -0.24, 1.03, 0.12, 0.34, 0.32, 0.32, 0, 6); p.box('$cloth', 0, 1.62, 0.02, 0.82, 0.24, 0.42, 0, 0, 3); p.box('$dark', -0.25, 1.62, 0.02, 0.06, 0.26, 0.44, 0, 0, 3); p.box('$dark', 0.25, 1.62, 0.02, 0.06, 0.26, 0.44, 0, 0, 3)
p.strip('$trim', (0, 2.12, -0.35), (0, 1.9, 0.62), 1.15, 0.04); p.box('lantern[hanging=true]', 0.55, 1.72, 0.35, 0.4, 0.4, 0.4, f='glow'); p.item('iron_shovel', -0.56, 1.0, 0.1, 0.55, 0, 90, 135); p.item('spyglass', 0.54, 0.95, 0.3, 0.4, 0, 90, 20); p.item('bell', -0.5, 1.72, 0.4, 0.28)
p.spot(0, 0, 0.05, 1.1, 2.0, 'say 這個背架比主人還高。 | The pack is taller than its owner. // 每樣東西都用繩子綁著，繩子也用繩子綁著。 | Everything is tied down with rope. So is the rope. // 最底層有個格子寫著「不賣」，裡面是一顆石頭。 | The bottom shelf says NOT FOR SALE. It holds one pebble.')
p = Part('swap_rug', (1.2, 0.9), '以物易物的地毯  Swap rug')
p.box('$cloth', 0, 0.03, 0, 2.2, 0.04, 1.5, 0, 4); p.box('$trim', 0, 0.035, 0, 1.9, 0.045, 1.2, 0, 4); p.box('$cloth', 0, 0.04, 0, 1.6, 0.045, 0.9, 0, 4)
for i, (k, x, z) in enumerate((('clock', -0.65, 0.3), ('goat_horn', -0.25, 0.32), ('music_disc_cat', 0.2, 0.3), ('fishing_rod', 0.65, 0.2), ('nautilus_shell', -0.1, -0.1), ('leather_boots', 0.4, -0.2))): p.item(k, x, 0.08, z, 0.38, 90, 0, i*37)
p.box('potted_poppy', -0.62, 0.3, -0.25, 0.5, 0.5, 0.5); p.box('$plank', 0.95, 0.16, -0.45, 0.4, 0.3, 0.3, 0, -20); p.box('candle[candles=2,lit=true]', 0.95, 0.55, -0.45, 0.5, 0.5, 0.5, f='glow')
p.spot(0, 0, 0, 1.8, 0.5, 'say 一隻左腳的靴子。右腳的在別人那裡，他們還在談。 | One left boot. Someone else has the right one. Talks continue. // 每樣東西旁邊都有一張紙條，寫著上一個主人是誰。 | Each thing has a note naming its last owner. // 地毯本身也可以換，但要先把上面的東西換完。 | The rug is up for trade too, once everything on it is gone.')
p = Part('sample_chest', (1.0, 0.7), '商團的樣品箱  Caravan sample chest')
p.box('$dark', 0, 0.27, 0, 1.3, 0.5, 0.75); p.box('gold_block', 0, 0.27, 0.385, 0.16, 0.2, 0.03)
for x in (-0.5, 0.5): p.box('gold_block', x, 0.27, 0, 0.07, 0.52, 0.78)
p.box('$dark', 0, 0.86, -0.42, 1.3, 0.75, 0.1, -14); p.box('red_wool', 0, 0.86, -0.36, 1.18, 0.62, 0.04, -14); p.box('red_wool', 0, 0.53, 0.02, 1.18, 0.05, 0.62)
for i, (k, x, z) in enumerate((('amethyst_shard', -0.42, 0.1), ('music_disc_otherside', -0.14, -0.05), ('goat_horn', 0.16, 0.12), ('ender_eye', 0.44, -0.02))): p.item(k, x, 0.66, z, 0.32, -25, 0, i*11-15)
for i, k in enumerate(('red_wool', 'yellow_terracotta', 'red_wool')): p.box(k, -0.35+i*0.35, 1.28, -0.52, 0.3, 0.12, 0.03, -14, 0, 4*(i-1))
p.box('lantern', 0.95, 0.24, 0.3, 0.5, 0.5, 0.5, f='glow'); p.spot(0, 0, 0, 1.4, 1.1, 'say 每一格都有編號，還有一格寫著「貨在路上」。 | Every slot is numbered. One says: on its way. // 箱蓋裡面刻著一隻羊駝。牠看起來很滿意。 | A llama is carved inside the lid. It looks pleased.')

# ───────────── 地獄 ─────────────
def soulfire(p, x=0, z=0, w=0.8, b='soul_campfire'): p.box(b+'[lit=true]', x, w*0.45, z, w, w*0.9, w, f='glow')
p = Part('ash_shelter', (1.7, 1.5), '玄武岩柱和遮灰布  Ash shelter')
for x, z, h in ((-1.45, -1.1, 2.3), (1.45, -1.15, 2.05), (-1.35, 1.0, 1.55), (1.4, 0.95, 1.7)): p.box('basalt[axis=y]', x, h/2, z, 0.34, h, 0.34, 0, x*17); p.box('polished_blackstone', x, 0.1, z, 0.55, 0.2, 0.5, 0, z*21)
for i, x in enumerate((-1.16, -0.39, 0.39, 1.16)): p.strip('$trim' if i == 1 else '$cloth', (x, 2.24-0.07*i, -1.4), (x, 1.62+0.04*i, 1.3), 0.79, 0.05)
p.strip('$cloth', (-1.62, 2.2, -0.9), (-1.7, 0.5, -0.7), 0.7, 0.04, roll=90)
p.box('$plank', -0.35, 0.12, -0.35, 0.95, 0.12, 1.8); bedroll(p, -0.35, -0.35); p.p.pop(); p.box('$trim', -0.35, 0.27, -1.0, 0.6, 0.12, 0.34); p.box('barrel[facing=up]', 0.85, 0.3, -0.8, 0.55, 0.6, 0.55, 0, 14); p.box('soul_lantern[hanging=true]', 0.5, 1.45, 0.2, 0.55, 0.55, 0.55, f='glow')
p.spot(-0.35, 0.1, -0.35, 1.1, 0.6, 'rest')
p = Part('nether_fire', (1.1, 1.0), '藍色的火堆  Soul campfire'); soulfire(p, w=0.95)
for i in range(7): a = i*0.9; p.box('$stone2' if i % 2 else 'basalt', math.cos(a)*0.72, 0.1, math.sin(a)*0.72, 0.3, 0.2+0.04*(i % 3), 0.26, 0, i*37)
p.box('$log[axis=x]', 0.1, 0.18, 1.0, 1.2, 0.36, 0.36, 0, 5); p.k['smoke'] = (0, 1.0, 0); p.k['sound'] = 'block.campfire.crackle'; p.spot(0, 0, 0, 1.2, 0.9, 'rest')
p = Part('soul_lamp', (0.4, 0.4), '靈魂燈柱  Soul lantern post')
p.box('polished_blackstone', 0, 0.12, 0, 0.55, 0.24, 0.55, 0, 12); p.box('basalt[axis=y]', 0, 1.0, 0, 0.17, 1.7, 0.17, 0, 12); p.pole((0, 1.75, 0), (0.55, 1.86, 0.1), 0.08, 'basalt[axis=z]'); p.box('soul_lantern[hanging=true]', 0.46, 1.52, 0.08, 0.6, 0.6, 0.6, f='glow')
p = Part('broken_portal', (1.7, 0.7), '修到一半的傳送門  A portal half mended', tall=5)
for x, y in ((-1.5, 0.35), (-1.5, 1.05), (-1.5, 1.75), (-1.5, 2.45), (1.5, 0.35), (1.5, 1.05), (-0.75, 0.2), (0, 0.17), (0.75, 0.2), (-0.8, 3.0)): p.box('crying_obsidian' if (x, y) in ((-1.5, 1.75), (1.5, 0.35)) else 'obsidian', x, y, 0, 0.76, 0.72 if y > 0.3 else 0.4, 0.72, 0, (y*13) % 5-2)
p.box('obsidian', 1.62, 1.72, 0.04, 0.66, 0.6, 0.62, 0, 14, 11); p.box('purple_stained_glass', -0.75, 1.25, 0, 0.74, 1.75, 0.06, f='glow'); p.box('purple_stained_glass', -0.1, 0.85, 0, 0.6, 0.95, 0.06, f='glow'); p.box('purple_stained_glass', 0.35, 0.6, 0, 0.36, 0.5, 0.05, 0, 0, 12, f='glow')
p.pole((0.75, 0, 0.55), (0.62, 2.7, 0.3), 0.08); p.pole((1.25, 0, 0.6), (1.12, 2.7, 0.33), 0.08)
for i in range(6): p.box('$plank', 0.97-i*0.022, 0.4+i*0.42, 0.55-i*0.04, 0.52, 0.06, 0.08)
p.item('flint_and_steel', 0.2, 0.42, 0.4, 0.36, 80, 0, 30); p.box('obsidian', -0.4, 0.2, 0.55, 0.36, 0.34, 0.34, 0, 33); p.k['sound'] = 'block.portal.ambient'
p.spot(-0.5, 0.2, 0, 1.4, 2.2, 'say 紫色的光閃了一下，又縮回去。它還在考慮。 | The purple light flickers and draws back. It is thinking about it. // 門裡傳來雞叫。只有雞。 | A chicken clucks from inside. Only a chicken. // 差兩塊。永遠都是差兩塊。 | Two blocks short. It is always two blocks short.')
p = Part('cool_bar', (1.3, 0.9), '賣冰的吧檯  Ice bar')
for x in (-1.0, 0, 1.0): p.box('$plank', x, 0.45, 0.2, 0.96, 0.86, 0.5)
p.box('$dark', 0, 0.92, 0.24, 3.05*0.95, 0.09, 0.68); p.box('$dark', 0, 0.12, 0.47, 2.9, 0.1, 0.03)
for x in (-1.3, 1.3): p.pole((x, 0, -0.45), (x, 2.15, -0.45), 0.09)
for i in range(5): p.strip('light_blue_terracotta' if i % 2 else 'white_wool', (-1.16+i*0.58, 2.2, -0.75), (-1.16+i*0.58, 1.9, 0.7), 0.575, 0.05); p.box('light_blue_terracotta' if i % 2 else 'white_wool', -1.16+i*0.58, 1.8, 0.7, 0.57, 0.2, 0.04, 8)
p.box('blue_ice', -0.95, 1.13, 0.2, 0.36, 0.34, 0.36, 0, 18); p.box('packed_ice', -0.58, 1.09, 0.3, 0.26, 0.26, 0.26, 0, -20); p.box('packed_ice', -0.9, 1.38, 0.18, 0.22, 0.2, 0.22, 8, 40)
for x, k, r in ((0.0, 'honey_bottle', 0), (0.35, 'potion', 20), (0.7, 'milk_bucket', -15), (1.05, 'potion', 5)): p.item(k, x, 1.17, 0.25, 0.42, 0, r)
p.box('snow_block', 0.55, 0.14, 0.8, 0.5, 0.26, 0.4, 0, 25, 6); p.spot(0, 0.5, 0.2, 2.4, 1.0, 'say 一口下去，連影子都涼了。 | One sip and even your shadow cools down. // 冰塊在滴水，滴到一半就變成蒸氣，很努力。 | The ice drips. The drops turn to steam halfway down. They try.', 'effect fire_resistance 180', 'sound entity.generic.drink')
p = Part('fungus_crates', (0.8, 0.6), '一箱一箱的蕈菇  Crates of fungus')
for x, y, z, r, k in ((-0.4, 0, 0.05, 8, 'crimson_fungus'), (0.42, 0, -0.02, -12, 'warped_fungus'), (0.05, 0.36, -0.15, 5, 'crimson_fungus')):
    p.box('$plank', x, y+0.17, z, 0.7, 0.34, 0.55, 0, r); p.box('$dark', x, y+0.27, z, 0.73, 0.06, 0.58, 0, r); p.box('nether_wart_block' if 'crimson' in k else 'warped_wart_block', x, y+0.34, z, 0.6, 0.06, 0.45, 0, r)
    for i in range(3): p.item(k, x-0.19+i*0.19, y+0.5, z+0.06*(i % 2), 0.32, 0, r+i*50, 0)
p.spot(0, 0, 0, 1.4, 1.0, 'loot fungus', once=True)
p = Part('soul_graves', (1.3, 0.8), '靈魂砂上的墓碑  Graves in the soul sand')
for x, h, r, t in ((-0.85, 0.9, 6, -5), (0.05, 1.1, -4, 3), (0.9, 0.75, 9, 7)): p.box('polished_blackstone_bricks', x, h/2, -0.3, 0.52, h, 0.16, 0, r, t); p.box('polished_blackstone', x, h, -0.3, 0.38, 0.16, 0.17, 0, r, t); p.box('soul_soil', x, 0.08, 0.25, 0.6, 0.18, 0.9, 0, r)
p.item('wither_rose', 0.05, 0.36, 0.35, 0.46, 0, 30); p.box('candle[candles=3,lit=true]', -0.45, 0.25, -0.1, 0.5, 0.5, 0.5, f='glow'); p.item('golden_helmet', 0.95, 0.82, -0.28, 0.34, 0, 9, 8); p.box('soul_lantern', 0.5, 0.25, 0.3, 0.5, 0.5, 0.5, f='glow')
p.spot(0, 0, 0, 2.2, 1.2, 'say 碑上寫著：「他說那是黑曜石。」 | The stone reads: he said it was obsidian. // 碑上寫著：「在地獄睡了一覺。」 | The stone reads: he went to bed in the Nether. // 碑上寫著：「他只是想看看岩漿有多深。」 | The stone reads: he wondered how deep the lava was. // 最右邊那塊還沒刻名字。你退後了一步。 | The one on the right has no name yet. You step back.')
p = Part('gold_stall', (1.5, 1.0), '豬布林的金子攤  Piglin gold stall', tall=4)
for x in (-1.35, 1.35): p.pole((x, 0, -0.6), (x*0.96, 2.6, -0.5), 0.13, 'crimson_stem[axis=z]'); p.pole((x, 0, 0.75), (x, 2.0, 0.7), 0.1, 'crimson_stem[axis=z]')
for i in range(5): p.strip('$cloth' if i % 2 else 'nether_wart_block', (-1.16+i*0.58, 2.55, -0.75), (-1.16+i*0.58, 1.98+0.06*(i % 2), 0.95), 0.6, 0.06)
p.box('polished_blackstone_bricks', 0, 0.36, 0.2, 2.5, 0.72, 0.65); p.box('gilded_blackstone', -0.7, 0.36, 0.53, 0.5, 0.5, 0.03); p.box('gilded_blackstone', 0.65, 0.36, 0.53, 0.5, 0.5, 0.03); p.box('polished_blackstone', 0, 0.76, 0.2, 2.65, 0.1, 0.8)
p.box('gold_block', -0.9, 0.94, 0.15, 0.26, 0.26, 0.26, 0, 20); p.box('gold_block', -0.62, 0.9, 0.28, 0.18, 0.18, 0.18, 0, -15)
for i, k in enumerate(('gold_ingot', 'golden_sword', 'golden_boots', 'ender_pearl', 'golden_carrot')): p.item(k, -0.3+i*0.32, 0.85, 0.25, 0.36, 90, 0, i*41)
p.item('golden_axe', -0.6, 1.75, -0.5, 0.6, 0, 0, 100); p.item('golden_sword', 0.5, 1.75, -0.5, 0.6, 0, 0, -45); p.box('lantern[hanging=true]', 0, 2.0, 0.1, 0.5, 0.5, 0.5, f='glow')
p.spot(0, 0.3, 0.35, 2.2, 0.8, 'say 你伸手摸了摸金塊。攤子後面傳來一聲很長的「哼」。 | You touch the gold. From behind the stall comes a very long snort. // 價錢用爪子刻在石頭上，全都是「很多」。 | Prices are clawed into the stone. They all say: a lot.')
p = Part('gold_pile', (0.7, 0.6), '一堆金子  Heap of gold')
for x, y, z, w, r in ((-0.25, 0.14, 0, 0.3, 15), (0.22, 0.12, 0.1, 0.26, -25), (0, 0.13, -0.25, 0.28, 40), (0.02, 0.34, -0.03, 0.22, 10)): p.box('gold_block', x, y, z, w, w*0.9, w, 0, r)
p.box('raw_gold_block', -0.45, 0.1, 0.25, 0.22, 0.2, 0.2, 0, 33); p.item('gold_ingot', 0.45, 0.04, 0.32, 0.34, 90, 0, 20); p.item('gold_nugget', -0.1, 0.03, 0.42, 0.28, 90); p.item('golden_helmet', 0.05, 0.52, -0.02, 0.34, 0, 25, 12); p.spot(0, 0, 0, 1.1, 0.7, 'steal')
p = Part('gold_block_stash', (0.5, 0.45), '藏起來的金子  Hidden gold')
p.box('$stone2', -0.3, 0.16, -0.22, 0.42, 0.34, 0.36, 0, 20); p.box('$stone2', 0.3, 0.12, -0.2, 0.36, 0.26, 0.34, 0, -15); p.box('gold_block', 0.02, 0.13, 0.05, 0.27, 0.24, 0.25, 0, 12); p.box('gold_block', 0.06, 0.32, 0.02, 0.19, 0.16, 0.18, 0, 38); p.item('gold_ingot', -0.25, 0.04, 0.25, 0.3, 90, 0, 20); p.item('gold_nugget', 0.32, 0.03, 0.24, 0.24, 90); p.strip('$cloth', (-0.42, 0.36, -0.1), (0.3, 0.42, -0.12), 0.4, 0.04)
p.spot(0, 0, 0, 0.9, 0.6, 'say 金子旁邊壓著一張紙：「不是我的」。 | A note under the gold: not mine. // 你一伸手，後面就有人清喉嚨。 | You reach out, and someone behind you clears their throat.')
p = Part('pelt_rack', (1.2, 0.5), '晾豬布獸皮的架子  Hoglin hide rack')
for x in (-1.05, 1.05): p.pole((x, 0, -0.25), (x*0.97, 1.75, 0), 0.1, 'crimson_stem[axis=z]'); p.pole((x, 0, 0.25), (x*0.97, 1.75, 0), 0.1, 'crimson_stem[axis=z]')
p.box('crimson_stem[axis=x]', 0, 1.7, 0, 2.4, 0.1, 0.1); p.box('brown_terracotta', -0.42, 1.12, 0, 0.95, 1.05, 0.06, 0, 0, 2); p.box('brown_wool', -0.42, 1.2, 0.04, 0.34, 0.95, 0.04, 0, 0, 2); p.box('brown_terracotta', -0.85, 0.72, 0, 0.22, 0.42, 0.06, 0, 0, 16); p.box('brown_terracotta', 0.0, 0.72, 0, 0.22, 0.42, 0.06, 0, 0, -16)
for i, x in enumerate((0.35, 0.62, 0.88)): p.item('cooked_porkchop' if i % 2 else 'porkchop', x, 1.42, 0, 0.42, 0, 80+i*12, 45); p.box('white_wool', x, 1.62, 0, 0.02, 0.14, 0.02)
p.box('bone_block[axis=x]', 0.55, 0.12, 0.35, 0.6, 0.12, 0.12, 0, 25); p.spot(0, 0.2, 0, 1.8, 1.5, 'loot hunt', once=True)
p = Part('toll_gate', (1.9, 0.7), '收過路費的柵門  Toll gate')
for x in (-1.6, 1.6): p.box('polished_blackstone_bricks', x, 0.65, 0, 0.6, 1.3, 0.6); p.box('gilded_blackstone', x, 1.38, 0, 0.72, 0.2, 0.72); soulfire(p, x, 0, 0.5, 'campfire'); p.p.pop(); p.box('lantern', x, 1.76, 0, 0.6, 0.6, 0.6, f='glow')
p.strip('$trim', (-1.35, 0.95, 0.1), (0.35, 1.12, 0.1), 0.14, 0.14); p.strip('red_wool', (0.35, 1.12, 0.1), (1.3, 1.2, 0.1), 0.14, 0.14); p.box('red_wool', -0.65, 1.02, 0.1, 0.4, 0.15, 0.15, 0, 0, 6)
p.box('$plank', 0.25, 0.55, 0.22, 0.85, 0.5, 0.06, -6); p.item('gold_ingot', 0.05, 0.55, 0.28, 0.3, -6); p.item('gold_ingot', 0.42, 0.55, 0.28, 0.3, -6); p.box('barrel[facing=up]', -0.7, 0.3, 0.35, 0.5, 0.6, 0.5, 0, 12); p.item('gold_nugget', -0.7, 0.62, 0.35, 0.3, 90)
p.spot(0, 0.2, 0.1, 2.0, 1.1, 'say 牌子畫著兩塊金子，和一個躺平的人。選一個。 | The sign shows two gold bars and a person lying flat. Pick one. // 柵門只擋住路的正中間。旁邊完全走得過去。 | The gate only blocks the middle of the road. You could simply walk around.')
p = Part('magma_tub', (1.5, 1.5), '岩漿溫泉  Magma hot spring')
for i in range(12): a = i*math.pi/6; p.box('$stone' if i % 3 else 'basalt', math.cos(a)*1.25, 0.22, math.sin(a)*1.25, 0.55, 0.4+0.08*(i % 3), 0.5, 0, -math.degrees(a)+90+(i % 3)*7)
disc(p, 'orange_concrete', 0.3, 2.1, 0.08, 'glow')
for x, z, w in ((0.3, 0.25, 0.4), (-0.45, 0.1, 0.32), (0.05, -0.5, 0.36)): p.box('yellow_concrete', x, 0.345, z, w, 0.02, w*0.6, 0, x*90, f='glow')
p.box('white_wool', 1.25, 0.52, -0.1, 0.36, 0.07, 0.4, 0, 12); p.box('$cloth', 1.25, 0.58, -0.1, 0.3, 0.06, 0.34, 0, 20); p.box('$plank', -1.2, 0.5, 0.5, 0.42, 0.05, 0.36, 0, 40); p.item('honey_bottle', -1.2, 0.68, 0.5, 0.34)
p.k['smoke'] = (0, 0.6, 0); p.k['sound'] = 'block.lava.pop'; p.spot(0, 0, 0, 2.4, 0.8, 'say 你伸了一根手指進去。你現在很暖和。 | You dip a finger in. You are very warm now.', 'effect fire_resistance 120', 'sound block.lava.extinguish')
p = Part('piglin_bank', (1.3, 0.9), '豬布林銀行櫃檯  Piglin bank counter', tall=4)
p.box('polished_blackstone_bricks', 0, 0.45, 0, 2.4, 0.9, 0.6); p.box('polished_blackstone', 0, 0.94, 0.05, 2.55, 0.1, 0.8); p.box('gold_block', 0, 0.45, 0.31, 0.5, 0.5, 0.03, 0, 0, 45)
for i in range(7): p.box('gold_block', -1.05+i*0.35, 1.5, 0.05, 0.05, 1.05, 0.05)
p.box('$plank', 0, 2.05, 0.05, 2.55, 0.14, 0.2); p.box('gilded_blackstone', 0, 2.32, 0.05, 1.3, 0.42, 0.14); p.item('gold_ingot', 0, 2.32, 0.14, 0.36)
for i in range(3): p.box('gold_block', 0.75, 1.03+i*0.09, 0.3, 0.3-0.05*i, 0.08, 0.2, 0, i*12)
p.item('writable_book', -0.6, 1.02, 0.28, 0.38, 90, 0, 15); p.item('feather', -0.35, 1.12, 0.28, 0.3, 0, 0, 20); p.spot(0, 0.3, 0.1, 2.2, 1.6, 'say 帳本只有兩欄：「我的」和「快要是我的」。 | The ledger has two columns: mine, and soon to be mine. // 櫃檯寫著：「存款永久有效。提款請找別家。」 | The counter reads: deposits last for ever. For withdrawals, try elsewhere.')
p = Part('catwalk', (1.0, 1.7), '走秀的伸展台  Fashion runway')
p.box('polished_blackstone', 0, 0.12, 0, 1.3, 0.24, 3.2); p.box('red_wool', 0, 0.25, 0, 0.85, 0.03, 3.2)
for z in (-1.4, -0.5, 0.4, 1.3):
    for x in (-0.6, 0.6): p.box('candle[candles=2,lit=true]' if z != 0.4 else 'candle[candles=3,lit=true]', x, 0.46, z, 0.45, 0.45, 0.45, f='glow')
for x in (-0.75, 0.75): p.box('$post[axis=y]', x, 1.2, -1.65, 0.12, 2.4, 0.12)
p.box('$cloth', 0, 1.25, -1.68, 1.45, 2.1, 0.05); p.box('gold_block', 0, 2.42, -1.65, 1.7, 0.12, 0.16)

# ───────────── 終界 ─────────────
p = Part('end_shelter', (1.6, 1.5), '星空下的半圓帳  Open dome under the stars')
R = 1.55
for k in range(5):
    a = math.radians(-100+k*50)
    for j in range(3):
        u, v = math.radians(j*29), math.radians((j+1)*29); q = lambda t: (math.sin(a)*R*math.cos(t), 0.05+R*1.25*math.sin(t), -math.cos(a)*R*math.cos(t))
        p.strip('$trim' if (k+j) % 3 == 0 else '$cloth', q(u), q(v), (1.32, 1.05, 0.62)[j], 0.05, roll=0)
p.box('end_rod[facing=down]', 0, 1.65, 0, 0.6, 0.6, 0.6, f='glow'); p.box('$cloth', 0, 0.07, -0.1, 0.8, 0.12, 1.7, 0, 6); p.box('$trim', -0.07, 0.17, -0.75, 0.62, 0.12, 0.34, 0, 6); p.item('compass', 0.65, 0.05, 0.15, 0.34, 90, 0, 30); p.spot(0, 0, -0.1, 1.2, 0.6, 'rest', 'effect slow_falling 45')
p = Part('end_lamp', (0.4, 0.4), '終界燭燈  End rod lamp')
p.box('$stone', 0, 0.14, 0, 0.6, 0.28, 0.6, 0, 20); p.box('purpur_pillar[axis=y]', 0, 0.75, 0, 0.26, 1.0, 0.26, 0, 20); p.box('$stone2', 0, 1.28, 0, 0.42, 0.1, 0.42, 0, 20)
for x, z, h in ((-0.12, 0.06, 0.62), (0.12, 0.08, 0.5), (0.0, -0.12, 0.8)): p.box('end_rod[facing=up]', x, 1.33+h/2, z, h, h, h, f='glow')
p = Part('telescope', (0.9, 0.8), '看龍的望遠鏡  Dragon-watching telescope')
for a in (30, 150, 270): r = math.radians(a); p.pole((math.cos(r)*0.65, 0, math.sin(r)*0.65), (0, 1.25, 0), 0.08)
p.box('gold_block', 0, 1.27, 0, 0.2, 0.2, 0.2); p.strip('$dark', (0, 1.12, -0.6), (0, 1.62, 0.35), 0.2, 0.2); p.strip('copper_block', (0, 1.62, 0.35), (0, 1.88, 0.85), 0.27, 0.27); p.strip('light_blue_stained_glass', (0, 1.88, 0.85), (0, 1.9, 0.89), 0.22, 0.22); p.strip('copper_block', (0, 1.03, -0.78), (0, 1.12, -0.6), 0.13, 0.13)
p.box('$plank', 0.75, 0.28, -0.3, 0.45, 0.5, 0.4, 0, 20); p.item('filled_map', 0.75, 0.55, -0.3, 0.42, 90, 0, 20); p.item('ink_sac', 0.6, 0.57, -0.12, 0.2, 90)
p.spot(0, 0.3, 0, 1.3, 1.7, 'say 你看到一個黑點繞著柱子飛。它也停下來看你。 | You see a dark speck circling the pillars. It stops to look at you too. // 鏡片上有指紋，很長的指紋。 | There are fingerprints on the lens. Very long ones. // 什麼都沒有。再看一次，還是什麼都沒有，但是比較近了。 | Nothing. You look again. Still nothing, only closer.')
p = Part('wing_rack', (1.2, 0.7), '鞘翅維修架  Wing repair rack')
for x in (-0.95, 0.95): p.box('$post[axis=y]', x, 0.95, -0.2, 0.13, 1.9, 0.13); p.box('$plank', x, 0.06, 0, 0.18, 0.12, 0.8)
p.box('$post[axis=x]', 0, 1.82, -0.2, 2.1, 0.1, 0.1); p.item('elytra', -0.45, 1.25, -0.1, 0.95, -6); p.item('elytra', 0.48, 1.2, -0.1, 0.85, -6, 0, 8); p.box('$plank', 0, 0.55, 0.2, 1.7, 0.08, 0.5); p.item('phantom_membrane', -0.55, 0.61, 0.2, 0.34, 90, 0, 20); p.item('shears', -0.1, 0.61, 0.22, 0.36, 90, 0, -30); p.item('string', 0.3, 0.61, 0.15, 0.3, 90); p.item('firework_rocket', 0.65, 0.72, 0.2, 0.4, 0, 20, 10); p.spot(0, 0.1, 0.05, 1.8, 1.7, 'mend')
p = Part('chorus_planter', (0.8, 0.8), '種在盆裡的歌萊枝  Potted chorus')
p.box('$plank', 0, 0.22, 0, 1.1, 0.44, 1.1); p.box('$dark', 0, 0.38, 0, 1.16, 0.08, 1.16); p.box('end_stone', 0, 0.44, 0, 0.98, 0.06, 0.98)
for a, b, t in (((0, 0.45, 0), (0, 1.25, 0), 0.24), ((0, 1.1, 0), (0.42, 1.3, 0.05), 0.18), ((0.42, 1.24, 0.05), (0.46, 1.8, 0.05), 0.17), ((0, 1.2, 0), (-0.3, 1.55, -0.12), 0.18), ((-0.3, 1.5, -0.12), (-0.32, 2.0, -0.12), 0.16)): p.pole(a, b, t, 'purpur_block')
for x, y, z, w in ((0.46, 1.92, 0.05, 0.32), (-0.32, 2.1, -0.12, 0.3), (0, 1.36, 0.02, 0.26)): p.box('magenta_terracotta', x, y, z, w, w*0.8, w, 0, 20); p.box('white_wool', x, y+w*0.4, z, w*0.5, 0.05, w*0.5, 0, 20)
p.item('chorus_fruit', 0.35, 0.5, 0.35, 0.3, 80, 0, 25); p.spot(0, 0.2, 0, 1.1, 1.6, 'loot chorus', once=True)
def plinth(p, x, z, b, r=0, sz=0.46): p.box('$stone', x, 0.32, z, 0.5, 0.64, 0.5, 0, r); p.box('$stone2', x, 0.67, z, 0.6, 0.08, 0.6, 0, r); p.box(b, x, 0.72+sz/2, z, sz, sz, sz, 0, r+12)
p = Part('block_museum', (1.6, 0.9), '方塊博物館  Museum of blocks')
for x, z, b, r in ((-1.15, 0, 'grass_block[snowy=false]', 8), (-0.38, -0.3, 'pumpkin', -6), (0.4, -0.3, 'melon', 10), (1.15, 0, 'mossy_cobblestone', -9)): plinth(p, x, z, b, r)
for x in (-1.5, -0.75, 0, 0.75, 1.5): p.box('gold_block', x, 0.35, 0.68, 0.06, 0.7, 0.06)
for i in range(4): p.strip('red_wool', (-1.5+i*0.75, 0.64, 0.68), (-1.125+i*0.75, 0.5, 0.68), 0.04, 0.05); p.strip('red_wool', (-1.125+i*0.75, 0.5, 0.68), (-0.75+i*0.75, 0.64, 0.68), 0.04, 0.05)
p.spot(0, 0, 0, 2.6, 1.3, 'say 標籤：「綠色的地。會長頭髮。」 | Label: green ground. Grows hair. // 標籤：「橘色的頭。不會說話。很有禮貌。」 | Label: orange head. Does not talk. Very polite. // 標籤：「在某人的房子裡找到的。他當時在睡覺。」 | Label: found in somebody\'s house. He was asleep at the time.')
p = Part('grass_patch', (1.3, 1.2), '一小塊草地  A small patch of grass')
for x, z, w, d, r in ((0, 0, 2.0, 1.6, 0), (0.25, 0.1, 1.5, 2.2, 0), (-0.6, -0.5, 1.0, 1.0, 20)): p.box('grass_block[snowy=false]', x, 0.03+0.01*r/20, z, w, 0.2, d, 0, r)
for b, x, z in (('poppy', 0.5, 0.4), ('dandelion', -0.5, 0.45), ('cornflower', 0.1, -0.5), ('oxeye_daisy', -0.7, -0.35), ('poppy', 0.75, -0.3)): p.box(b, x, 0.45, z, 0.65, 0.65, 0.65, 0, x*80)
p.box('oak_log[axis=y]', -0.05, 0.4, 0.05, 0.16, 0.56, 0.16); p.box('oak_leaves', -0.05, 0.86, 0.05, 0.62, 0.5, 0.6, 0, 15); p.box('oak_leaves', 0.0, 1.16, 0.02, 0.36, 0.26, 0.36, 0, 40)
p.spot(0, 0, 0, 1.9, 1.2, 'say 聞起來像家。 | It smells like home. // 有人每天幫它澆水。這裡沒有水，不知道他是怎麼辦到的。 | Someone waters it every day. There is no water here. Nobody knows how. // 草地中間插著一塊小牌子：「請用看的。不要看我。」 | A tiny sign in the grass: look with your eyes. Not at me.')
p = Part('block_heap', (1.0, 0.8), '撿來的方塊堆  Heap of borrowed blocks')
for b, x, y, z, w, r in (('grass_block[snowy=false]', -0.55, 0.26, 0.1, 0.52, 14), ('sand', 0.1, 0.25, 0.15, 0.5, -9), ('tnt', 0.65, 0.24, -0.05, 0.48, 22), ('clay', -0.25, 0.24, -0.4, 0.48, 33), ('melon', 0.32, 0.23, -0.45, 0.46, -28), ('pumpkin', -0.35, 0.74, 0.02, 0.46, -12), ('podzol[snowy=false]', 0.25, 0.7, -0.05, 0.44, 25), ('red_mushroom', 0.25, 1.16, -0.05, 0.6, 10)): p.box(b, x, y, z, w, w, w, 0, r)
p.spot(0, 0, 0, 1.6, 1.2, 'say 有一塊是你家的。你不敢肯定，但是你知道。 | One of these is from your house. You cannot prove it, but you know. // TNT 上面貼著紙條：「紅色的。喜歡。」 | A note on the TNT: red. I like it.')
p = Part('back_tea', (1.4, 1.2), '背對背的茶會  Back-to-back tea party')
disc(p, '$plank', 0.62, 1.3, 0.08); p.box('$dark', 0, 0.3, 0, 0.24, 0.6, 0.24); disc(p, '$trim', 0.67, 0.8, 0.03)
for x, z, r in ((-1.1, 0, 90), (1.1, 0, -90), (0, -1.0, 0)): p.box('$cloth', x, 0.2, z, 0.5, 0.4, 0.5, 0, r)
p.item('potion', -0.3, 0.86, 0.15, 0.36, 0, 30); p.item('chorus_fruit', 0.25, 0.72, 0.2, 0.32, 90); p.item('popped_chorus_fruit', 0.1, 0.72, -0.25, 0.32, 90, 0, 40); p.box('candle[candles=3,lit=true]', 0, 0.93, 0, 0.5, 0.5, 0.5, f='glow'); p.box('carved_pumpkin[facing=south]', 0.36, 0.86, -0.12, 0.3, 0.3, 0.3, 0, 25)
p.spot(0, 0.2, 0, 1.3, 1.0, 'say 桌上有四個杯子，沒有人看過對面是誰。 | Four cups on the table. Nobody has ever seen who sits across. // 南瓜是給客人戴的。很貼心。 | The pumpkin is for guests to wear. How thoughtful.', 'loot tea', once=True)
p = Part('umbrella_stand', (1.2, 0.8), '雨傘攤  Umbrella stand')
for x, z, h, c, r in ((-0.8, 0, 1.7, 'purple_terracotta', 0), (0.05, -0.25, 2.1, 'cyan_terracotta', 22), (0.85, 0.05, 1.55, 'magenta_terracotta', 10)):
    p.box('$dark', x, h/2, z, 0.05, h, 0.05)
    for j in range(6): t = math.radians(r+j*60); p.strip(c if j % 2 else 'white_terracotta', (x+math.sin(t)*0.03, h+0.16, z+math.cos(t)*0.03), (x+math.sin(t)*0.5, h-0.1, z+math.cos(t)*0.5), 0.54, 0.04)
    p.box('$dark', x, h+0.22, z, 0.06, 0.14, 0.06)
p.box('$plank', 0, 0.2, 0.45, 1.7, 0.4, 0.35); p.box('blue_wool', -0.5, 0.48, 0.45, 0.16, 0.18, 0.7, 0, 12); p.box('red_wool', 0.4, 0.48, 0.45, 0.16, 0.18, 0.7, 0, -20)
p.spot(0, 0, 0.1, 2.0, 1.6, 'say 這裡從來不下雨。生意卻很好。 | It never rains here. Business is excellent. // 牌子寫：「水會痛。雨傘不會。」 | The sign reads: water hurts. Umbrellas do not.')
p = Part('void_pier', (1.3, 1.5), '伸向虛空的小碼頭  Pier over nothing')
for i in range(7): p.box('$plank' if i % 3 else '$dark', 0, 0.2+0.005*(i % 2), -1.2+i*0.38, 1.5, 0.08, 0.34, 0, 1.4*((i*5) % 3-1))
for x in (-0.68, 0.68):
    for z in (-1.0, 1.15): p.box('purpur_pillar[axis=y]', x, 0.36, z, 0.17, 0.72, 0.17)
p.strip('$trim', (0.68, 0.62, -1.0), (0.68, 0.62, 1.15), 0.05, 0.05); p.box('$stone2', -0.25, 0.42, 0.2, 0.42, 0.36, 0.42, 0, 15); p.pole((-0.05, 0.5, 0.7), (0.12, 1.55, 1.75), 0.045, '$dark'); p.box('white_wool', 0.12, 0.8, 1.75, 0.012, 1.5, 0.012); p.box('ender_pearl' if False else 'purple_terracotta', 0.12, 0.08, 1.75, 0.1, 0.1, 0.1)
p.box('end_rod[facing=up]', -0.68, 1.05, 1.15, 0.7, 0.7, 0.7, f='glow'); p.box('barrel[facing=up]', 0.42, 0.42, -0.7, 0.4, 0.4, 0.4, 0, 20); p.spot(0, 0.2, 0.2, 1.4, 0.9, 'fish')

# ───────────── 路邊的小東西：敲一下或右鍵就掉東西 ─────────────
import random as _r
def bit(id, note, w=0.9, h=0.7, chip=1, loot=None, snd='', foot=0.42, *more, view=0.55):
    """一件小東西。chip 是要敲幾下，loot 是 loot.yml 的獎品，more 是敲完接著做的事"""
    q = Part(id, (foot, foot), note, view=view); q.spot(0, 0, 0, w, h, f'chip {chip} {loot or "bit_"+id}'+(f' {snd}' if snd else ''), *more); return q
def shoe(q, c, sole='black_terracotta', x=0, z=0, y=0, ry=0, tall=.24, f=''):
    r = math.radians(ry); P = lambda a, b: (x+a*math.cos(r)+b*math.sin(r), z-a*math.sin(r)+b*math.cos(r))
    a, b = P(0, 0); q.box(sole, a, y+.03, b, .24, .06, .54, 0, ry); q.box(c, a, y+.13, b, .22, .16, .5, 0, ry, 0, f)
    a, b = P(0, -.14); q.box(c, a, y+.2+tall/2, b, .22, tall, .22, 0, ry, 0, f); a, b = P(0, -.14); q.box(sole, a, y+.2+tall, b, .16, .03, .16, 0, ry)
    a, b = P(0, .1); q.box('white_wool', a, y+.215, b, .16, .02, .05, 0, ry); a, b = P(0, .02); q.box('white_wool', a, y+.225, b, .16, .02, .05, 0, ry)
def heap(q, blocks, n_, r, s, y=0, seed=1, flat=.6):
    """一小堆：越裡面越高，大小和角度都不一樣"""
    g = _r.Random(seed)
    for i in range(n_):
        a = i*2.4+g.random(); d = r*math.sqrt(i/n_); k = s*(1.15-.5*i/n_)*g.uniform(.85, 1.15)
        q.box(blocks[i % len(blocks)], math.cos(a)*d, y+k*flat*.45+(r-d)*.18, math.sin(a)*d, k, k*flat, k, g.uniform(-14, 14), g.uniform(0, 90), g.uniform(-14, 14))
def ringed(q, block, n_, r, s, y, seed=2, h=None):
    g = _r.Random(seed)
    for i in range(n_): a = i/n_*2*math.pi+g.uniform(-.2, .2); k = s*g.uniform(.8, 1.2); q.box(block if isinstance(block, str) else block[i % len(block)], math.cos(a)*r, y, math.sin(a)*r, k, (h or k), k, 0, g.uniform(0, 90))
def plant(q, b, x, z, s, ry=0, y=0, f=''): q.box(b, x, y+s/2-.01, z, s, s, s, 0, ry, 0, f)

WD = 'block.wood.hit'; ST = 'block.stone.break'; WO = 'block.wool.break'; GR = 'block.grass.break'; BO = 'block.bone_block.break'
# 鞋
for id, c, note in (('lone_shoe', 'brown_terracotta', '一隻鞋  One shoe'), ('lone_boot', 'red_terracotta', '一隻靴子  One boot')):
    p = bit(id, note, .8, .7, 2, 'bit_shoe', WO); shoe(p, c, tall=.24 if id == 'lone_shoe' else .42, ry=-20); p.strip('white_wool', (.12, .2, .28), (.34, .02, .4), .03, .02)
p = bit('stuck_boot', '拔不出來的靴子  A boot stuck in the mud', .8, .8, 3, 'bit_mud', 'block.mud.break')
disc(p, 'mud', .03, .95, .07); p.box('green_terracotta', .02, .36, 0, .26, .68, .28, 14, 25, 8); p.box('black_terracotta', .06, .7, .08, .2, .03, .22, 14, 25, 8); p.box('green_terracotta', .07, .62, .06, .3, .07, .32, 14, 25, 8); p.box('mud', -.3, .07, .22, .2, .1, .18, 0, 30); p.box('mud', .34, .06, -.2, .16, .08, .2, 0, 10)
p = bit('hot_shoe', '還在冒煙的鞋  A smoking shoe', .8, .7, 2, None, WO); shoe(p, 'black_terracotta', 'magma_block', tall=.2, ry=-20); p.box('magma_block', .02, .04, .3, .3, .05, .14, 0, -20, 0, 'glow'); p.k['smoke'] = (0, .5, 0)
p = bit('far_shoe', '走最遠的鞋  The shoe that went furthest', .8, .7, 2, None, WO); shoe(p, 'purple_terracotta', 'obsidian', tall=.24, ry=25); p.box('end_rod[facing=up]', .02, .5, -.12, .4, .4, .4, 0, 0, 18, 'glow')
p = bit('sock_line', '另一隻鞋  The other shoe', 1.1, .9, 2, 'bit_shoe', WO); shoe(p, 'brown_terracotta', x=-.2, ry=-10); shoe(p, 'red_terracotta', x=.24, ry=12, tall=.42); p.box('$trim', 0, .72, -.22, .62, .34, .04, -8); p.pole((0, 0, -.26), (0, .75, -.24), .06); p.box('black_terracotta', -.1, .76, -.19, .28, .03, .02, -8); p.box('black_terracotta', -.04, .67, -.18, .4, .03, .02, -8)
# 人掉的
p = bit('lost_pouch', '掉在路上的布包  A dropped bundle', .8, .7, 1, None, WO); p.box('$cloth', 0, .2, 0, .5, .38, .46, 0, 20); p.box('$cloth', 0, .42, 0, .3, .12, .28, 0, 20); p.box('$trim', 0, .49, 0, .2, .05, .2, 0, 20); p.box('$cloth', .12, .56, .02, .22, .06, .1, 0, 30, 28); p.box('$cloth', -.12, .56, .0, .22, .06, .1, 0, -10, -28); p.pole((-.5, .06, .34), (.52, .1, .3), .05)
p = bit('blown_hat', '被風吹走的草帽  A straw hat the wind took', .9, .5, 1, None, GR); disc(p, 'hay_block', .05, .86, .05); p.box('hay_block', 0, .17, 0, .42, .22, .42, 0, 22); p.box('$cloth', 0, .11, 0, .45, .07, .45, 0, 22); p.box('poppy', .24, .24, .1, .34, .34, .34, 0, 0, -24)
p = bit('kite', '卡住的風箏  A kite that came down', 1.1, .8, 1, None, WO, .55); p.box('$cloth', 0, .34, 0, .62, .62, .03, -52, 0, 45); p.box('$trim', 0, .36, .012, .3, .3, .035, -52, 0, 45); p.strip('$dark', (0, .06, .36), (0, .64, -.34), .04, .04); [p.box('$trim' if i % 2 else '$cloth', .1+.08*math.sin(i*1.7), .03, .5+i*.16, .14, .03, .07, 0, 30*i) for i in range(4)]
p = bit('cold_fire', '熄掉的營火  A cold campfire', 1.0, .5, 2, None, WD, .5); p.box('campfire[lit=false]', 0, .32, 0, .66, .66, .66, 0, 20); ringed(p, ['cobblestone', '$stone'], 7, .46, .2, .07); p.box('bowl' if False else '$plank', .3, .3, .05, .2, .08, .2, 0, 15); p.box('coal_block', -.08, .12, .1, .16, .08, .14, 0, 40)
p = bit('straw_dummy', '練習用的稻草人靶  A practice dummy', .9, 1.7, 3, None, GR); p.pole((0, 0, 0), (0, 1.5, 0), .12); p.box('hay_block[axis=y]', 0, .95, .02, .52, .62, .34); p.pole((-.55, 1.12, 0), (.55, 1.12, 0), .09); p.box('hay_block', 0, 1.46, 0, .34, .34, .32, 0, 0, 8); p.box('calcite', 0, .98, .195, .32, .32, .02); p.box('red_terracotta', 0, .98, .205, .14, .14, .02); p.item('arrow', .08, 1.04, .4, .55, 0, 90, 45, ''); p.box('black_terracotta', -.07, 1.5, .165, .05, .05, .01); p.box('black_terracotta', .08, 1.5, .165, .05, .05, .01)
p = bit('axe_stump', '插著斧頭的樹樁  A stump with an axe in it', 1.0, 1.1, 2, None, WD, .46); p.box('$log[axis=y]', 0, .22, 0, .72, .46, .72, 0, 15); p.box('$log[axis=y]', .3, .09, .26, .3, .2, .3, 0, 40); p.box('$log[axis=y]', -.34, .08, .16, .26, .18, .3, 0, 10); p.item('iron_axe', .02, .74, 0, .85, 0, 20, 195); p.box('$plank', .4, .04, -.3, .14, .05, .26, 0, 50); p.box('$plank', -.3, .03, .48, .12, .05, .2, 0, 110)
p = bit('old_lantern', '放太久的南瓜燈  A jack-o\'-lantern left too long', .8, .7, 2, None, 'block.wood.break'); p.box('jack_o_lantern[facing=south]', 0, .27, 0, .56, .52, .56, 6, 12, 6, 'glow'); p.box('green_terracotta', .02, .57, 0, .08, .12, .08, 0, 20, 14); p.box('orange_terracotta', .34, .05, .2, .2, .08, .16, 0, 35); plant(p, 'brown_mushroom', -.34, .16, .4)
p = bit('dont_press', '寫著不要按的按鈕  A button marked DO NOT', .8, 1.0, 1, None, 'block.lever.click'); p.box('polished_andesite', 0, .3, 0, .46, .6, .46); p.box('smooth_stone', 0, .62, 0, .54, .06, .54); p.box('red_terracotta', 0, .7, .06, .24, .11, .24, 0, 0, 0, 'glow'); p.box('$trim', 0, .36, .24, .4, .26, .02); p.box('red_terracotta', 0, .36, .252, .3, .05, .02, 0, 0, 40); p.box('red_terracotta', 0, .36, .254, .3, .05, .02, 0, 0, -40)
p = bit('talking_rock', '會說話的石頭  A rock with opinions', 1.0, .8, 3, None, ST, .46); p.box('stone', 0, .28, 0, .8, .6, .66, 0, 8, 5); p.box('andesite', .26, .1, -.12, .6, .24, .54, 0, 30); p.box('white_wool', -.11, .4, .355, .15, .15, .03, 0, 8); p.box('white_wool', .205, .4, .311, .15, .15, .03, 0, 8); p.box('black_terracotta', -.1, .39, .372, .07, .08, .03, 0, 8); p.box('black_terracotta', .215, .39, .328, .07, .08, .03, 0, 8); p.box('black_terracotta', .047, .2, .34, .24, .04, .03, 0, 8, -6); p.box('moss_block', 0, .6, -.04, .5, .07, .42, 0, 20, 5)
p = bit('tooth', '很大的一顆牙  A very large tooth', .8, 1.0, 2, None, BO); p.box('bone_block', 0, .62, 0, .58, .44, .5, 0, 15, 8); p.box('calcite', -.17, .24, 0, .2, .46, .36, 0, 15, 12); p.box('calcite', .16, .24, 0, .2, .46, .36, 0, 15, -4); p.box('smooth_quartz', -.12, .87, .1, .2, .1, .2, 0, 15, 8); p.box('smooth_quartz', .14, .9, -.06, .2, .1, .2, 0, 15, 8); p.box('brown_terracotta', .2, .72, .25, .12, .12, .03, 0, 15, 8)
# 森林
p = bit('rotten_log', '倒下的枯木  A fallen log', 1.5, .7, 3, None, WD, .5); p.p = []; p.foot = (.78, .34)
p.box('$log[axis=x]', 0, .22, 0, 1.5, .42, .42, 8, 4); p.box('$dark', -.76, .23, .05, .02, .3, .3, 8, 4); p.box('$dark', .76, .23, -.05, .02, .3, .3, 8, 4); p.box('moss_block', -.2, .44, 0, .7, .05, .36, 8, 4); p.pole((.3, .36, .05), (.46, .72, .18), .1, '$log[axis=z]'); plant(p, 'brown_mushroom', .12, .28, .42, 0, .02); plant(p, 'red_mushroom', -.52, .3, .36, 30, 0); p.box('brown_terracotta', .34, .26, .24, .2, .05, .12, 0, 4); p.box('brown_terracotta', .2, .36, .22, .15, .04, .1, 0, 4)
p = bit('shroom_ring', '蘑菇圈  A ring of mushrooms', 1.2, .5, 2, None, 'block.fungus.break', .5); [plant(p, 'red_mushroom' if i % 3 == 0 else 'brown_mushroom', math.cos(i*.9)*.5, math.sin(i*.9)*.5, .34+.07*(i % 3), i*30) for i in range(7)]; p.box('moss_block', 0, .02, 0, .5, .05, .46, 0, 30)
def nest(q, y=0, egg='calcite'):
    for i in range(8): a = i*math.pi/4; q.box('$plank' if i % 3 == 0 else '$log[axis=z]', math.cos(a)*.27, y+.1+.02*(i % 2), math.sin(a)*.27, .13, .15, .3, 8, -math.degrees(a), 12*(i % 2))
    q.box('hay_block', 0, y+.06, 0, .46, .08, .46, 0, 20); q.box(egg, -.07, y+.16, .04, .12, .15, .12, 14, 0, 8); q.box(egg, .09, y+.15, .06, .12, .15, .12, 10, 30, -14); q.box(egg, .02, y+.16, -.1, .12, .15, .12, 0, 10, 0)
p = bit('fallen_nest', '掉下來的鳥巢  A nest that fell', .9, .5, 1, None, GR); nest(p); p.item('feather', .44, .04, .2, .3, 90, 30, 0); p.pole((-.5, .05, .1), (-.2, .1, .42), .05, '$log[axis=z]')
p = bit('squirrel_stash', '誰藏的零食  Somebody\'s snack stash', .9, .5, 2, None, GR); disc(p, '$soil', .04, .8, .09); [p.box('brown_terracotta', math.cos(i*2.1)*.17, .13+.03*(i % 2), math.sin(i*2.1)*.17, .13, .15, .13, 0, i*30, 12) for i in range(5)]; [p.box('$dark', math.cos(i*2.1)*.17, .21+.03*(i % 2), math.sin(i*2.1)*.17, .15, .05, .15, 0, i*30, 12) for i in range(5)]; p.item('sweet_berries', .3, .13, .22, .28, 80, 20, 0); p.item('cookie', -.3, .11, .16, .26, 80, -30, 0)
p = bit('drop_hive', '掉下來的蜂巢  A fallen beehive', .9, .8, 2, None, 'block.beehive.shear'); p.box('bee_nest[facing=south,honey_level=5]', 0, .3, 0, .62, .6, .62, 0, 18, 12); p.box('honeycomb_block', .42, .07, .2, .24, .12, .2, 0, 40); p.box('honey_block', .2, .03, .42, .42, .05, .26, 0, 20); p.pole((-.1, .62, 0), (-.3, .8, -.05), .09, '$log[axis=z]')
p = bit('bouquet', '沒送出去的花  Flowers nobody was given', .9, .6, 1, None, GR); p.box('$trim', 0, .1, .08, .28, .14, .5, 10, 24); p.box('$cloth', 0, .13, -.02, .32, .1, .08, 10, 24); [plant(p, b, x, z, .42, r_, .08) for b, x, z, r_ in (('poppy', -.2, -.26, 0), ('oxeye_daisy', -.06, -.34, 30), ('cornflower', -.28, -.12, 60), ('dandelion', -.02, -.2, 15), ('allium', -.16, -.4, 45))]; p.box('calcite', .22, .2, .26, .2, .02, .14, 20, 10)
p = bit('petal_pile', '花瓣堆  A drift of petals', 1.0, .5, 1, None, 'block.cherry_leaves.break'); heap(p, ['pink_terracotta', 'cherry_leaves', 'pink_wool', 'cherry_leaves'], 9, .42, .4, 0, 4, .45); p.pole((-.3, .12, .3), (.36, .36, .06), .05, 'cherry_log[axis=z]'); p.box('pink_petals[flower_amount=4,facing=north]', .1, .25, .36, .5, .5, .5); p.box('pink_petals[flower_amount=3,facing=east]', -.42, .25, -.1, .5, .5, .5)
p = bit('split_melon', '摔破的西瓜  A melon that fell', 1.0, .5, 1, None, 'block.wood.break'); p.box('melon', -.2, .13, 0, .52, .28, .52, 0, 14); p.box('red_terracotta', -.2, .275, 0, .44, .03, .44, 0, 14); [p.box('black_terracotta', -.2+x, .29, z, .04, .02, .05, 0, 14) for x, z in ((-.12, .1), (.1, .12), (0, -.02), (-.1, -.13), (.13, -.1))]; p.box('melon', .34, .12, .16, .2, .24, .46, 0, -30, -30); p.box('red_terracotta', .26, .19, .11, .14, .14, .4, 0, -30, -30); p.box('red_terracotta', .16, .02, .44, .16, .04, .12, 0, 30)
p = bit('cocoa_heap', '一堆可可果  A heap of cocoa pods', .9, .5, 1, None, 'block.wood.break'); [p.box('brown_terracotta' if i % 3 else 'orange_terracotta', math.cos(i*1.3)*.24, .1+.13*(i > 4), math.sin(i*1.3)*.24, .18, .18, .3, 0, i*47, 6) for i in range(7)]; p.box('jungle_leaves', .26, .04, .28, .4, .05, .3, 0, 25); p.box('jungle_leaves', -.34, .04, -.14, .36, .05, .28, 0, 70)
p = bit('vine_mask', '藤蔓蓋住的石臉  A stone face under the vines', .9, 1.0, 3, None, ST); p.box('mossy_cobblestone', 0, .44, 0, .66, .88, .3, -8); p.box('mossy_stone_bricks', 0, .9, -.04, .74, .14, .34, -8); p.box('black_terracotta', -.16, .56, .15, .15, .1, .04, -8); p.box('black_terracotta', .16, .56, .15, .15, .1, .04, -8); p.box('cobblestone', 0, .44, .19, .12, .24, .1, -8); p.box('black_terracotta', 0, .2, .2, .36, .1, .04, -8); p.box('gold_block', 0, .72, .14, .14, .09, .05, -8); p.box('vine[south=true]', .24, .72, -.04, .28, .5, .5, -8); p.box('vine[south=true]', -.29, .3, -.04, .18, .5, .5, -8); p.box('moss_block', -.2, .96, -.02, .34, .05, .3, -8)
p = bit('bamboo_bits', '啃剩的竹子  Chewed bamboo', .9, .4, 1, None, 'block.bamboo.break'); [p.box('bamboo_block[axis=z]', math.sin(i*2)*.2, .06+.08*(i > 2), math.cos(i*3)*.14, .1, .1, .66-.08*i, 0, i*52, 0) for i in range(5)]; p.box('jungle_leaves', .3, .03, .26, .3, .04, .12, 0, 30); p.box('jungle_leaves', -.3, .03, -.2, .3, .04, .12, 0, 80)
# 水邊
p = bit('shell_heap', '沖上來的貝殼  Washed-up shells', .9, .4, 1, None, 'block.bone_block.hit')
def shell(q, x, z, s, c, ry, y=0):
    for i, (w, k) in enumerate(((1, .32), (.8, .28), (.52, .24))): q.box(c if i % 2 == 0 else 'calcite', x, y+s*(.12+.13*i), z-s*.1*i, s*w, s*.16, s*k*2.4, -16, ry)
shell(p, -.18, .1, .46, 'pink_terracotta', 20); shell(p, .24, .2, .34, 'orange_terracotta', -30); shell(p, .1, -.24, .3, 'light_gray_terracotta', 60); p.item('nautilus_shell', -.32, .1, -.22, .32, 62, 20, 0); p.box('sand', 0, .02, 0, .8, .05, .7, 0, 20)
p = bit('sand_castle', '沙堡  A sandcastle', 1.0, .9, 3, None, 'block.sand.break', .5); p.box('sand', 0, .1, 0, .9, .2, .9, 0, 10)
for x, z in ((-.32, -.3), (.32, -.32), (-.34, .3), (.32, .32)): p.box('smooth_sandstone', x, .34, z, .24, .32, .24, 0, 10); p.box('cut_sandstone', x, .52, z, .28, .06, .28, 0, 10)
p.box('smooth_sandstone', 0, .42, 0, .36, .5, .36, 0, 10); p.box('chiseled_sandstone', 0, .7, 0, .4, .08, .4, 0, 10); p.box('brown_terracotta', 0, .28, .47, .16, .2, .02, 0, 10); p.pole((0, .7, 0), (0, 1.04, 0), .03, '$plank'); p.box('red_terracotta', .1, .96, 0, .18, .11, .02)
p = bit('driftwood', '漂流木  Driftwood', 1.3, .6, 2, None, WD, .4); p.foot = (.66, .32); p.strip('stripped_pale_oak_log[axis=z]', (-.7, .12, .1), (.66, .2, -.1), .24, .22); p.strip('stripped_birch_log[axis=z]', (.1, .2, 0), (.4, .6, .22), .11, .11); p.strip('stripped_pale_oak_log[axis=z]', (-.4, .2, .06), (-.62, .5, -.16), .1, .1); p.box('green_terracotta', -.05, .28, .04, .3, .05, .28, 0, 6, 4); p.strip('green_terracotta', (-.05, .28, .16), (.02, .03, .3), .1, .03); shell(p, .42, .34, .22, 'pink_terracotta', 30)
p = Part('beach_bottle', (.35, .35), '沖上岸的瓶子  A bottle on the shore', view=.55); p.box('light_blue_stained_glass', 0, .14, 0, .24, .24, .44, -8, 35); p.box('light_blue_stained_glass', .2, .17, .28, .11, .11, .2, -8, 35); p.box('$plank', .27, .19, .38, .09, .09, .09, -8, 35); p.box('calcite', 0, .15, 0, .1, .1, .32, -8, 35); p.box('$soil', -.1, .02, -.06, .5, .06, .44, 0, 20); p.spot(0, 0, 0, .8, .5, 'chip 1 bit_beach_bottle block.glass.break', 'letter bottle')
p = bit('gold_pan', '有人忘了的淘金盤  A forgotten gold pan', .9, .4, 2, None, 'block.gravel.break'); disc(p, 'iron_block', .08, .72, .08); disc(p, 'gravel', .125, .56, .05); [p.box('gold_block', x, .16, z, .06, .04, .06, 0, 20) for x, z in ((.08, .1), (-.12, .05), (.02, -.14))]; p.pole((.42, .04, -.4), (.5, .5, .3), .05); p.box('gravel', -.42, .05, .28, .22, .1, .2, 0, 30)
p = bit('witch_bottles', '亂丟的藥瓶  Bottles somebody dumped', .9, .5, 1, None, 'block.glass.break')
for x, z, c, l in ((-.2, .1, 'lime_stained_glass', 0), (.16, .2, 'purple_stained_glass', 1), (.06, -.2, 'light_blue_stained_glass', 0)):
    if l: p.box(c, x, .1, z, .2, .2, .22, 0, 40); p.box(c, x+.13, .1, z+.15, .09, .09, .14, 0, 40); p.box('$plank', x+.19, .1, z+.22, .07, .07, .06, 0, 40)
    else: p.box(c, x, .13, z, .22, .24, .22, 0, 15); p.box(c, x, .3, z, .09, .12, .09, 0, 15); p.box('$plank', x, .38, z, .07, .06, .07, 0, 15)
p.box('mud', 0, .01, 0, .8, .04, .7, 0, 25); p.box('lime_terracotta', .32, .03, .4, .24, .03, .16, 0, 40)
p = bit('firefly_jar', '忘了帶走的蟲罐  A jar left glowing', .7, .7, 1, None, 'block.glass.break'); p.box('glass', 0, .23, 0, .4, .44, .4, 0, 20); p.box('$plank', 0, .48, 0, .3, .08, .3, 0, 20); p.box('moss_block', 0, .06, 0, .3, .08, .3, 0, 20); [p.box('ochre_froglight', x, y, z, .045, .045, .045, 0, 0, 0, 'glow') for x, y, z in ((-.08, .2, .06), (.07, .32, -.05), (.1, .18, .09), (-.05, .36, -.08))]; p.strip('$dark', (-.2, .46, 0), (0, .66, 0), .03, .03); p.strip('$dark', (0, .66, 0), (.2, .46, 0), .03, .03)
# 乾熱
p = bit('steer_skull', '牛頭骨  A sun-bleached skull', 1.1, .7, 2, None, BO, .45); p.box('bone_block', 0, .32, -.08, .4, .36, .34, 24, 0, 6); p.box('calcite', 0, .18, .2, .24, .22, .36, 24, 0, 6); p.box('black_terracotta', -.12, .34, .1, .1, .1, .03, 24, 0, 6); p.box('black_terracotta', .13, .36, .1, .1, .1, .03, 24, 0, 6)
for s in (-1, 1): p.strip('smooth_sandstone', (s*.18, .44, -.1), (s*.46, .5, -.06), .11, .11); p.strip('calcite', (s*.44, .48, -.06), (s*.58, .76, .04), .08, .08)
p = bit('buried_jar', '半埋的陶罐  A half-buried jar', .9, .7, 2, None, 'block.decorated_pot.shatter'); p.box('terracotta', 0, .18, 0, .56, .44, .56, 14, 20, 16); p.box('orange_terracotta', .05, .32, .03, .58, .08, .58, 14, 20, 16); p.box('terracotta', .1, .46, .07, .34, .14, .34, 14, 20, 16); p.box('black_terracotta', .13, .535, .09, .22, .02, .22, 14, 20, 16); p.box('$soil', -.2, .06, -.1, .7, .16, .66, 0, 30); p.box('terracotta', .42, .05, .3, .16, .05, .2, 0, 50, 10)
p = bit('tumbleweed', '風滾草  A tumbleweed', .9, .8, 1, None, 'block.azalea.break')
for i in range(9): p.box('dead_bush' if i % 3 == 0 else '$log[axis=z]', 0, .38, 0, *((.75, .75, .75) if i % 3 == 0 else (.035, .035, .74)), i*41, i*67, i*23)
p = bit('termite_hill', '白蟻丘  A termite mound', 1.0, 1.4, 3, None, 'block.packed_mud.break', .45); [p.box(b, x, h/2-.02, z, w, h, w, 0, r_) for b, x, z, w, h, r_ in (('packed_mud', 0, 0, .56, 1.25, 10), ('orange_terracotta', .24, .1, .36, .84, 40), ('packed_mud', -.24, .12, .34, .66, 65), ('terracotta', .02, -.26, .36, .92, 25), ('orange_terracotta', -.02, .34, .32, .36, 20))]; p.box('black_terracotta', .02, .3, .285, .1, .1, .02, 0, 10); p.box('black_terracotta', -.1, .7, .28, .08, .08, .02, 0, 10)
# 冷的
p = bit('small_snowman', '融了一半的小雪人  A half-melted snowman', .8, .9, 3, None, 'block.snow.break'); p.box('snow_block', 0, .04, 0, .8, .1, .74, 0, 20); p.box('snow_block', 0, .28, 0, .5, .42, .5, 0, 15, 4); p.box('snow_block', .05, .62, 0, .34, .32, .34, 0, 25, 10); p.box('orange_terracotta', .15, .6, .24, .06, .06, .18, 12, 25, 10); p.box('black_terracotta', .035, .67, .196, .06, .06, .03, 0, 25, 10); p.box('black_terracotta', .19, .7, .128, .06, .06, .03, 0, 25, 10); p.strip('$dark', (-.22, .34, 0), (-.5, .52, .06), .04, .04); p.strip('$dark', (.24, .32, 0), (.46, .1, .1), .04, .04); p.box('$cloth', .02, .47, 0, .4, .07, .4, 0, 20, 6)
p = bit('ice_fish', '凍在冰裡的魚  A fish in a block of ice', .9, .7, 3, None, 'block.glass.break'); p.item('cod', 0, .32, 0, .5, 0, 20, 10); p.box('ice', 0, .3, 0, .68, .6, .44, 0, 20, 4); p.box('packed_ice', .34, .1, .22, .24, .2, .22, 0, 40, 10); p.box('snow_block', -.1, .03, .1, .9, .07, .7, 0, 15)
p = bit('frozen_mitten', '凍硬的手套  A frozen mitten', .7, .5, 1, None, WO); p.box('red_wool', 0, .2, 0, .26, .36, .13, -20, 20, 6); p.box('red_wool', .18, .2, 0, .1, .18, .11, -20, 20, -30); p.box('white_wool', -.02, .04, .06, .3, .1, .17, -20, 20, 6); p.box('snow_block', 0, .02, 0, .5, .05, .46, 0, 40); p.box('ice', -.08, .38, -.08, .1, .08, .1, 10, 30, 10)
# 山
p = bit('stone_stack', '疊起來的石頭  Stacked stones', .8, 1.0, 3, None, ST); y = 0
for i, (b, w, h) in enumerate((('$stone', .62, .22), ('andesite', .5, .18), ('cobblestone', .42, .2), ('diorite', .32, .14), ('$stone', .22, .15), ('andesite', .13, .1))): p.box(b, .03*(-1)**i, y+h/2, .02*(i % 3-1), w, h, w*.8, 0, i*37, 3*(-1)**i); y += h-.005
p = bit('stuck_horn', '卡在石縫裡的羊角  A horn stuck in the rocks', .9, .7, 2, None, BO); p.box('cobblestone', -.24, .18, 0, .4, .38, .5, 0, 20, 10); p.box('stone', .28, .15, -.04, .36, .3, .46, 0, -14, -8); p.strip('bone_block', (.02, .1, 0), (.06, .5, .04), .17, .17); p.strip('calcite', (.05, .46, .04), (.24, .7, .1), .13, .13); p.strip('light_gray_terracotta', (.22, .68, .1), (.42, .68, .16), .08, .08); p.item('white_dye' if False else 'string', -.1, .4, .2, .28, 20, 10, 0)
p = bit('crystal_bud', '石頭裡長出來的紫水晶  Amethyst in the rock', .9, .8, 2, None, 'block.amethyst_cluster.break'); p.box('stone', 0, .13, 0, .7, .3, .6, 0, 20, 4); p.box('calcite', .06, .24, .04, .44, .14, .4, 0, 40, 4); [p.box('amethyst_block', x, y, z, w, h, w, rx, 30, rz, 'glow') for x, y, z, w, h, rx, rz in ((0, .5, 0, .12, .46, 0, 4), (.15, .42, .06, .1, .32, 10, -26), (-.15, .42, .05, .1, .32, 8, 24), (.03, .4, .16, .09, .26, 28, 0))]
# 蒼白之園、蘑菇島
p = bit('resin_lump', '流出來的樹脂  A lump of resin', .8, .6, 2, None, 'block.resin.break'); p.box('stripped_pale_oak_log[axis=y]', 0, .22, -.06, .44, .46, .4, 0, 12, 6); p.box('resin_block', .06, .24, .14, .28, .36, .16, 0, 12, 10); p.box('resin_block', .12, .06, .26, .34, .12, .24, 0, 30); p.box('resin_block', -.12, .44, .02, .2, .1, .26, 0, 12, 6); p.box('pale_moss_block', -.26, .06, .14, .34, .1, .34, 0, 20)
p = bit('shroom_stool', '蘑菇凳  Mushroom stools', 1.1, .8, 2, None, 'block.fungus.break', .5)
for x, z, s, b in ((-.2, 0, 1, 'red_mushroom_block'), (.32, .2, .66, 'brown_mushroom_block'), (.2, -.32, .5, 'red_mushroom_block')): p.box('mushroom_stem', x, .2*s, z, .2*s, .42*s, .2*s, 0, 20); p.box(b, x, .48*s, z, .56*s, .2*s, .56*s, 0, 20); p.box(b, x, .61*s, z, .38*s, .1*s, .38*s, 0, 20)
# 地獄
p = bit('skull_heap', '一小堆骨頭  A little pile of bones', 1.0, .6, 2, None, BO, .45); heap(p, ['soul_soil', 'soul_sand'], 3, .3, .5, -.08, 3, .4); [p.strip('bone_block', (math.cos(i*1.4)*.42, .1+.04*(i % 2), math.sin(i*1.4)*.42), (-math.cos(i*1.4+.7)*.26, .2, -math.sin(i*1.4+.7)*.26), .08, .08) for i in range(4)]; p.box('bone_block', .04, .36, .04, .3, .28, .3, 8, 18, 6); p.box('black_terracotta', .005, .36, .216, .09, .09, .03, 8, 18, 6); p.box('black_terracotta', .165, .375, .166, .09, .09, .03, 8, 18, 6)
p = bit('gold_crock', '塞在角落的金罐  A crock of gold bits', .8, .7, 2, None, 'block.decorated_pot.shatter'); p.box('black_terracotta', 0, .22, 0, .52, .44, .52, 0, 20); p.box('polished_blackstone', 0, .45, 0, .58, .07, .58, 0, 20); p.box('gold_block', 0, .47, 0, .4, .08, .4, 0, 20); p.item('gold_nugget', .1, .54, .06, .26, 70, 0, 0); p.item('gold_ingot', -.1, .56, 0, .3, 50, 40, 0); p.item('gold_nugget', .4, .03, .3, .24, 90, 30, 0)
for id, a, note in (('crimson_clump', 'crimson', '一叢紅蕈  Crimson clump'), ('warped_clump', 'warped', '一叢藍蕈  Warped clump')):
    p = bit(id, note, 1.0, .8, 2, None, 'block.fungus.break', .45); [plant(p, a+'_fungus', x, z, s, r_) for x, z, s, r_ in ((-.16, .06, .8, 10), (.26, .16, .55, 40), (.1, -.28, .5, 70))]; plant(p, a+'_roots', .1, .1, .7, 20); p.box(a+'_wart_block' if a == 'warped' else 'nether_wart_block', -.3, .1, -.2, .3, .24, .3, 0, 30); p.box('shroomlight', -.28, .26, -.18, .14, .12, .14, 0, 30, 0, 'glow')
p = bit('soul_jar', '裝著嘆息的罐子  A jar with a sigh in it', .7, .8, 1, None, 'block.glass.break'); p.box('light_blue_stained_glass', 0, .24, 0, .38, .46, .38, 0, 20); p.box('polished_blackstone', 0, .5, 0, .28, .08, .28, 0, 20); p.box('soul_sand', 0, .08, 0, .28, .12, .28, 0, 20); p.box('sea_lantern', 0, .3, 0, .1, .16, .1, 0, 45, 0, 'glow'); p.box('$dark', 0, .57, 0, .1, .08, .1)
p = bit('lava_bubble', '凝住的岩漿泡  A bubble of lava, set', .9, .7, 3, None, 'block.basalt.break', .45); p.box('basalt', 0, .24, 0, .66, .5, .62, 0, 15, 4); p.box('smooth_basalt', .06, .3, .02, .52, .5, .74, 0, 50); p.box('magma_block', 0, .52, .02, .34, .1, .34, 0, 30, 0, 'glow'); p.box('magma_block', .2, .24, .28, .12, .3, .06, 0, 20, 14, 'glow'); p.box('blackstone', -.34, .08, .2, .3, .18, .3, 0, 40)
p = bit('quartz_lump', '一簇石英  A cluster of quartz', .9, .7, 2, None, 'block.nether_ore.break'); p.box('netherrack', 0, .13, 0, .7, .3, .62, 0, 20); [p.box('quartz_block', x, y, z, w, h, w, rx, 25, rz) for x, y, z, w, h, rx, rz in ((0, .42, 0, .16, .42, 0, 6), (.18, .34, .06, .13, .3, 12, -30), (-.17, .34, .02, .13, .32, 4, 28), (.02, .32, .2, .11, .24, 34, 0))]
p = bit('wart_pot', '有人種的地獄疙瘩  Somebody\'s nether wart', .8, .8, 2, None, 'block.nether_wart.break'); p.box('polished_blackstone', 0, .18, 0, .54, .36, .54, 0, 15); p.box('soul_sand', 0, .37, 0, .44, .04, .44, 0, 15); p.box('nether_wart[age=3]', 0, .6, 0, .46, .46, .46, 0, 15); p.box('$trim', .36, .3, .2, .2, .14, .02, 0, 20); p.pole((.36, 0, .19), (.36, .3, .19), .04)
p = bit('portal_shard', '一塊門的碎片  A shard of a portal', .8, 1.0, 3, None, ST); p.box('obsidian', -.06, .4, 0, .3, .82, .3, 0, 20, 10); p.box('crying_obsidian', .2, .18, .06, .32, .38, .3, 0, 40, -14); p.box('purple_stained_glass', .12, .56, .02, .28, .34, .05, 0, 20, 10, 'glow'); p.box('obsidian', -.34, .08, .26, .2, .16, .2, 0, 60)
# 終界
p = bit('chorus_stub', '折斷的歌萊枝  A snapped chorus branch', .9, .9, 2, None, 'block.chorus_flower.death'); p.box('purple_terracotta', 0, .24, 0, .24, .5, .24, 0, 15, 5); p.box('purple_terracotta', .2, .42, 0, .3, .18, .18, 0, 15, 20); p.box('magenta_terracotta', -.04, .56, 0, .32, .28, .32, 0, 15, 5); p.box('calcite', -.05, .71, 0, .16, .05, .16, 0, 15, 5); p.item('chorus_fruit', .36, .12, .22, .32, 40, 20, 0)
p = bit('empty_box', '空的盒子，大概  An empty box, probably', .9, .9, 3, None, 'block.shulker_box.close', .45); p.box('purple_terracotta', 0, .16, 0, .7, .32, .7, 0, 12); p.box('magenta_terracotta', .05, .48, -.02, .74, .34, .74, 0, 12, 10); p.box('black_terracotta', 0, .325, 0, .6, .04, .6, 0, 12); p.box('yellow_terracotta', .12, .36, .3, .05, .05, .06, 0, 12, 0, 'glow'); p.box('yellow_terracotta', -.06, .345, .33, .05, .05, .06, 0, 12, 0, 'glow')
p = bit('bent_rod', '歪掉的終界燭  A crooked end rod', .8, 1.0, 1, None, 'block.glass.break'); p.box('purpur_block', 0, .1, 0, .44, .2, .44, 0, 25); p.box('end_rod[facing=up]', .08, .56, 0, .9, .9, .9, 0, 0, -20, 'glow'); p.box('end_stone_bricks', -.3, .06, .22, .2, .12, .2, 0, 40)
p = bit('moved_block', '牠搬到一半的東西  Something they were moving', .9, .9, 2, None, GR, .45); p.box('grass_block', 0, .3, 0, .6, .6, .6, 0, 14, 3); plant(p, 'poppy', .06, .02, .56, 0, .6); p.box('$cloth', 0, .62, 0, .64, .03, .16, 0, 14, 3); p.box('black_terracotta', .36, .04, .32, .22, .05, .12, 0, 30)
p = bit('dark_scale', '掉下來的黑色鱗片  Fallen black scales', .9, .5, 2, None, 'block.ancient_debris.break'); [p.box('black_terracotta' if i % 2 else 'obsidian', x, y, z, .46*s, .05, .38*s, rx, r_, rz) for i, (x, y, z, s, rx, r_, rz) in enumerate(((0, .08, 0, 1, 10, 20, 8), (.2, .16, .12, .9, -18, 60, 10), (-.2, .14, .1, .8, 14, -30, -20), (.06, .24, -.08, .8, 30, 10, 14)))]; p.box('purple_terracotta', .02, .27, .02, .2, .03, .06, 30, 10, 14)
p = bit('lost_glider', '摔下來的滑翔翼  A glider that did not make it', 1.3, .7, 2, None, WO, .5); p.foot = (.66, .5); [p.box('$cloth' if i % 2 else '$trim', s*(.2+.2*i), .3-.09*i, -.06*i, .22, .03, .7-.12*i, 10, s*-10, s*-24) for s in (-1, 1) for i in range(3)]; p.strip('$dark', (0, .34, .4), (0, .3, -.4), .05, .05); p.item('firework_rocket', .4, .1, .4, .34, 70, 30, 0); p.item('feather', -.42, .05, .38, .28, 90, 10, 0)
# ───────────── 從世界日常搬來的 ─────────────
p = Part('bone_head', (.8, .9), '大骨頭的頭  Skull of something large', view=1.4)
p.box('bone_block[axis=z]', 0, .72, -.3, 1.3, 1.0, 1.1, 10, 0, 5); p.box('bone_block[axis=z]', 0, .46, .52, .84, .6, .9, 14, 0, 5); p.box('smooth_sandstone', 0, 1.2, -.3, 1.0, .12, .9, 10, 0, 5);
for s in (-1, 1): p.box('black_terracotta', s*.4, .84, .24, .34, .3, .12, 10, 0, 5); p.box('ochre_froglight' if False else 'soul_lantern', s*.4, .84, .2, .01, .01, .01); p.box('black_terracotta', s*.14, .62, .96, .1, .12, .1, 14, 0, 5); p.strip('bone_block', (s*.55, 1.1, -.5), (s*1.0, 1.5, -.9), .2, .2); p.strip('calcite', (s*.98, 1.46, -.86), (s*1.12, 1.9, -.8), .13, .13)
for i in range(4): p.box('calcite', -.3+.2*i, .16, .84-.03*abs(i-1.5), .1, .22, .1, 14, 0, 5)
p.box('$stone2', .7, .1, .1, .5, .3, .6, 0, 30); p.box('$soil', -.7, .08, -.2, .6, .26, .7, 0, 20); p.p = [q for q in p.p if 'soul_lantern' not in q]
p.spot(0, 0, 0, 1.6, 1.4, 'chip 3 bigbone '+BO, 'loot bigbone_head' if False else 'say 頭骨裂開，裡面空空的。原來是真的沒在想事情。 | The skull cracks open. Empty. It really was not thinking about anything.')
def ribbone(m, a, b, w): m.strip('bone_block[axis=z]', a, b, w, w)
p = Part('bone_ribs', (.7, 1.3), '大肋骨  Great ribs', view=1.5, tall=4)
for i in range(3): p.box('bone_block[axis=z]', .04*math.sin(i*2), .3+.05*(i % 2), -1.0+i, .6-.03*i, .5, 1.06, 3, 4*(-1)**i)
for i in range(3):
    z = -1.05+i*1.05; k = (.92, 1.06, .96)[i]
    for s in (-1, 1):
        if (i, s) == (2, 1): ribbone(p, (.2, .3, z), (1.0, .72, z), .28); continue
        ribbone(p, (s*.2, .3, z), (s*1.15*k, .85*k, z), .28); ribbone(p, (s*1.12*k, .8*k, z), (s*1.4*k, 1.85*k, z), .25); ribbone(p, (s*1.4*k, 1.8*k, z), (s*.98*k, 2.6*k, z), .2); ribbone(p, (s*1.0*k, 2.56*k, z), (s*.4*k, 2.92*k, z), .15)
p.box('$soil', 0, .06, .2, 1.3, .24, 2.4, 0, 6); p.spot(0, 0, -.7, 1.7, 2.2, 'chip 4 bigbone '+BO, 'say 肋骨垮了下來。風從中間吹過去，聽起來像鬆了一口氣。 | The ribs come down. The wind goes through where they were, and it sounds like relief.')
p = Part('bone_tail', (.5, 1.1), '大尾骨  Tail bones', view=1.3)
for i in range(5): p.box('bone_block[axis=z]', math.sin(i*.8)*.18, .3-.045*i, 1.0-i*.52, .5-.08*i, .44-.07*i, .46, 4, i*7); p.box('smooth_sandstone', math.sin(i*.8)*.18, .56-.09*i, 1.0-i*.52, .12, .22-.03*i, .2, 4, i*7)
p.box('$soil', .1, .03, .1, .9, .14, 1.6, 0, 12); p.spot(0, 0, 0, 1.2, .8, 'chip 2 bigbone '+BO)
p = Part('smoke_fire', (1.1, 1.0), '冒著炊煙的火堆  A cooking fire with tall smoke', view=1.3, beacon=True); p.box('campfire[lit=true]', 0, .5, 0, 1, 1, 1, f='glow')
for t in (.3, 2.4, 4.5): p.strip('stripped_oak_wood[axis=z]', (math.sin(t)*.78, 0, math.cos(t)*.78), (-math.sin(t)*.06, 1.75, -math.cos(t)*.06), .07, .07)
p.strip('iron_bars' if False else 'black_terracotta', (0, 1.66, 0), (0, 1.2, 0), .03, .03); p.box('cauldron', 0, .98, 0, .54, .48, .54); p.box('$soup', 0, 1.16, 0, .42, .03, .42, f='soup'); p.item('baked_potato', .3, .34, .5, .3, 80, 20, 0); p.item('baked_potato', -.46, .1, .5, .28, 80, 60, 0)
p.k['smoke'] = (0, 1.4, 0); p.k['sound'] = 'block.campfire.crackle'; p.spot(0, .4, 0, 1.1, 1.1, 'bowl')

KINDS = dict(shelter='tent_a tent_lean tent_cone hammock tent_dome', snow_shelter='tent_snow tent_a tent_cone', fire='fire_logs fire_spit fire_stones', pot='pot_tripod pot_big pot_clay pot_witch',
 seat='bench cushions stool_table rug hay_stack', work='map_table woodpile fish_rack spice_rack anvil_bench star_table rain_gauge veg_crate card_rug mine_cart hitching smoke_rack fish_tank', stash='supplies backpack crab_pots fish_crates',
 fishing='rod_stand fish_rack fish_crates buckets crab_pots smoke_rack fish_tank trophy', stall='pack_frame swap_rug fish_stall',
 small='lamp_post laundry incense flower_ring wind_chimes weather_vane guitar sky_flag garden_gnome parasol sandbags bones_game mailbox diary cargo_books cargo_pots fence_bit buckets rod_stand trophy',
 landmark='sign_post sign_tall sign_old windmill sundial shrine_wood shrine_stone shrine_well shrine_cairn shrine_stump columns stone_head stone_hand balloon_up watch_tower tea_stall fortune_tent notice_board old_robot',
 cart='wagon_cover wagon_hay wagon_barrel wagon_vardo sled mine_cart', field='crops_wheat crops_carrot crops_pumpkin', scare='scarecrow scarecrow_pumpkin',
 nshelter='ash_shelter tent_lean tent_a', nfire='nether_fire fire_stones pot_clay', nsmall='soul_lamp fungus_crates bones_game cargo_pots backpack diary_nether incense sandbags pelt_rack',
 eshelter='end_shelter tent_dome tent_cone hammock', esmall='end_lamp chorus_planter block_heap diary_end backpack parasol wind_chimes telescope')
# 東西被拿走後就不見的那幾塊，其他留著。整件消失的在 spot 裡寫 'remove'
food = lambda q: q.startswith('item:')
TAKE = dict(bone_head=lambda q: q.startswith(('calcite', 'smooth_sandstone', 'black_terracotta', 'bone_block 0.', 'bone_block -')), bone_ribs=lambda q: q.startswith('bone_block') and not q.split(' | ')[1].endswith(' 1.06'), bone_tail=lambda q: not q.startswith('$'), fungus_crates=food, pelt_rack=food, gold_pile=food, chorus_planter=lambda q: food(q) or q.startswith('magenta_terracotta'), back_tea=lambda q: q.startswith('item:'), fish_rack=food, smoke_rack=food, fish_crates=food, crab_pots=food, rowboat=food, picnic_classic=food, picnic_tea=food, picnic_feast=food,
 loot_nest=lambda q: food(q) or q.startswith('gold_block'), mailbox=lambda q: food(q) or q.startswith('red_terracotta'), mine_cart=lambda q: '_ore ' in q, sailboat=lambda q: q.startswith('barrel') or q.startswith('$cloth 0.72'),
 crops_wheat=lambda q: q.startswith('wheat'), crops_carrot=lambda q: q.startswith('carrots'), crops_pumpkin=lambda q: q.startswith('pumpkin'),
 stone_head=lambda q: q.startswith('$soil'), stone_hand=lambda q: q.startswith('$soil'), columns=lambda q: q.startswith('$soil'), dig_site=lambda q: q.startswith(('terracotta', 'item:bone', 'bone_block')), giant_bread=lambda q: q.startswith('smooth_sandstone') or q.split()[1] == '0.6')
def take(l):
    f = l.split(' | ')
    if len(f) < 3: f.append('0 0 0')
    if len(f) < 4: f.append('take')
    else: f[3] += ' take'
    return ' | '.join(f)
for p in OUT:
    if p.id in TAKE:
        assert any(map(TAKE[p.id], p.p)), p.id
        p.p = [take(q) if TAKE[p.id](q) else q for q in p.p]
HEAD = ['# 積木庫：每一件擺設長什麼樣子。encounters 資料夾裡的奇遇用這裡的名字來擺',
 '# The parts box: what every prop looks like. Files in the encounters folder place these by name', '#',
 '# 一行是一塊｜One line per piece:', '#   方塊 x y z | 寬 高 深 | 轉 X Y Z（度）| 特別的   ·   block x y z | width height depth | turn X Y Z (degrees) | extras',
 '#   位置是這塊的中心，原點在地面，+z 是正面。item: 開頭是物品', '#   Positions are the centre of the piece, y 0 is the ground, +z is the front. item: shows an item',
 '#   $cloth $trim $post $plank $dark $log $leaf $stone $stone2 $soil 會照生態域換材料，見 styles 資料夾', '#   Those change with the biome, see the styles folder',
 '#   特別的 extras: glow 發亮 full light, spin 原地轉 turns, mill 繞著軸轉 turns around the axle, sway 掛著搖 swings from hang, door 會開 opens, soup 會換顏色 changes colour, take 東西被拿走就不見 goes once the prop is emptied', '# kinds 分類：奇遇裡寫 #shelter 就是「隨便一件住的」。自己加的積木貼上分類就會自動出現｜kinds: #shelter in an encounter means any shelter. Tag your own part and it joins in', '# foot 是佔地的一半：x z｜half the ground it needs',
 '# arms 路標指標的高度 arm heights   axle 風車轉軸 what mill pieces turn around   hang 會搖的掛在多高 height sway pieces hang from   tall 上面要多高露天 needs open sky   view 看得多遠 how far it shows   watch 趁你不注意轉過來 turns when unseen   beacon 炊煙升得很高，遠遠看得到 tall smoke seen from afar', '']
# 一類一個檔案：先看分類，沒有分類的看是哪個奇遇在用
RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../src/main/resources/')
TITLES = dict(shelters='帳篷和遮棚  Tents and shelters', fires='營火和鍋子  Fires and pots', camp='營地裡的東西  Things around a camp', stalls='攤子和釣魚用具  Stalls and fishing gear',
 landmarks='遠遠看得到的  Landmarks', scenes='特定奇遇的場景  Scenes of particular encounters', small='路邊的小東西  Small things by the road', nether='地獄的  In the Nether', end='終界的  In the End')
WORDS = {f[:-4]: set(re.findall(r'[\w-]+', open(RES+'encounters/'+f).read())) for f in os.listdir(RES+'encounters')}
def group(id):
    kk = {k for k, v in KINDS.items() if id in v.split()}
    if any(k.endswith('shelter') for k in kk): return 'shelters'
    if kk & {'fire', 'pot', 'nfire'}: return 'fires'
    if 'landmark' in kk: return 'landmarks'
    if kk & {'stall', 'fishing'}: return 'stalls'
    if kk == {'nsmall'}: return 'nether'
    if kk == {'esmall'}: return 'end'
    if kk: return 'camp'
    w = {f for f, x in WORDS.items() if id in x}
    if w and w <= {'nether', 'piglin', 'nook', 'small_nether'}: return 'nether'
    if w and w <= {'end', 'ender', 'small_end'}: return 'end'
    return 'small' if 'small' in w else 'scenes'
seen = set(); FILES = {k: [] for k in TITLES}
for p in OUT:
    assert p.id not in seen, p.id; seen.add(p.id); L = FILES[group(p.id)]
    L += [f'# {p.note}', f'{p.id}:', f'  foot: {n(p.foot[0])} {n(p.foot[1])}']
    kk = [k for k, v in KINDS.items() if p.id in v.split()]
    if kk: L.append('  kinds: ' + ' '.join(kk))
    if 'smoke' in p.k: L.append('  smoke: ' + ' '.join(map(n, p.k['smoke'])))
    if 'sound' in p.k: L.append('  sound: ' + p.k['sound'])
    for k in ('arms', 'axle'):
        if k in p.k: L.append(f'  {k}: ' + ' '.join(map(n, p.k[k])))
    for k in ('tall', 'view'):
        if k in p.k: L.append(f'  {k}: ' + n(p.k[k]))
    if p.k.get('watch'): L.append('  watch: true')
    if p.k.get('beacon'): L.append('  beacon: true')
    if p.k.get('hang'): L.append(f"  hang: {n(p.k['hang'])}")
    L.append('  pieces:'); L += [f'    - "{q}"' for q in p.p]
    if p.spots:
        L.append('  # 可以右鍵的地方：x y z 寬 高  Places to right-click: x y z width height'); L.append('  spots:')
        for x, y, z, w, h, do, once in p.spots:
            L.append(f'    - at: {n(x)} {n(y)} {n(z)} {n(w)} {n(h)}')
            if once: L.append('      once: true')
            L.append('      do:'); L += ["        - '" + d.replace("'", "''") + "'" for d in do]
    L.append('')
os.makedirs(RES+'parts', exist_ok=True)
for f, L in FILES.items(): open(f'{RES}parts/{f}.yml', 'w').write(f'# {TITLES[f]}\n# 寫法和範例看 example.yml  How to write one: see example.yml\n\n' + '\n'.join(L))
HEAD = [l for l in HEAD if l]
open(RES+'parts/example.yml', 'w').write('\n'.join(HEAD) + '''
#
# 一個檔案可以寫一種或很多種，檔名隨便取，也可以自己開子資料夾。最外層的名字就是代號
# A file can hold one or many. Name files as you like, use subfolders if it helps. The outermost name is the id
# 改壞了：把整個 parts 資料夾刪掉再打 /encounter reload，內建的會全部回來
# Broke something? Delete the whole parts folder and type /encounter reload to get the built-in ones back
# 新增：複製下面這段到新的檔案，改代號，把 enabled 改成 true，再打 /encounter reload
# To add one: copy the block below into a new file, change the id, set enabled to true, then /encounter reload

my_stool:
  enabled: false
  foot: 0.5 0.5
  kinds: small
  pieces:
    - "$plank 0 0.45 0 | 0.6 0.1 0.6"
    - "$log 0 0.2 0 | 0.15 0.4 0.15"
  spots:
    - at: 0 0 0 0.7 0.6
      do:
        - 'say 坐起來很舒服。 | A comfy seat.'
''')
print(len(OUT), 'parts', sum(len(p.p) for p in OUT), 'pieces'); print({p.id: len(p.p) for p in OUT if len(p.p) > 20})
