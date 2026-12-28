# Customizing

[繁體中文](CUSTOMIZE.md) | **English**

Save the file and type `/encounter reload`. Anything written wrong is skipped, and the console says where.

## The quickest way: add a person

Open `people.yml`, copy a line under `people` and change it:

```yaml
people:
  - {mob: villager, job: farmer, name: "賣蘿蔔的 | Carrot seller", gossip: true, lines: ["今天的蘿蔔很會跑。 | The carrots are fast today."], trades: ["1 emerald > 6 carrot x3"]}
```

| Key | Meaning |
| --- | --- |
| `mob`, `job` | The mob, and a villager's job |
| `lines` | One is said at random on right-click |
| `gossip: true` | Tells what is really nearby |
| `trades` | `cost > result xTimes`. Join two costs with `+` |
| `shop` | A stall in `shops/`, with goods drawn fresh every time |
| `hat`, `hand`, `baby`, `scale` | Hat, held item, baby, size |
| `biomes` | Only in these biomes. `.*` matches anything |

Pools in `people.yml`: `people` for the overworld, `anglers`, `traders` for stalls, `pets`, `beasts` for monsters, `piglins` for the Nether and `endermen` for the End. You can add pools of your own.

Texts are "Chinese | English". With no `|`, both languages use the same text.

## Stalls

What they sell is in `shops/`. Make a file, such as `mine.yml`:

```yaml
honey:
  offers: 2-3                      # how many goods each time
  needs: 1                         # how many things they are short of
  wants: bottle bread              # what they may be short of
  goods:
    - 2 honey_bottle = 1 x3 *10    # amount item = emeralds xtimes *how common
    - 1 caravan:snack = 6 x1 *4    # a RandomCaravan item, skipped without it
    - 1 encounter:compass = 40 x1 *4    # the encounter compass
  buys:
    - 6 honeycomb > 1 emerald x2   # what they pay emeralds for, one line each time
```

Stalls with `fish: true` also buy the fish players hold. `fish-each` in `market.yml` sets how many sales each player gets, and the pay is under the names starting with `fish-` in `loot.yml`.

The names in `wants` come from `needs` in `market.yml`. `item: 6 coal` means 6 coal equal one emerald. `near: fire` needs a fire close by, and there are `biomes` and `when: rain` too.

Then add `shop: honey` to a person. Keep `buys` cheaper than `goods`, or players will resell for profit.

Files in `shops/` work much like MythicMobs:

- The outermost name is the id. No two of the same kind may share one
- A file can hold one entry or many. Name files as you like
- Use subfolders if it helps, such as `shops/mine/harbour.yml`
- Built-in files can be deleted, moved or renamed and will not come back. Delete the whole folder and run `/encounter reload` to get them all back
- Use the id of a built-in one and yours wins. The console mentions it
- A mistake only loses that one entry, and the console names the file and the entry

`encounters/` holds one encounter per file, named after the file, and subfolders work too. Stalls from an older `market.yml` move over by themselves with your changes.

## Add a prop

Add a part in a new file under `parts/` and give it a kind. The free mix picks it up by itself:

```yaml
my_chair:
  foot: 0.5 0.5
  kinds: seat
  pieces:
    - "$plank 0 0.45 0 | 0.6 0.08 0.6"
    - "$plank 0 0.8 -0.26 | 0.6 0.7 0.08 | -8 0 0"
```

- One line per piece: `block x y z | width height depth | turn X Y Z | extras`. Positions are the centre, y 0 is the ground, +z is the front
- `$cloth`, `$trim`, `$post`, `$plank`, `$dark` and `$log` change with the biome
- `item:apple` shows an item
- The last field takes `glow` for full light, `spin` to turn in place, `mill` to turn around `axle`, `sway` to swing from `hang`, `door` to open, `soup` to change colour and `take` to vanish once emptied
- Kinds: `shelter` `fire` `pot` `seat` `work` `stash` `small` `landmark` `cart` `field` `fishing` `stall`, in the Nether `nshelter` `nfire` `nsmall`, in the End `eshelter` `esmall`

