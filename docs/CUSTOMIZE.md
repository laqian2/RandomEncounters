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
| `shop` | `shops/` 裡的攤子，貨每次重抽 |
| `hat`、`hand`、`baby`、`scale` | 帽子、手上的東西、幼年、大小 |
| `biomes` | 只在這些生態域出現，`.*` 代表任何字 |

`people.yml` 的池子：`people` 主世界的人、`anglers` 釣魚的、`traders` 擺攤的、`pets` 動物、`beasts` 怪物、`piglins` 地獄、`endermen` 終界。也可以自己取一個新的池子。

## 小攤子

賣什麼寫在 `shops/`。開一個檔案，例如 `mine.yml`：

```yaml
honey:
  offers: 2-3                      # 每次擺幾樣
  needs: 1                         # 每次缺幾種
  wants: bottle bread              # 可能缺什麼
  goods:
    - 2 honey_bottle = 1 x3 *10    # 數量 東西 = 幾顆綠寶石 x次數 *多常見
    - 1 caravan:snack = 6 x1 *4    # 旅行商團的商品，沒裝就跳過
    - 1 encounter:compass = 40 x1 *4    # 奇遇羅盤
  buys:
    - 6 honeycomb > 1 emerald x2   # 用綠寶石收的，每次抽一行
```

`fish: true` 的攤子還會收玩家手上的魚，每人最多賣幾次是 `market.yml` 的 `fish-each`，給什麼寫在 `loot.yml` 的 `fish-` 開頭那幾項。

`wants` 用的代號寫在 `market.yml` 的 `needs`：`item: 6 coal` 代表 6 個煤炭抵一顆綠寶石。`near: fire` 是旁邊有火堆才會缺，還有 `biomes` 和 `when: rain`。

然後在人物那行加 `shop: honey`。`buys` 的價錢要比 `goods` 低，不然會被倒賣。

`shops/` 的檔案跟 MythicMobs 的習慣相同：

`shops/` 的規則都一樣，跟 MythicMobs 的習慣相同：

- 最外層的名字就是代號，同一種東西的代號不能重複
- 一個檔案可以寫一種，也可以寫很多種。檔名隨便取
- 可以自己開子資料夾整理，例如 `shops/我的/港口.yml`
- 內建的檔案刪掉、搬走、改名都可以，不會再長回來。整個資料夾刪掉再 `/encounter reload`，內建的會全部回來
- 代號跟內建的一樣，就用你的。後台會提醒一次
- 寫錯只會少那一種，後台會說是哪個檔案的哪一個

`encounters/` 是一個檔案一種奇遇，檔名就是代號，也可以開子資料夾。以前寫在 `market.yml` 的攤子會自動搬過來，改過的都保留。

## 多加一件擺設

在 `parts/` 新增一個檔案，貼上分類，自由組合就會自動用到它：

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
- 最後一欄可以寫 `glow` 發亮、`spin` 原地轉、`mill` 繞著 `axle` 轉、`sway` 掛著前後搖、`door` 會打開、`soup` 會換顏色、`take` 被拿走就不見
- 分類有：`shelter` `fire` `pot` `seat` `work` `stash` `small` `landmark` `cart` `field` `fishing` `stall`，地獄的 `nshelter` `nfire` `nsmall`，終界的 `eshelter` `esmall`

