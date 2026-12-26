#!/usr/bin/env python3
"""產生 docs/ENCOUNTERS.md 和 .en.md。奇遇有變就重跑"""
import yaml, glob, os
R = os.path.dirname(os.path.abspath(__file__))+'/../'; C = yaml.safe_load(open(R+'src/main/resources/config.yml'))['chance']
E = {k: yaml.safe_load(open(f'{R}src/main/resources/encounters/{k}.yml')) for k in C}
W = {'mix': ('住的、火堆、擺設、人物現場隨機抽，每次都不同', 'Shelters, fires, props and people drawn on the spot'), 'camp': ('休息回血、翻補給、和旅人交換', 'Rest, search the supplies, trade with travellers'), 'wagon': ('把掉在地上的貨撿齊就有謝禮', 'Pick up all the spilled goods for a reward'), 'pot': ('放三樣食材，煮出不同效果的湯', 'Add three ingredients for soups with different effects'), 'shrine': ('空手看它想要什麼，供對東西就有祝福', 'Look empty-handed, then offer what it wants for a blessing'), 'picnic': ('請牠們吃東西、偷吃，或不要惹牠們', 'Share food, steal some, or leave them be'), 'ice': ('對冰洞釣三次', 'Three tries at the hole'), 'sign': ('指標指向真的村莊和遺跡，右鍵問路', 'Arms point to real villages and ruins. Right-click to ask'), 'inn': ('喝茶、修裝備、餵坐騎、聽八卦', 'Tea, repairs, feed for your mount, gossip'), 'fortune': ('一點好運，和說得準的方向', 'A little luck, and directions that are true'), 'weather': ('還有多久天黑、天氣、月亮', 'Time until dark, the weather, the moon'), 'balloon': ('給燃料就有謝禮', 'Bring fuel for a reward'), 'field': ('你沒看的時候，稻草人會轉過來', 'Scarecrows turn when you are not looking'), 'trap': ('打開籠子，看放出來的是什麼', 'Open the cage and see what comes out'), 'boat': ('瓶中信、漂流的人', 'Messages in bottles, castaways'), 'buried': ('右鍵挖三下，拿刷子更快', 'Dig three times, faster with a brush'), 'tiny': ('房子只到膝蓋高', 'Houses up to your knee'), 'door': ('一直敲就會有人回', 'Keep knocking and someone answers'), 'giant': ('比你大很多的早餐', 'A breakfast much bigger than you'), 'fishing': ('拿著魚按他就能賣，貨和他缺的東西每次重抽', 'Hold a fish and right-click to sell it. Goods and needs change every time'), 'peddler': ('付綠寶石，或拿他現在缺的東西換', 'Pay in emeralds, or in whatever they are short of'), 'nether': ('冰店、修門、藍色的火堆，記得你從哪扇門進來', 'An ice bar, a portal mender, blue fires, and people who remember your portal'), 'piglin': ('只收金錠；兇的那幾個給金子就沒事', 'Gold ingots only. The scary ones calm down if you hand over gold'), 'end': ('修鞘翅、賣煙火、指向終界城', 'Wing repairs, rockets, and signposts to End cities'), 'ender': ('用歌萊果跟終界使者買方塊', 'Buy blocks from endermen with chorus fruit'), 'animals': ('牠們有自己的事要忙', 'They have business of their own')}
p = lambda s, i: (s.split('|')+[s])[i].strip()
n = sum(len(e['stories']) for e in E.values())
for i, (file, head, link) in enumerate((('ENCOUNTERS.md', '# 奇遇總表', '**繁體中文** | [English](ENCOUNTERS.en.md)'), ('ENCOUNTERS.en.md', '# All encounters', '[繁體中文](ENCOUNTERS.md) | **English**'))):
    L = [head, '', link, '', (f'共 {len(E)} 種、{n} 個故事。**會劇透**，想自己遇到的話不要往下看。' if i == 0 else f'{len(E)} kinds and {n} stories. **Spoilers below.**'), '', ('標記：★ 離譜的，很少見　⚔ 有危險，和平難度不會出現　❄ 等是只在某些地方' if i == 0 else 'Marks: ★ absurd and rare, ⚔ dangerous and skipped on Peaceful, ◈ only in certain places, ⛺ needs RandomCaravan'), '']
    if i == 0: L[-2] = '標記：★ 離譜的，很少見　⚔ 有危險，和平難度不會出現　◈ 只在某些地方才有　⛺ 要裝 RandomCaravan'
    for k, e in E.items():
        w = {'nether': ('（地獄）', ' (Nether)'), 'end': ('（終界）', ' (End)')}.get(e.get('world'), ('', ''))[i]
        L += [f'## {p(e["name"], i)}{w}', '', W[k][i], '', ('名字' if i == 0 else 'Name')+' | '+('指令' if i == 0 else 'Command')+' | ', '--- | --- | ---']
        for q, s in e['stories'].items(): L.append(f'{p(s["name"], i)} | `/encounter come {k} {q}` | '+' '.join(m for m, b in (('★', s.get('absurd')), ('⛺', s.get('plugin')), ('⚔', s.get('danger')), ('◈', s.get('biomes'))) if b))
        L.append('')
    open(R+'docs/'+file, 'w').write('\n'.join(L))
print(len(E), n)