| Option | Meaning | If left out |
| --- | --- | --- |
| `foot` | Half the ground it needs: x z, at most 6 | `0.5 0.5` |
| `kinds` | Its kinds, one or more | Never drawn at random |
| `pieces` | The pieces | Required |
| `spots` | [Places to right-click](#places-to-right-click) | None |
| `smoke` | Where smoke rises: x y z | None |
| `sound` | A sound it keeps making up close | None |
| `tall` | Room it needs above. Over 3 needs open sky | 3 |
| `view` | How far it shows, compared to normal | 1 |
| `beacon` | `true` for tall smoke that shows from afar | No |
| `watch` | `true` to turn while nobody looks | No |
| `arms` | Heights of signpost arms, one number per arm | None |
| `axle` | What a windmill turns around: x y z | None |
| `hang` | Height that `sway` pieces hang from | 2 |

Avoid chests, beds, signs, banners and heads. How they show up has not been tested.

## Make your own encounter

Copy `encounters/example.yml`, rename it, set `enabled` to `true` and run `/encounter reload`. The file name is its id. To set how common it is, add a line under `chance` in `config.yml`.

```yaml
name: "我的茶會 | My tea party"
weight: 10
radius: 4
layout:
  - "picnic_tea @ 0 0 0"            # part @ x z turn
  - "#seat @ -2 1 30 60%"           # any seat, 60% of the time
stories:
  first:
    name: "有人先到了 | Someone is early"
    npcs: [{pool: people, at: 1.8 0 90}]
    see: ["茶還是熱的。 | The tea is still hot."]
```

At the top of the file:

| Option | Meaning | If left out |
| --- | --- | --- |
| `name` | The name | File name |
| `weight` | How common it is. `chance` in `config.yml` wins | 10 |
| `radius` | How much room it takes, 1 to 8 | 5 |
| `world` | `overworld` `nether` `end` | Overworld |
| `biomes`, `not-in` | Only in, or never in, these biomes. `.*` matches anything | Anywhere |
| `ground` | `ice` to stand on ice | Natural ground |
| `tight` | `true` for ones meant for narrow places | No |
| `small` | `true` if the whole file is [little things](#little-things-by-the-road) | No |
| `layout` | What is always there | None |
| `scatter` | Extras at random: `pick` how many, `parts` to pick from, `places` they can go `[x z turn]` | None |
| `icon` | Item shown in the test chest | Picked for you |
| `enabled` | `false` turns it off | `true` |

Each story under `stories`:

| Option | Meaning | If left out |
| --- | --- | --- |
| `name`, `weight` | Name, and how common it is within this encounter | The id, 10 |
| `layout`, `scatter` | Replace the ones at the top | Those at the top |
| `extra` | More parts on top of `layout` | None |
| `npcs` | People and animals, see below | None |
| `see` | Text shown on approach | None |
| `lines` | Lines for special moments, see below | None |
| `gift` | Reward at the end, a name from `loot/` | None |
| `hear` | Sounds that carry far | None |
| `absurd`, `danger` | `true` for absurd ones, and dangerous ones (skipped on Peaceful) | No |
| `when` | `day` or `night` | Any time |
| `biomes` | Only in these biomes | Anywhere |
| `near` | Little things only: `water` or `tree` close by | Anywhere |
| `on` | Little things only: blocks it must stand on, such as `[sand, red_sand]` | Any ground |
| `hint` | Little things only: shown after the name, to say what it does | Give it a knock |
| `plugin` | Only with this plugin installed | Always |
| `enabled` | `false` turns it off | `true` |

`npcs` use the table for people, plus:

| Option | Meaning |
| --- | --- |
| `at` | Where they stand: x z turn height, height optional |
| `pool` | Draws somebody from a pool in `people.yml`, no `mob` needed |
| `chance` | % chance they are there |
| `hostile` | `true` to attack |
| `caged` | `true` to start locked up until a spot with `free` lets them out |

Put `world: nether` or `world: end` at the top of the file to keep it in that world. Without it, the overworld. Small Nether encounters can add `tight: true` to be picked when nothing bigger fits. Use `radius: 2` and small props. Stalls with `money: gold_ingot` take gold instead of emeralds.

Stories also take `absurd: true`, `danger: true`, `when: night`, `biomes`, `gift` (a reward), `extra` (more parts), `plugin: RandomCaravan` (only with that plugin) and `hear` (sounds that carry far, so people can follow them).

`hear` takes one kind per line: `sound pitch times rest-seconds`, for example `hear: ["minecraft:block.anvil.place 1.6~1.8 4~7 9~18"]`. It only plays while somebody is there, and stops in a fight.

Special names under `lines`:

| Name | When it is used |
| --- | --- |
| `ambush` | Said as you come close, then the monsters attack |
| `friend`, `full` | A monster you feed, and one that has eaten |
| `steal`, `thanks`, `freed`, `dug`, `catch` | Stealing, a reward, an opened cage, a find, a catch |
| `knock`, `open` | One line per knock, and what happens when the door opens |
| `arms` | Your own words on a signpost, pointing anywhere |
| `creep` | Scarecrows come closer while unseen |
| `rest`, `offer` | After a rest, after an offering |
| `wants` | An id under `offerings` in `loot.yml`, to fix what a shrine wants |
| `asleep` | They are asleep and will not look at you |
| `tiny` | Said when a house in a tiny village is used |

## Little things by the road

Nobody is around. Hit or right-click them and something falls out. They live in `encounters/small.yml`, `small_nether.yml` and `small_end.yml`. Adding one takes three steps.

A shape under `parts/`, with `chip hits loot sound` as the first line of `do`:

```yaml
my_gnome:
  foot: 0.4 0.4
  view: 0.55
  pieces:
    - "red_terracotta 0 0.2 0 | 0.3 0.4 0.3"
  spots:
    - {at: "0 0 0 0.8 0.7", do: ["chip 2 my_gnome block.stone.break"]}
```

What falls out, under `loot/`, drawn once per hit:

```yaml
my_gnome:
  rolls: 1
  items: [1 brick *5, 1 red_dye *3]
```

Where it appears, under `stories` in `encounters/small.yml`:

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

`done` is said above the hotbar at the end, so chat stays clean. `chip` works on props in normal encounters too. If any `pieces` have `take`, only those vanish at the end. Otherwise the whole prop goes.

How common they are is under `small` in `config.yml`. How far ahead they appear and how long they stay is under `small` in `advanced.yml`.

## Places to right-click

Under `spots` in a part, `do` can be:

```yaml
  spots:
    - {at: "0 0 0 0.9 0.9", once: true, do: ["loot camp", "sound block.barrel.open", "remove"]}
```

`at` is x y z width height. The hint shown while looking at it follows `do`. For your own words add `hint: "右鍵：… | Right-click: …"`. `do` runs in order:

| Write | What it does |
| --- | --- |
| `say text` | Says a line. Separate several with `//` to pick one |
| `loot name` | Gives a reward from `loot/` |
| `dig name` | The same after three digs, faster with a brush |
| `chip hits name sound` | Must come first. Each hit drops a reward on the ground, left or right click, 1 to 12 hits |
| `spill name` | Drops a reward on the ground instead of giving it |
| `letter id` | Drops a book from `books` on the ground |
| `bowl` | A bowl of ready-made soup, one each |
| `rest` | Sit down and heal, once a minute |
| `cook` | Add an ingredient. Three make a soup |
| `offer` | Make an offering. The right one brings a blessing |
| `need id` | Asks for something under `needs`, then gives the `gift` |
| `gossip` | Tells what is really nearby |
| `sky` | Time until dark, weather, moon |
| `mend`, `feed` | Repairs the held item, feeds a mount, once each |
| `fish` | Three tries at an ice hole |
| `cargo` | Picks up goods. All of them give the `gift` |
| `free` | Opens the cage |
| `knock` | Knocks on the door |
| `steal` | Steals something and upsets the monsters |
| `book id` | Gives a book from `books` |
| `effect name seconds level` | A potion effect |
| `sound name` | Plays a sound |
| `whirl`, `chime` | Speeds up a windmill, rings the chimes and swings the `sway` pieces |
| `remove` | The whole prop vanishes |
| `anger` | Makes the monsters here attack |

`sky` takes `sun` (time until dark, or the moon), `rain` (how long this weather lasts) or `change` (whether it is about to turn) to say just that, above the hotbar. On its own it says everything in chat. `whirl` speeds up a windmill for a moment and `chime` rings the wind chimes.

Spots with `once: true` can be taken once. Add `remove` to `do` to make the whole prop vanish, or end lines under `pieces` with `take` to lose only what was inside, such as `"item:cod 0 1 0 | 0.5 0.5 0.5 | 0 0 0 | take"`.

## Cloth and wood by biome

`styles/` decides what `$cloth`, `$plank` and the rest become. Later entries win and yours come last:

```yaml
my_style:
  biomes: [cherry_grove]
  cloth: [pink_wool, white_wool]
  plank: [cherry_planks]
```

Leave `biomes` empty for everywhere. You can set `cloth` `trim` `post` `plank` `dark` `log` `leaf` `stone` `stone2` `soil`; one of each list is picked.

## Rewards, soups, offerings, books

Rewards are in the `loot/` folder, the rest in `loot.yml`:

| Section | How to write it |
| --- | --- |
| `loot/` folder, one block each | `rolls` is how many draws. Each line of `items` is `amount item *how common`, such as `2-4 bread *8` |
| `soups` | `items` that make it, `effects` with seconds, `color` of the soup (a block), `say` after drinking |
| `offerings` | What shrines want: `items`, `effects`, `say` |
| `needs` | What somebody is short of: `name`, `items` |
| `books` | Each is `[title, author, page one, page two...]` |

## Gossip and data packs

In `rumors.yml`, `places` are structures and `lands` are biomes. `bed`, `grave`, `spawn`, `anchor`, `door` and `island` are your bed, where you died, world spawn, your respawn anchor, the portal you came through and the main End island. `other` is another encounter, and `caravan` and `caravan-camped` are caravans on the road. Add lines to any `say`, with `{dir}` for the direction, `{far}` for the distance and `{name}` for the name. Lines just used are skipped.

Entries under `places` also take `y` for the rough height, `around` for how far the biome must reach, `triangular` for triangular spread, `share` for structures that share spots, and `spigot-seed` for the name of the seed in `spigot.yml`.


The numbers in `rumors.yml` match `structure_set` in the vanilla data pack. If a data pack adds structures, copy their `spacing`, `separation`, `salt` and biomes here and signposts will point to them. Small talk is written per world: `nonsense`, `nonsense-nether` and `nonsense-end`. Book ids in `loot.yml` can also end in `-nether` or `-end` for a version used only there.

## Other settings

`advanced.yml`, with every setting explained in the file:

| Setting | Meaning |
| --- | --- |
| `max-pieces`, `view-range` | Most pieces in one encounter, how far it shows. Smaller is cheaper |
| `place` | How far away they appear, how far apart, how far from builds, when a place counts as lived in |
| `small` | Little things: how far ahead, how far apart and from builds, when walked ground counts as new, how long they stay |
| `leave` | How far and how long before they go |
| `ground` and those ending in `-ground` or `wild-blocks` | Ground to stand on, and blocks that do not count as builds |
| `rumors.farthest` | How far away gossip reaches |
| `messages` | Every text |

## Other plugins

`me.qian2.encounters.api.EncounterStartEvent` is called before one appears:

```java
@EventHandler
public void on(EncounterStartEvent e) {
    if (myArea.contains(e.getLocation())) e.setCancelled(true);
}
```

`getEncounter()` is the file name and `getStory()` the story id. Every entity in an encounter has the `random_encounter` tag.
