# 自訂說明

**繁體中文** | [English](CUSTOMIZE.en.md)

改完存檔，打 `/encounter reload` 就生效。寫錯的那一項會略過，後台會說是哪裡。

## 最快的方法：多加一個人

打開 `people.yml`，複製 `people` 底下的一行改一改：

```yaml
people:
  - {mob: villager, job: farmer, name: "賣蘿蔔的 | Carrot seller", gossip: true, lines: ["今天的蘿蔔很會跑。 | The carrots are fast today."], trades: ["1 emerald > 6 carrot x3"]}
```

| 寫法 | 意思 |
| --- | --- |
| `mob`、`job` | 生物種類、村民職業 |
| `lines` | 右鍵時隨機說一句 |
| `gossip: true` | 會講附近真的有什麼 |
| `trades` | `付的 > 得到的 x次數`，付兩樣用 `+` |
| `hat`、`hand`、`baby`、`scale` | 帽子、手上的東西、幼年、大小 |
| `biomes` | 只在這些生態域出現，`.*` 代表任何字 |

## 多加一件擺設

在 `parts.yml` 加一段，貼上分類，自由組合就會自動用到它：

```yaml
my_chair:
  foot: 0.5 0.5
  kinds: seat
  pieces:
    - "$plank 0 0.45 0 | 0.6 0.08 0.6"
    - "$plank 0 0.8 -0.26 | 0.6 0.7 0.08 | -8 0 0"
```

- 一行是一塊：`方塊 x y z | 寬 高 深 | 轉 X Y Z | 特別的`。位置是中心，y 0 是地面，+z 是正面
- `$cloth`、`$trim`、`$post`、`$plank`、`$dark`、`$log` 會照生態域換材料
- `item:apple` 可以放物品
- 分類有：`shelter` `fire` `pot` `seat` `work` `stash` `small` `landmark` `cart` `field`

不要用箱子、床、告示牌、旗幟、頭顱這類特殊方塊，沒有測過它們顯示出來的樣子。

## 做自己的奇遇

複製 `encounters/camp.yml`，改個檔名。檔名就是代號，想調比重就在 `config.yml` 的 `chance` 加一行。

```yaml
name: "我的茶會 | My tea party"
weight: 10
radius: 4
layout:
  - "picnic_tea @ 0 0 0"            # 積木 @ x z 朝向
  - "#seat @ -2 1 30 60%"           # 隨便一件座位，六成機率
stories:
  first:
    name: "有人先到了 | Someone is early"
    npcs: [{pool: people, at: 1.8 0 90}]
    see: ["茶還是熱的。 | The tea is still hot."]
```

故事還能寫：`absurd: true`、`danger: true`、`when: night`、`biomes`、`gift`（獎品）、`extra`（多擺的東西）。

`lines` 底下的特別名字：

| 名字 | 什麼時候說 |
| --- | --- |
| `ambush` | 走近時說，然後怪物撲上來 |
| `friend`、`full` | 請怪物吃東西、牠已經吃飽 |
| `steal`、`thanks`、`freed`、`dug`、`catch` | 偷東西、收到謝禮、打開籠子、挖到、釣到 |
| `knock`、`open` | 敲門說的每一句、開門時做的事 |
| `arms` | 路標自己寫字，方向會亂指 |
| `creep` | 稻草人會趁你沒看時靠近 |

## 可以右鍵的地方

`parts.yml` 的 `spots` 裡，`do` 可以寫：

`say 文字`、`loot 獎品`、`rest`、`cook`、`offer`、`need 代號`、`gossip`、`sky`、`mend`、`feed`、`fish`、`dig 獎品`、`cargo`、`free`、`knock`、`steal`、`book 代號`、`effect 效果 秒數 等級`、`sound 聲音`、`remove`、`anger`

## 八卦和資料包

`rumors.yml` 的數字和原版資料包的 `structure_set` 一樣。資料包加了新結構的話，把它的 `spacing`、`separation`、`salt` 和生態域抄進來，路標就會指得到。

## 其他插件

出現前會呼叫 `me.qian2.encounters.api.EncounterStartEvent`：

```java
@EventHandler
public void on(EncounterStartEvent e) {
    if (myArea.contains(e.getLocation())) e.setCancelled(true);
}
```

`getEncounter()` 是檔名，`getStory()` 是故事代號。奇遇裡的實體都有 `random_encounter` 標籤。
