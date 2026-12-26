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
| `shop` | `market.yml` 裡的攤子，貨每次重抽 |
| `hat`、`hand`、`baby`、`scale` | 帽子、手上的東西、幼年、大小 |
| `biomes` | 只在這些生態域出現，`.*` 代表任何字 |

## 小攤子

`market.yml` 分兩塊。`shops` 是賣什麼：

```yaml
shops:
  honey:
    offers: 2-3                      # 每次擺幾樣
    needs: 1                         # 每次缺幾種
    wants: bottle bread              # 可能缺什麼
    goods:
      - 2 honey_bottle = 1 x3 *10    # 數量 東西 = 幾顆綠寶石 x次數 *多常見
      - 1 caravan:snack = 6 x1 *4    # 旅行商團的商品，沒裝就跳過
    buys:
      - 6 honeycomb > 1 emerald x2   # 用綠寶石收的，每次抽一行
```

`needs` 是缺什麼，`item: 6 coal` 代表 6 個煤炭抵一顆綠寶石。`near: fire` 是旁邊有火堆才會缺，還有 `biomes` 和 `when: rain`。

然後在人物那行加 `shop: honey`。`buys` 的價錢要比 `goods` 低，不然會被倒賣。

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
- 分類有：`shelter` `fire` `pot` `seat` `work` `stash` `small` `landmark` `cart` `field` `fishing` `stall`，地獄的 `nshelter` `nfire` `nsmall`，終界的 `eshelter` `esmall`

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

檔案開頭加 `world: nether` 或 `world: end`，就只在那個世界出現；不寫是主世界。地獄的小奇遇可以再寫 `tight: true`，地方太小、別種都擺不下時就抽它，`radius` 用 2、擺設用小件的。攤子加 `money: gold_ingot` 就改收金錠。

故事還能寫：`absurd: true`、`danger: true`、`when: night`、`biomes`、`gift`（獎品）、`plugin: RandomCaravan`（裝了那個插件才會出現）、`extra`（多擺的東西）、`hear`（遠遠就聽得到的聲音，讓人循著找過來）。

`hear` 一行一種：`聲音 音高 一次幾下 停幾秒`，例如 `hear: ["minecraft:block.anvil.place 1.6~1.8 4~7 9~18"]`。那裡要有人在才會響，打起來就停。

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

`say 文字`、`loot 獎品`、`rest`、`cook`、`offer`、`need 代號`、`gossip`、`sky`、`whirl`、`chime`、`mend`、`feed`、`fish`、`dig 獎品`、`cargo`、`free`、`knock`、`steal`、`book 代號`、`effect 效果 秒數 等級`、`sound 聲音`、`remove`、`anger`

`sky` 後面可以加 `sun`（多久天黑、月亮）、`rain`（天氣還有多久）或 `change`（快不快要變天），只講那一樣，寫在畫面下方。什麼都不加就全部講在聊天欄。`whirl` 讓風車轉快一下，`chime` 讓風鈴響。

寫了 `once: true` 的只能拿一次。拿完想整件消失就在 `do` 加 `remove`；只想讓裡面的東西不見，就在 `pieces` 那幾行最後寫 `take`，例如 `"item:cod 0 1 0 | 0.5 0.5 0.5 | 0 0 0 | take"`。

## 八卦和資料包

`rumors.yml` 的數字和原版資料包的 `structure_set` 一樣。資料包加了新結構的話，把它的 `spacing`、`separation`、`salt` 和生態域抄進來，路標就會指得到。沒消息時的廢話分世界寫：`nonsense` 主世界、`nonsense-nether` 地獄、`nonsense-end` 終界。`loot.yml` 的書也可以加 `-nether`、`-end` 寫成那個世界專用的。

## 其他插件

出現前會呼叫 `me.qian2.encounters.api.EncounterStartEvent`：

```java
@EventHandler
public void on(EncounterStartEvent e) {
    if (myArea.contains(e.getLocation())) e.setCancelled(true);
}
```

`getEncounter()` 是檔名，`getStory()` 是故事代號。奇遇裡的實體都有 `random_encounter` 標籤。
