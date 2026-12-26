# RandomEncounters 路上奇遇

**繁體中文** | [English](README.en.md)

Minecraft 伺服器插件，支援 Paper、Spigot 26.3

[下載](https://github.com/laqian2/RandomEncounters/raw/main/release/RandomEncounters.jar) | [回報問題](https://github.com/laqian2/RandomEncounters/issues/new/choose)

作者：qian2

![示意圖，不是遊戲截圖](docs/cover.png)

在野外走著走著，前面冒出一頂帳篷、一支路標、一鍋沒人看的湯。走近看看、聊兩句、拿點東西，離開後它自己消失。

全部用原版機制做成，玩家不用裝任何東西。**不會放下或破壞任何方塊**，拔掉插件後世界和物品都不受影響。

## 特色

**每次都不一樣**

- 27 種奇遇、193 個故事、178 件擺設
- 自由組合：住的、火堆、工作檯、小擺設、地標、人物各自隨機抽，現場拼起來
- 布料和木頭跟著生態域換，沙漠是橘色的帳，雪地有積雪的厚帳
- 最近遇過的會少出現，沒遇過的會多出現

![奇遇示意圖](docs/encounters.png)

![自由組合](docs/mix.png)

**對旅途有幫助**

- 路標的指標真的指向附近的村莊、沉船、廢棄傳送門，還寫著距離
- 旅人會講八卦：哪邊有什麼、你的床在哪、你上次死在哪
- 驛站可以喝茶、修裝備、餵坐騎
- 日晷告訴你多久天黑，雨量筒和風向雞告訴你天氣，風鈴聽得出腳下有沒有史萊姆
- 湯鍋、神龕、占卜攤給一點短時間的效果

**可以買賣的**

- 路邊魚攤、貨郎、以物易物，賣什麼每次重抽
- 付綠寶石，或用他當下缺的東西換：火快熄了收煤炭，下雨漏水收史萊姆球，拉車的只肯為紅蘿蔔工作
- 拿著魚按收魚的人就能賣。每樣都有次數，刷不出綠寶石

![買賣的](docs/trades.png)

**可以玩的**

- 三樣食材煮一鍋湯，放什麼就喝到什麼
- 幫翻車的車夫撿貨，給熱氣球燃料，打開陷阱放走狐狸
- 怪物在野餐。請牠們吃、偷牠們的，或安靜走開
- 稻草人會趁你沒看的時候轉過來

**地獄和終界**

- 地獄的冰店、只收金錠的豬布林市集、修到一半的傳送門
- 終界的鞘翅維修站、終界使者開的方塊博物館
- 路標指得到地獄要塞、堡壘遺蹟和終界城

![地獄和終界](docs/worlds.png)

**離譜的**

- 大約 100 個裡只有 4 個：雞的法庭、站在草原上的一扇門、只到膝蓋高的村莊、住在巨人靴子裡的人
- 機率可以自己調，也可以關掉

![離譜的](docs/absurd.png)

## 安裝

需要 Paper 或 Spigot 26.3，不用裝其他插件。

1. [下載 RandomEncounters.jar](https://github.com/laqian2/RandomEncounters/raw/main/release/RandomEncounters.jar)，放進伺服器的 `plugins` 資料夾
2. 重開伺服器，設定檔會自動產生
3. 進遊戲往沒去過的地方走。想馬上看到就打 `/encounter come`

預設是繁體中文。想換英文就把 `config.yml` 的 `language` 改成 `en_us`。

## 指令

也可以打 `/奇遇`。

| 指令 | 用途 |
| --- | --- |
| `/encounter list` | 看自己遇過哪些 |
| `/encounter help` | 看指令說明 |

管理員（權限 `encounter.admin`，預設是 OP）：

| 指令 | 用途 |
| --- | --- |
| `/encounter menu [關鍵字]` | 打開測試箱子，點一種就在附近出現 |
| `/encounter come [種類] [故事]` | 在附近放一個，按 Tab 有清單 |
| `/encounter status` | 看場上有哪些、在哪裡 |
| `/encounter clear` | 收掉場上全部 |
| `/encounter reload` | 重新讀設定 |
| `/encounter update` | 檢查並下載新版，其他 Random 系列一起。只更新這個就加 `only` |

## 設定檔

| 檔案 | 內容 |
| --- | --- |
| `config.yml` | 多常出現、離譜的機率、各種類的比重。看這個就夠了 |
| `encounters/` | 每一種奇遇一個檔案，複製一份就能做自己的 |
| `people.yml` | 會遇到的人和動物 |
| `market.yml` | 小攤子賣什麼、缺什麼、多少錢 |
| `rumors.yml` | 八卦的內容 |
| `loot.yml` | 獎品、湯、供品、日記 |
| `parts.yml` | 每件擺設的樣子 |
| `advanced.yml` | 距離、布色、訊息文字 |

常改的幾項：

| 設定 | 用途 | 預設 |
| --- | --- | --- |
| `distance` | 平均走幾格新路會遇到一個 | 900 |
| `rest-minutes` | 兩個之間至少隔幾分鐘 | 4 |
| `absurd` | 離譜的機率（%） | 4 |
| `most-at-once` | 同時最多幾個 | 3 |
| `keep-out` | 不要出現的範圍 | 無 |

更多說明：[奇遇總表（會劇透）](docs/ENCOUNTERS.md)、[自訂說明](docs/CUSTOMIZE.md)、[更新紀錄](CHANGELOG.md)

## 常見問題

**走很久都沒遇到？**
要走「最近沒去過的地方」才算路程。掛機、繞圈、飛行、鞘翅、傳送都不算。離建築太近、太陡或密林也擺不下。

**會不會蓋到我的房子？**
不會。離人造方塊 8 格內不出現，有人待超過一小時的地方也不去，而且它本來就不放方塊。

**為什麼可以穿過帳篷？**
帳篷是展示實體拼的，所以才有斜的布面，也才不會動到地形。代價是沒有碰撞，看起來像床的地方也不能真的睡，右鍵可以休息回血。

**路標指錯了？**
位置是照原版的規則算出來的，用資料包改過結構分布的伺服器要跟著改 `rumors.yml`。廢棄傳送門偶爾會落空。

**會卡嗎？**
沒有奇遇時，每 10 秒只看一次玩家位置。同時最多 3 個，每個大約 30 到 100 個實體，重開或當機都不會殘留。

**和旅行商團、釣魚插件一起用？**
可以，沒裝也能單獨運作。
裝了 [RandomCaravan](https://github.com/laqian2/RandomCaravan) 會避開它的營地、攤子多賣商團的商品、多 2 個故事，旅人還會說趕路的商隊在哪（要 2.24.0 以上）。
裝了 [RandomFishing](https://github.com/laqian2/RandomFishing) 就能把特殊魚賣給路上收魚的人，傳說和神話魚他們不收。

## 給開發者

- 出現前會呼叫 `EncounterStartEvent`，可以取消，寫法在[自訂說明](docs/CUSTOMIZE.md#其他插件)
- 自己編譯：裝好 JDK 25 和 Maven，打 `mvn package`
- 想幫忙改，先看 [CONTRIBUTING.md](CONTRIBUTING.md)

授權：[GPL v3](LICENSE)
