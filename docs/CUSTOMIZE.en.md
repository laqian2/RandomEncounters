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
| `shop` | A stall in `market.yml`, with goods drawn fresh every time |
| `hat`, `hand`, `baby`, `scale` | Hat, held item, baby, size |
| `biomes` | Only in these biomes. `.*` matches anything |

Texts are "Chinese | English". With no `|`, both languages use the same text.

## Stalls

`market.yml` has two halves. `shops` is what they sell:

```yaml
shops:
  honey:
    offers: 2-3                      # how many goods each time
    needs: 1                         # how many things they are short of
    wants: bottle bread              # what they may be short of
    goods:
      - 2 honey_bottle = 1 x3 *10    # amount item = emeralds xtimes *how common
      - 1 caravan:snack = 6 x1 *4    # a RandomCaravan item, skipped without it
    buys:
      - 6 honeycomb > 1 emerald x2   # what they pay emeralds for, one line each time
```

`needs` is what they are short of. `item: 6 coal` means 6 coal equal one emerald. `near: fire` needs a fire close by, and there are `biomes` and `when: rain` too.

Then add `shop: honey` to a person. Keep `buys` cheaper than `goods`, or players will resell for profit.

## Add a prop

Add a part to `parts.yml` and give it a kind. The free mix picks it up by itself:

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
- Kinds: `shelter` `fire` `pot` `seat` `work` `stash` `small` `landmark` `cart` `field` `fishing` `stall`, in the Nether `nshelter` `nfire` `nsmall`, in the End `eshelter` `esmall`

Avoid chests, beds, signs, banners and heads. How they show up has not been tested.

## Make your own encounter

Copy `encounters/camp.yml` and rename it. The file name is its id. To set how common it is, add a line under `chance` in `config.yml`.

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

## Places to right-click

Under `spots` in `parts.yml`, `do` can be:

`say text`, `loot table`, `rest`, `cook`, `offer`, `need id`, `gossip`, `sky`, `whirl`, `chime`, `mend`, `feed`, `fish`, `dig table`, `cargo`, `free`, `knock`, `steal`, `book id`, `effect name seconds level`, `sound name`, `remove`, `anger`

`sky` takes `sun` (time until dark, or the moon), `rain` (how long this weather lasts) or `change` (whether it is about to turn) to say just that, above the hotbar. On its own it says everything in chat. `whirl` speeds up a windmill for a moment and `chime` rings the wind chimes.

Spots with `once: true` can be taken once. Add `remove` to `do` to make the whole prop vanish, or end lines under `pieces` with `take` to lose only what was inside, such as `"item:cod 0 1 0 | 0.5 0.5 0.5 | 0 0 0 | take"`.

## Gossip and data packs

The numbers in `rumors.yml` match `structure_set` in the vanilla data pack. If a data pack adds structures, copy their `spacing`, `separation`, `salt` and biomes here and signposts will point to them. Small talk is written per world: `nonsense`, `nonsense-nether` and `nonsense-end`. Book ids in `loot.yml` can also end in `-nether` or `-end` for a version used only there.

## Other plugins

`me.qian2.encounters.api.EncounterStartEvent` is called before one appears:

```java
@EventHandler
public void on(EncounterStartEvent e) {
    if (myArea.contains(e.getLocation())) e.setCancelled(true);
}
```

`getEncounter()` is the file name and `getStory()` the story id. Every entity in an encounter has the `random_encounter` tag.
