#!/usr/bin/env python3
"""色塊預覽，不是遊戲截圖。render(boxes, file)：boxes 是 (block, 4x4 矩陣, glow)，單位方塊 0..1 套上矩陣"""
import numpy as np, math, re, yaml, os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
C = dict(basalt='504f55', blackstone='2a2429', gilded_blackstone='5a4030', obsidian='100b1a', crying_obsidian='2a0a50', purple_stained_glass='a050e0', crimson_stem='5c1a1d', crimson_planks='653147', stripped_crimson_stem='89395a', warped_planks='2b6963', stripped_warped_stem='3a9794', warped_stem='3a3a4d', nether_wart_block='730303', warped_wart_block='167779', soul_soil='4c3a2f', soul_sand='513e33', netherrack='622626', raw_gold_block='dea92f', nether_bricks='2c161a', red_nether_bricks='460709', orange_concrete='e06100', yellow_concrete='f0af15', end_rod='f8f0e8', purpur_pillar='ac80ac', purpur_block='aa7eaa', end_stone='dbdf9e', end_stone_bricks='dae0a2', grass_block='74944e', podzol='5c401e', tnt='c03a2a', clay='a0a6b3', dandelion='f0d030', cornflower='4a6ae0', oxeye_daisy='e8e8d8', blue_wool='35399d', smooth_quartz='ece6df', quartz_bricks='eae5dd', light_blue_stained_glass='9cc4e4', yellow_wool='f8c627', anvil='444444', coal_ore='6a6a69', iron_ore='887f78', copper_ore='7c7d76', amethyst_block='8561bf', purple_candle='7a2f9a', smooth_stone='9e9e9e', copper_block='c06b4f', glass='cfe6ea', carved_pumpkin='c67618', exposed_copper='a17d67', weathered_copper='6c996e', oxidized_copper='52a284', redstone_block='af1805', poppy='c0302a', flowering_azalea_leaves='7a7a48', sandstone='d8cb9b',white_terracotta='d1b2a1', brown_terracotta='4d3323', green_terracotta='4c532a', light_gray_terracotta='876b62', gray_terracotta='392a23', orange_terracotta='a15325', yellow_terracotta='ba8523', red_terracotta='8f3d2e', terracotta='985e43', blue_terracotta='4a3b5b', light_blue_terracotta='716c89', cyan_terracotta='565b5b', cyan_concrete='157788', purple_terracotta='764656', pink_terracotta='a14e4e', lime_terracotta='677534', magenta_terracotta='95586c', black_terracotta='251610',
 white_wool='e9ecec', light_gray_wool='8e8e86', gray_wool='3e4447', pink_wool='ed8dac', red_wool='a02722', brown_wool='724728', snow_block='f9fefe', packed_ice='8db4fa', blue_ice='74a7fd', black_concrete='080a0f', black_concrete_powder='191a1f', quartz_block='ebe5de', gold_block='f6d03d', iron_block='dcdcdc', shroomlight='f09246',
 oak_planks='a2824e', spruce_planks='725430', dark_oak_planks='422b14', birch_planks='c0af79', acacia_planks='a85a32', cherry_planks='e2b2ac', jungle_planks='a07350', mangrove_planks='753630', pale_oak_planks='e3d9d8',
 stripped_spruce_log='735934', stripped_oak_log='b19056', stripped_birch_log='c4b076', stripped_acacia_log='ae5c3b', stripped_cherry_log='d79194', stripped_jungle_log='ab8454', stripped_dark_oak_log='483820', stripped_mangrove_log='773630', stripped_pale_oak_log='f5eeed', spruce_log='3a2510', oak_log='6d5532', birch_log='d8d7d2', acacia_log='676056', cherry_log='36202b', jungle_log='55430f', dark_oak_log='3c2e1a', mangrove_log='534228', pale_oak_log='574d4a',
 cobblestone='7f7f7f', mossy_cobblestone='6e765e', stone='7d7d7d', andesite='888888', polished_andesite='848684', diorite='bcbcbc', stone_bricks='7a797a', mossy_stone_bricks='737969', chiseled_stone_bricks='777677', polished_blackstone='353038', polished_blackstone_bricks='302a32', smooth_sandstone='dfd6aa', cut_sandstone='d9ce9f', chiseled_sandstone='d8cb9b', red_sand='be6621', sand='dbcfa3', coarse_dirt='77553b', moss_block='596d2d', moss_carpet='596d2d', bone_block='e5e1cf', hay_block='a68b0c', barrel='86643a', melon='72921f', pumpkin='c67618', bookshelf='755f3c', composter='704720', cauldron='4a494a', oak_leaves='4c6b2c', spruce_leaves='3c5a3c', cherry_leaves='e5adc2', azalea_leaves='5a732c', jungle_leaves='3f7a20', mangrove_leaves='4c7327', dark_oak_leaves='3f6420', acacia_leaves='6f7a2f', birch_leaves='5d7a3c', pale_oak_leaves='747a72',
 lantern='d9a050', soul_lantern='6fc7cf', campfire='6b4a26', soul_campfire='6b4a26', candle='e6c998', white_candle='e8eae8', cobweb='e4e9ea', red_mushroom='d8372f', hanging_roots='a17351', wheat='c2a33f', carrots='4d8a24',
 oak_door='8c6e40', dark_oak_door='4b3219', cherry_door='dfa9aa', copper_door='bf6b50', mangrove_door='70312f', soup='9a5a2a', allium='b878e0', bamboo_block='7f8a35', bee_nest='c89a45', brown_mushroom='93694c', brown_mushroom_block='957051', red_mushroom_block='c82f2d', mushroom_stem='cbc4b9', calcite='dfe0dc', coal_block='101010', crimson_fungus='a02020', warped_fungus='1aa090', crimson_roots='7e0829', warped_roots='14b485', dead_bush='6b4f28', gravel='837f7e', honey_block='fbb93f', honeycomb_block='e5941d', ice='a8c6fa', jack_o_lantern='d79835', lime_stained_glass='80c71f', magma_block='b0501f', mud='3c393c', nether_wart='751f1e', ochre_froglight='f7e5b0', packed_mud='8e6a4f', pale_moss_block='6b7068', pink_petals='f0a8c8', resin_block='d96018', sea_lantern='acc7be', smooth_basalt='48484e', stripped_oak_wood='b19056', vine='4a7a2a', fire='ffb030', leaf='4c6b2c', flower='6b8a3a')