| 參數 | 意思 | 沒寫的話 |
| --- | --- | --- |
| `foot` | 佔地的一半：左右 前後，最大 6 | `0.5 0.5` |
| `kinds` | 分類，可以寫好幾個 | 不會被隨機抽到 |
| `pieces` | 每一塊 | 一定要寫 |
| `spots` | [可以右鍵的地方](#可以右鍵的地方) | 無 |
| `smoke` | 冒煙的位置：x y z | 無 |
| `sound` | 靠近時一直有的聲音 | 無 |
| `tall` | 上面要多高的空間，超過 3 就要露天 | 3 |
| `view` | 多遠看得到，是一般的幾倍 | 1 |
| `beacon` | `true` 的煙升得很高，遠遠看得到 | 否 |
| `watch` | `true` 會趁人沒看時轉過來 | 否 |
| `arms` | 路標指標的高度，幾個數字就有幾支 | 無 |
| `axle` | 風車的轉軸：x y z | 無 |
| `hang` | `sway` 的東西掛在多高 | 2 |

不要用箱子、床、告示牌、旗幟、頭顱這類特殊方塊，沒有測過它們顯示出來的樣子。

## 做自己的奇遇

複製 `encounters/example.yml`，改個檔名，把 `enabled` 改成 `true`，再打 `/encounter reload`。檔名就是代號，想調比重就在 `config.yml` 的 `chance` 加一行。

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

檔案開頭可以寫：

| 參數 | 意思 | 沒寫的話 |
| --- | --- | --- |
| `name` | 名字 | 檔名 |
| `weight` | 比重，`config.yml` 的 `chance` 有寫就照那邊 | 10 |
| `radius` | 佔多大，1～8 | 5 |
| `world` | `overworld` `nether` `end` | 主世界 |
| `biomes`、`not-in` | 只在、不在哪些生態域，`.*` 代表任何字 | 都可以 |
| `ground` | 寫 `ice` 就擺在冰上 | 天然地面 |
| `tight` | `true` 是窄的地方專用 | 否 |
| `small` | `true` 整個檔案都是[路邊的小東西](#路邊的小東西) | 否 |
| `layout` | 固定要擺的 | 無 |
| `scatter` | 隨機撒的：`pick` 挑幾件、`parts` 從哪些挑、`places` 可以放的位置 `[x z 朝向]` | 無 |
| `icon` | 測試箱子裡的圖示，寫物品代號 | 自動挑 |
| `enabled` | `false` 就不會出現 | `true` |

`stories` 底下每個故事可以寫：

| 參數 | 意思 | 沒寫的話 |
| --- | --- | --- |
| `name`、`weight` | 名字、在這種奇遇裡的比重 | 代號、10 |
| `layout`、`scatter` | 換掉檔案開頭的 | 用開頭的 |
| `extra` | 在 `layout` 之外多擺的 | 無 |
| `npcs` | 裡面的人和動物，見下面 | 無 |
| `see` | 走近時看到的字 | 無 |
| `lines` | 特別時候說的話，見下面 | 無 |
| `gift` | 完成後的獎品，`loot/` 裡的名字 | 無 |
| `hear` | 遠遠就聽得到的聲音 | 無 |
| `absurd`、`danger` | `true` 算離譜的、有危險（和平難度不出現） | 否 |
| `when` | `day`、`night` | 都可以 |
| `biomes` | 只在這些生態域 | 都可以 |
| `near` | 小東西用：`water` 水邊、`tree` 樹旁 | 都可以 |
| `on` | 小東西用：腳下要是哪些方塊，例如 `[sand, red_sand]` | 都可以 |
| `hint` | 小東西用：走近時寫在名字後面，告訴人家可以幹嘛 | 敲一下看看 |
| `plugin` | 裝了這個插件才會出現 | 都可以 |
| `enabled` | `false` 就不會出現 | `true` |

`npcs` 用人物那張表的寫法，另外可以加：

| 參數 | 意思 |
| --- | --- |
| `at` | 站在哪：x z 朝向 高度，高度可以不寫 |
| `pool` | 從 `people.yml` 的池子隨機抽一位，不用寫 `mob` |
| `chance` | 有百分之幾會來 |
| `hostile` | `true` 會攻擊 |
| `caged` | `true` 關在籠子裡，有 `free` 的地方打開後放出來 |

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
| `rest`、`offer` | 休息時、供奉後說的話 |
| `wants` | 寫 `loot.yml` 的 `offerings` 代號，指定神龕只想要哪一種 |
| `asleep` | 睡著的，不會轉頭看你 |
| `tiny` | 按小村莊的房子時說的 |

## 路邊的小東西

沒有人，敲一下或右鍵就掉東西。主世界在 `encounters/small.yml`，地獄 `small_nether.yml`，終界 `small_end.yml`。多加一種要三步：

`parts/` 裡加造型，`do` 的第一行寫 `chip 敲幾下 獎品 聲音`：

```yaml
my_gnome:
  foot: 0.4 0.4
  view: 0.55
  pieces:
    - "red_terracotta 0 0.2 0 | 0.3 0.4 0.3"
  spots:
    - {at: "0 0 0 0.8 0.7", do: ["chip 2 my_gnome block.stone.break"]}
```

`loot/` 裡加掉什麼，每敲一下抽一次：

```yaml
my_gnome:
  rolls: 1
  items: [1 brick *5, 1 red_dye *3]
```

`encounters/small.yml` 的 `stories` 加在哪裡出現：

```yaml
  gnome:
    name: "花園小矮人 | A garden gnome"
    hint: "敲敲看 | Give it a knock"
    weight: 10
    biomes: [plains, flower_forest]
    near: tree
    layout: ["my_gnome @ 0 0 0"]
    lines: {done: ["它好像早就想休息了。 | It had been wanting a rest."]}
```

`done` 是敲完說的話，寫在快捷欄上面，不會洗聊天欄。`chip` 也可以用在一般奇遇的擺設上。`pieces` 有寫 `take` 的話，敲完只有那幾塊不見，其他留著；都沒寫就整件消失。

多常見在 `config.yml` 的 `small`，出現在幾格外、放多久在 `advanced.yml` 的 `small`。

## 可以右鍵的地方

`parts/` 的 `spots` 裡，`do` 可以寫：

```yaml
  spots:
    - {at: "0 0 0 0.9 0.9", once: true, do: ["loot camp", "sound block.barrel.open", "remove"]}
```

`at` 是 x y z 寬 高。準心對到時會照 `do` 說右鍵做什麼，想自己寫就加 `hint: "右鍵：… | Right-click: …"`。`do` 照順序做：

| 寫法 | 做什麼 |
| --- | --- |
| `say 文字` | 說一句，用 `//` 隔開就隨機挑 |
| `loot 名字` | 給 `loot/` 裡的獎品 |
| `dig 名字` | 挖三下才給，拿刷子比較快 |
| `chip 幾下 名字 聲音` | 要寫在第一行。每敲一下掉一次獎品在地上，左鍵右鍵都行，1～12 下 |
| `spill 名字` | 獎品掉在地上，不直接進背包 |
| `letter 代號` | 掉一本 `books` 裡的書在地上 |
| `bowl` | 喝一碗煮好的湯，一人一碗 |
| `rest` | 坐下休息回血，每分鐘一次 |
| `cook` | 放食材煮湯，三樣煮好 |
| `offer` | 供奉，供對東西有祝福 |
| `need 代號` | 要交 `needs` 裡的東西，交了給 `gift` |
| `gossip` | 講附近真的有什麼 |
| `sky` | 多久天黑、天氣、月亮 |
| `mend`、`feed` | 修手上的東西、餵坐騎，每人一次 |
| `fish` | 對冰洞釣三次 |
| `cargo` | 撿貨，全部撿齊給 `gift` |
| `free` | 打開籠子 |
| `knock` | 敲門 |
| `steal` | 偷東西，附近的怪會生氣 |
| `book 代號` | 給一本 `books` 裡的書 |
| `effect 效果 秒數 等級` | 藥水效果 |
| `sound 聲音` | 播一個聲音 |
| `whirl`、`chime` | 風車轉快、風鈴響，掛著 `sway` 的會大力搖幾下 |
| `remove` | 整件擺設消失 |
| `anger` | 讓裡面的怪生氣 |

`sky` 後面可以加 `sun`（多久天黑、月亮）、`rain`（天氣還有多久）或 `change`（快不快要變天），只講那一樣，寫在畫面下方。什麼都不加就全部講在聊天欄。`whirl` 讓風車轉快一下，`chime` 讓風鈴響。

寫了 `once: true` 的只能拿一次。拿完想整件消失就在 `do` 加 `remove`；只想讓裡面的東西不見，就在 `pieces` 那幾行最後寫 `take`，例如 `"item:cod 0 1 0 | 0.5 0.5 0.5 | 0 0 0 | take"`。

## 布料和木頭跟著生態域變

`styles/` 決定擺設裡 `$cloth`、`$plank` 這些換成什麼方塊。後面的蓋過前面的，自己的最後算：

```yaml
my_style:
  biomes: [cherry_grove]
  cloth: [pink_wool, white_wool]
  plank: [cherry_planks]
```

`biomes` 留空就是到處都用。可以寫的有 `cloth` `trim` `post` `plank` `dark` `log` `leaf` `stone` `stone2` `soil`，每一種從清單隨機挑一個。

## 獎品、湯、供品、書

獎品在 `loot/` 資料夾，其他在 `loot.yml`：

| 哪一段 | 怎麼寫 |
| --- | --- |
| `loot/` 資料夾，一種一段 | `rolls` 抽幾次，`items` 每行 `數量 物品 *多常見`，例如 `2-4 bread *8` |
| `soups` | `items` 哪些食材、`effects` 效果和秒數、`color` 湯的顏色（方塊）、`say` 喝了說什麼 |
| `offerings` | 神龕想要的：`items`、`effects`、`say` |
| `needs` | 有人缺的：`name`、`items` |
| `books` | 每一篇是 `[書名, 作者, 第一頁, 第二頁……]` |

## 八卦和資料包

`rumors.yml` 裡：`places` 是結構，`lands` 是生態域，`bed`、`grave`、`spawn`、`anchor`、`door`、`island` 是你的床、死掉的地方、出生點、重生錨、進來的傳送門、終界主島，`other` 是別的奇遇，`caravan`、`caravan-camped` 是趕路的商隊。每一段的 `say` 都可以加句子，剛講過的會先跳過，`{dir}` 是方向、`{far}` 是幾格、`{name}` 是名字。

`places` 還可以寫 `y` 大概多高、`around` 四周幾格內也要是同樣的生態域、`triangular` 用三角分布、`share` 和別的結構共用位置、`spigot-seed` 是 `spigot.yml` 裡種子的名字。


`rumors.yml` 的數字和原版資料包的 `structure_set` 一樣。資料包加了新結構的話，把它的 `spacing`、`separation`、`salt` 和生態域抄進來，路標就會指得到。沒消息時的廢話分世界寫：`nonsense` 主世界、`nonsense-nether` 地獄、`nonsense-end` 終界。`loot.yml` 的書也可以加 `-nether`、`-end` 寫成那個世界專用的。

## 其他設定

`advanced.yml`，每一項的說明都寫在檔案裡：

| 設定 | 意思 |
| --- | --- |
| `max-pieces`、`view-range` | 一個奇遇最多幾塊、多遠看得到。調小比較省 |
| `place` | 出現在幾格外、兩個隔多遠、離建築多遠、待多久算有人住 |
| `leave` | 走多遠、過多久收掉 |
| `small` | 小東西的：出現在幾格外、隔多遠、離建築多遠、走過的路幾分鐘後又算新的、放多久 |
| `ground` 開頭和 `-ground`、`wild-blocks` 結尾的 | 可以擺的地面、不算有人蓋的方塊 |
| `rumors.farthest` | 八卦最遠講到幾格外 |
| `messages` | 全部文字 |

## 其他插件

出現前會呼叫 `me.qian2.encounters.api.EncounterStartEvent`：

```java
@EventHandler
public void on(EncounterStartEvent e) {
    if (myArea.contains(e.getLocation())) e.setCancelled(true);
}
```

`getEncounter()` 是檔名，`getStory()` 是故事代號。奇遇裡的實體都有 `random_encounter` 標籤。