I = dict(arrow='c8c8c8', baked_potato='c89a45', flint_and_steel='8a8a8a', honey_bottle='f0a030', milk_bucket='f0f0f0', crimson_fungus='a02020', warped_fungus='1aa090', wither_rose='2a2a20', golden_sword='f0cf3a', golden_boots='f0cf3a', golden_axe='f0cf3a', ender_pearl='1a7a6a', gold_nugget='f6d03d', cooked_porkchop='b8763a', porkchop='f0a0a0', phantom_membrane='c8c0a8', shears='b0b0b0', string='e8e8e8', firework_rocket='c03a3a', chorus_fruit='8a5a9a', popped_chorus_fruit='b080b0', elytra='8a8aa8', ink_sac='202028', cooked_cod='d8b98a', cooked_salmon='c9743a', pufferfish='e3b63a', gold_ingot='f6d03d', iron_shovel='c9c9c9', bell='f0c23a', goat_horn='b8a488', music_disc_cat='4a8a3a', music_disc_otherside='3a6a9a', nautilus_shell='d8b8a8', leather_boots='a0653a', ender_eye='3a8a6a', lead='7a5a3a', iron_pickaxe='c9c9c9', iron_ingot='d8d8d8', iron_hoe='c9c9c9', brush='a07a50', spyglass='c07a4a', emerald='17dd62', golden_helmet='f0cf3a',wheat='c2a33f', cod='b8a27d', salmon='b0544c', tropical_fish='e8772e', filled_map='d6be96', compass='a0a0a0', feather='eeeeee', iron_axe='c9c9c9', bread='b9812d', writable_book='7a4a25', book='7a4a25', mushroom_stew='9a6a4a', bone='e8e4cf', clock='f0cf3a', spider_eye='8f2030', bowl='7a5030', beetroot='a03a3f', dried_kelp='3a4028', carrot='f08a1c', potato='c8a24a', cake='eadfd5', apple='d8261c', rotten_flesh='a4572a', cookie='c07a35', potion='c04a9a', sweet_berries='b0202a', cooked_chicken='c08040', pumpkin_pie='d08030', cooked_beef='7a4a2a', melon_slice='c8352a', golden_carrot='f0c030', paper='f0f0f0', fishing_rod='8a6a3a', amethyst_shard='a678f0', red_mushroom='d8372f')
S16 = lambda *b: [[v/16 for v in q] for q in b]
def shape(b):
    n, st = (b.split('[')+[''])[:2]
    if n in ('campfire', 'soul_campfire'):
        fc = 'ffb030' if n == 'campfire' else '50d0e0'; o = [(q, '5a3f20') for q in S16((0, 0, 1, 16, 4, 5), (0, 0, 11, 16, 4, 15), (1, 3, 0, 5, 7, 16), (11, 3, 0, 15, 7, 16))]
        return o+([(q, fc) for q in S16((4, 5, 4, 12, 11, 12), (6, 11, 6, 10, 15, 10))] if 'lit=true' in st else [])
    if n.endswith('lantern') and n[0] in 'ls' and n != 'sea_lantern':
        o = 1 if 'hanging=true' in st else 0; c = C['soul_lantern' if 'soul' in n else 'lantern']; return [(q, k) for q, k in zip(S16((5, o, 5, 11, 7+o, 11), (6, 7+o, 6, 10, 9+o, 10), (7.5, 9+o, 7.5, 8.5, 16 if o else 11, 8.5)), (c, '444a5a', '444a5a'))]
    if n.endswith('candle'):
        k = int(re.search(r'candles=(\d)', st)[1]); P = [(7, 6, 7), (5, 5, 9), (9, 4, 6), (8, 3, 10)][:k]; return sum([[(S16((x, 0, z, x+2, h, z+2))[0], C[n]), (S16((x+.5, h+.7, z+.5, x+1.5, h+2.5, z+1.5))[0], 'ffb030')] for x, h, z in P], [])
    if n == 'cauldron': return [(q, C[n]) for q in S16((0, 3, 0, 2, 16, 16), (14, 3, 0, 16, 16, 16), (2, 3, 0, 14, 16, 2), (2, 3, 14, 14, 16, 16), (2, 3, 2, 14, 4, 14), (0, 0, 0, 4, 3, 4), (12, 0, 0, 16, 3, 4), (0, 0, 12, 4, 3, 16), (12, 0, 12, 16, 3, 16))]
    if n == 'composter': return [(q, C[n]) for q in S16((0, 0, 0, 2, 16, 16), (14, 0, 0, 16, 16, 16), (2, 0, 0, 14, 16, 2), (2, 0, 14, 14, 16, 16), (2, 0, 2, 14, 8, 14))]
    if n.endswith('_door'): return [(S16((0, 0, 0, 16, 16, 3) if 'open=true' not in st else (0, 0, 0, 3, 16, 16))[0], C[n])]
    if n.startswith('potted_'):
        pc = dict(poppy='c0302a', red_tulip='c0302a', oxeye_daisy='e8e8d8', blue_orchid='2aa0e0', cornflower='4a6ae0', cherry_sapling='e5adc2', dead_bush='7a5a30', bamboo='6a9a30', azalea_bush='5a732c', fern='5a8a3a').get(n[7:], '4c6b2c'); return [(S16((5, 0, 5, 11, 6, 11))[0], '7c4536'), (S16((7.4, 6, 7.4, 8.6, 11, 8.6))[0], '4c7a2c'), (S16((5.5, 10, 5.5, 10.5, 15, 10.5))[0], pc)]
    if n == 'end_rod': return [(S16((6, 0, 6, 10, 1, 10))[0], 'c0a8c0'), (S16((7, 1, 7, 9, 16, 9))[0], C[n])]
    if n in ('poppy', 'dandelion', 'cornflower', 'oxeye_daisy', 'allium'): return [(S16((7.4, 0, 7.4, 8.6, 8, 8.6))[0], '4c7a2c'), (S16((5.5, 7, 5.5, 10.5, 11, 10.5))[0], C[n])]
    if n in ('red_mushroom', 'brown_mushroom', 'crimson_fungus', 'warped_fungus'): return [(S16((7, 0, 7, 9, 5, 9))[0], 'e8dcc8'), (S16((4.5, 4, 4.5, 11.5, 8, 11.5))[0], C[n])]
    if n in ('wheat', 'carrots', 'nether_wart', 'crimson_roots', 'warped_roots'): return [(S16((3+i*4, 0, 3+j*4, 4.5+i*4, 11, 4.5+j*4))[0], C[n]) for i in range(3) for j in range(3)]
    if n == 'vine': return [([0, 0, .95, 1, 1, .97], C[n])]
    if n == 'pink_petals': return [([0, .18, 0, 1, .2, 1], C[n])]
    if n in ('cobweb', 'hanging_roots', 'dead_bush'): return [(S16((1, 7.5, 1, 15, 8.5, 15))[0], C[n]), (S16((7.5, 1, 1, 8.5, 15, 15))[0], C[n])]
    if n == 'moss_carpet': return [([0, 0, 0, 1, 1/16, 1], C[n])]
    return [([0, 0, 0, 1, 1, 1], C.get(n, 'ff00ff'))]
def itemshape(n):
    if n == 'fishing_rod': return [(S16((2.6-.6+i*1.5, 2+i*1.5, 7.5, 4+i*1.5, 3.6+i*1.5, 8.5))[0], I[n]) for i in range(8)]
    if n in ('cod', 'salmon', 'tropical_fish', 'carrot', 'golden_carrot', 'bone', 'feather', 'iron_axe', 'beetroot'): return [(S16((3+i*2, 3+i*2, 7.5, 6.5+i*2, 6.5+i*2, 8.5))[0], I[n]) for i in range(4)]
    return [(S16((2.5, 3, 7.5, 13.5, 13, 8.5))[0], I.get(n, 'ff00ff'))]
def rot(rx, ry, rz):
    rx, ry, rz = map(math.radians, (rx, ry, rz)); c, s = math.cos, math.sin
    X = np.array([[1, 0, 0], [0, c(rx), -s(rx)], [0, s(rx), c(rx)]]); Y = np.array([[c(ry), 0, s(ry)], [0, 1, 0], [-s(ry), 0, c(ry)]]); Z = np.array([[c(rz), -s(rz), 0], [s(rz), c(rz), 0], [0, 0, 1]])
    return Y@X@Z
def mat(line, var):
    f = [q.strip() for q in line.split('|')]; h = f[0].split(); b = h[0]
    for k, v in sorted(var.items(), key=lambda q: -len(q[0])): b = b.replace('$'+k, v)
    if '$soup' in b: b = 'soup'
    at = np.array(list(map(float, h[1:]))); sz = np.array(list(map(float, f[1].split()))); R = rot(*map(float, f[2].split())) if len(f) > 2 else np.eye(3); flags = f[3].split() if len(f) > 3 else []
    M = np.eye(4); M[:3, :3] = R*sz; M[:3, 3] = at-(R*sz)@np.array([.5, .5, .5]); return b, M, 'glow' in flags
def raster(boxes, W=640, H=480, yaw=-28, pitch=24, ctr=None, span=None, bg=(150, 176, 196), ground=(116, 148, 78), gr=None, people=()):
    f = []
    for b, M, g in boxes:
        for q, col in (itemshape(b[5:]) if b.startswith('item:') else shape(b)):
            col = np.array([int(col[i:i+2], 16) for i in (0, 2, 4)], float); a, z = np.array(q[:3]), np.array(q[3:]); f.append((M, a, z, col, g or b.split('[')[0] in ('lantern',)))
    pts = np.array([(M@np.append(np.where([(i >> k) & 1 for k in range(3)], z, a), 1))[:3] for M, a, z, _, _ in f for i in range(8)])
    lo, hi = pts.min(0), pts.max(0); ctr = (lo+hi)/2 if ctr is None else np.array(ctr); span = max(np.linalg.norm((hi-lo)[[0, 2]])*0.98, (hi-lo)[1]*1.5, 1.2) if span is None else span
    V = rot(pitch, 0, 0)@rot(0, yaw, 0); sc = min(W, H*1.25)/span*0.92; img = np.empty((H, W, 3)); img[:] = bg; zb = np.full((H, W), -1e9)
    gr = span*0.62 if gr is None else gr; F = []
    for i in (range(-int(gr)-1, int(gr)+2) if gr else ()):
        for j in range(-int(gr)-1, int(gr)+2):
            k = 1+0.03*((i*7+j*13) % 5-2); cx, cz = math.floor(ctr[0])+i, math.floor(ctr[2])+j; F.append((np.array([[cx, 0, cz], [cx+1, 0, cz], [cx+1, 0, cz+1], [cx, 0, cz+1]], float), np.array(ground, float)*k))
    Ls = np.array([-0.35, 0.85, 0.45]); Ls = Ls/np.linalg.norm(Ls)
    for M, a, z, col, g in f:
        c8 = np.array([(M@np.append(np.where([(i >> k) & 1 for k in range(3)], z, a), 1))[:3] for i in range(8)]); cc = c8.mean(0)
        for q in ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)):
            P = c8[list(q)]; nn = np.cross(P[1]-P[0], P[2]-P[0]); L = np.linalg.norm(nn)
            if L < 1e-9: continue
            nn /= L; nn = -nn if nn@(P.mean(0)-cc) < 0 else nn; F.append((P, col*(1.05 if g else 0.62+0.42*max(0, nn@Ls)+0.08*abs(nn[0]))))
    for P, col in F:
        Q = (P-ctr)@V.T; x = Q[:, 0]*sc+W/2; y = H/2-Q[:, 1]*sc; zz = Q[:, 2]
        for t in ((0, 1, 2), (0, 2, 3)):
            X, Y, Z = x[list(t)], y[list(t)], zz[list(t)]; x0, x1 = max(0, int(X.min())), min(W-1, int(X.max())+1); y0, y1 = max(0, int(Y.min())), min(H-1, int(Y.max())+1); D = (Y[1]-Y[2])*(X[0]-X[2])+(X[2]-X[1])*(Y[0]-Y[2])
            if x1 < x0 or y1 < y0 or abs(D) < 1e-9: continue
            gx, gy = np.meshgrid(np.arange(x0, x1+1)+.5, np.arange(y0, y1+1)+.5); u = ((Y[1]-Y[2])*(gx-X[2])+(X[2]-X[1])*(gy-Y[2]))/D; v = ((Y[2]-Y[0])*(gx-X[2])+(X[0]-X[2])*(gy-Y[2]))/D; w = 1-u-v; d = u*Z[0]+v*Z[1]+w*Z[2]; s = zb[y0:y1+1, x0:x1+1]; m = (u >= -1e-6) & (v >= -1e-6) & (w >= -1e-6) & (d > s); s[m] = d[m]; img[y0:y1+1, x0:x1+1][m] = col
    return Image.fromarray(np.clip(img, 0, 255).astype('uint8'))
def smooth(boxes, W, H, **k): return raster(boxes, W*2, H*2, **k).resize((W, H), Image.LANCZOS)
VAR = dict(cloth='green_terracotta', trim='white_terracotta', post='stripped_spruce_log', plank='spruce_planks', dark='dark_oak_planks', log='spruce_log', leaf='oak_leaves', stone2='cobblestone', stone='stone', soil='coarse_dirt')
VAR2 = dict(cloth='light_blue_terracotta', trim='white_terracotta', post='stripped_oak_log', plank='oak_planks', dark='spruce_planks', log='oak_log', leaf='oak_leaves', stone2='cobblestone', stone='stone', soil='coarse_dirt')
def font(s):
    import glob
    for p in glob.glob('/usr/share/fonts/**/*CJK*', recursive=True)+glob.glob('/usr/share/fonts/**/*.ttf', recursive=True): return ImageFont.truetype(p, s)
def sheet(items, file, cols=4, W=400, H=330):
    rows = (len(items)+cols-1)//cols; out = Image.new('RGB', (W*cols, H*rows)); d = ImageDraw.Draw(out); ft = font(17)
    for i, (label, im) in enumerate(items): out.paste(im, (i % cols*W, i//cols*H)); d.text((i % cols*W+8, i//cols*H+6), label, fill=(25, 30, 35), font=ft)
    out.save(file)
if __name__ == '__main__':
    P = {k: v for f in sorted(__import__('glob').glob(HERE+'/../src/main/resources/parts/*.yml')) for k, v in yaml.safe_load(open(f)).items()}; ids = sys.argv[2:] or list(P); page = 16
    for k in range(0, len(ids), page): sheet([(i, smooth([mat(l, VAR if j % 3 else VAR2) for l in P[i]['pieces']], 400, 330)) for j, i in enumerate(ids[k:k+page])], f'{sys.argv[1]}{k//page}.png')
