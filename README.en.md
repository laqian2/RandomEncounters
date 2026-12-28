# RandomEncounters

[繁體中文](README.md) | **English**

A Minecraft server plugin for Paper and Spigot 26.3

[Download](https://github.com/laqian2/RandomEncounters/raw/main/release/RandomEncounters.jar) | [Report a problem](https://github.com/laqian2/RandomEncounters/issues/new/choose)

Author: qian2

![Artwork, not a screenshot](docs/cover.png)

Walk through the wild and you come across a tent, a signpost, a pot of soup with nobody watching it. Have a look, have a chat, take a little something. It vanishes after you leave.

Everything is made with vanilla mechanics, so players install nothing. **It never places or breaks a block**, and removing the plugin leaves your world and items as they are.

## Features

**Never the same twice**

- 27 kinds of encounter with 195 stories, plus 60 little things by the road, from 243 props
- Free mix: shelters, fires, workbenches, small props, landmarks and people are drawn separately and put together on the spot
- Cloth and wood follow the biome: orange tents in the desert, snow-covered ones in the cold
- Recent ones show up less, ones you have not seen show up more

![Encounters](docs/encounters.png)

![Free mix](docs/mix.png)

**Little things by the road**

- Nobody is around. Hit or right-click them and something falls out: a shoe, a cold campfire, a stump with an axe in it, a half-buried jar
- Much more common than encounters, about one every 220 blocks
- Only where they belong: shells by the water, nests near trees, snowmen in the snow, set lava bubbles in the Nether

![Little things](docs/small.png)

**Useful on the road**

- Hold an encounter compass and the needle leads to the next encounter. Peddlers sell it
- Signpost arms point to real villages, shipwrecks and ruined portals nearby, with distances
- Travellers gossip about what lies where, which way your bed is, and where you last died
- Waystations offer tea, repairs and feed for your mount
- Sundials tell you when night falls, rain gauges and weathercocks tell you the weather, and wind chimes sound odd above slimes
- Soup pots, shrines and fortune tellers give small, short effects

**Buy, sell and swap**

- Fish stalls, peddlers and swap rugs, with goods drawn fresh every time
- Pay in emeralds, or in what they are short of: coal when the fire is dying, slimeballs when it rains and leaks, carrots for the one pulling the cart
- Hold a fish and right-click a fish buyer to sell it. Everything is limited, so it is no emerald farm

![Traders](docs/trades.png)

**Things to do**

- Cook a soup from three ingredients. What you add is what you get
- Gather a driver's spilled goods, fuel a balloon, let a fox out of a trap
- Monsters are having a picnic. Share your food, steal theirs, or walk quietly past
- Scarecrows turn towards you when you are not looking

**The Nether and the End**

- An ice bar in the Nether, a piglin market that only takes gold, a half-mended portal
- Wing repairs in the End, and a museum of blocks run by endermen
- Signposts to Nether fortresses, bastions and End cities

![The Nether and the End](docs/worlds.png)

**The absurd ones**

- Only about 4 in 100: a chicken court, a door standing in a field, a village no higher than your knee, people living in a giant's boot
- The chance is yours to change, or turn off

![Absurd](docs/absurd.png)

## Install

You need Paper or Spigot 26.3 and no other plugins.

1. [Download RandomEncounters.jar](https://github.com/laqian2/RandomEncounters/raw/main/release/RandomEncounters.jar) into the server's `plugins` folder
2. Restart the server. The settings files appear by themselves
3. Walk somewhere new. To see one right away, type `/encounter come`

The default language is Traditional Chinese. For English, set `language` in `config.yml` to `en_us` and type `/encounter reload`.

## Commands

| Command | What it does |
| --- | --- |
| `/encounter list` | See which ones you have found |
| `/encounter help` | Show the commands |

For admins (permission `encounter.admin`, OP by default):

| Command | What it does |
| --- | --- |
| `/encounter menu [word]` | Open the test chest and click one to place it nearby |
| `/encounter come [kind] [story]` | Place one nearby. Tab lists them |
| `/encounter status` | See what is active and where. Click the coordinates to teleport |
| `/encounter clear` | Remove all of them |
| `/encounter reload` | Reload the settings |
| `/encounter update` | Check for and download new versions of every Random plugin. Add `only` for just this one |

## Settings

| File | What is in it |
| --- | --- |
| `config.yml` | How often, how absurd, how common each kind is. Usually all you need |
| `encounters/` | One file per kind. Copy one to make your own |
| `people.yml` | The people and animals you meet |
| `shops/` | What stalls sell and charge. Add your own |
| `market.yml` | What stall keepers are short of |
| `rumors.yml` | What people gossip about |
| `loot/` | Rewards |
| `loot.yml` | Soups, offerings, needs, diaries |
| `parts/` | What every prop looks like |
| `advanced.yml` | Distances, cloth colours, messages |

The ones people change most:

| Setting | What it does | Default |
| --- | --- | --- |
| `distance` | Blocks of new ground per encounter, on average | 900 |
| `rest-minutes` | Least minutes between two | 4 |
| `small.distance` | Blocks, on average, between little things. 0 for none | 220 |
| `absurd` | Chance (%) of an absurd one | 4 |
| `most-at-once` | The most at once | 3 |
| `keep-out` | Areas to stay out of | none |

More: [all encounters (spoilers)](docs/ENCOUNTERS.en.md), [customizing](docs/CUSTOMIZE.en.md), [changelog](CHANGELOG.en.md)

## Questions

**I walked a long way and found nothing.**
Only ground you have not covered recently counts. Standing still, running in circles, flying, gliding and teleporting do not. Encounters also need fairly flat, open ground away from builds.

**Will one appear on my house?**
No. They keep 8 blocks away from anything man-made and avoid areas where players have spent over an hour, and they never place blocks anyway. Little things by the road do appear near homes, but at least 4 blocks from any build.

**Why can I walk through the tents?**
They are built from display entities. That is how they get sloping cloth without touching your terrain. The price is that they are not solid and the beds are not real beds, but you can right-click to rest and heal.

**A signpost pointed the wrong way.**
Positions are worked out from the vanilla rules. If a data pack changes where structures go, change `rumors.yml` to match. Ruined portals are occasionally missing.

**Is it heavy?**
With nothing active it looks at player positions once every 10 seconds. There are 3 encounters at most, each with roughly 30 to 100 entities, and 12 little things with about 10 each. Nothing is left behind after a restart or crash.

**Does it work with the caravan and fishing plugins?**
Yes, and it runs fine without them.
With [RandomCaravan](https://github.com/laqian2/RandomCaravan) it keeps clear of the camps, stalls carry caravan goods, there are 2 more stories, and travellers tell you where a caravan on the road is (2.24.0 or newer).
With [RandomFishing](https://github.com/laqian2/RandomFishing) you can sell special fish to buyers you meet. They refuse legendary and mythic fish.

## For developers

- `EncounterStartEvent` is called before one appears and can be cancelled. See [customizing](docs/CUSTOMIZE.en.md#other-plugins)
- To build it, install JDK 25 and Maven and run `mvn package`
- To help out, read [CONTRIBUTING.en.md](CONTRIBUTING.en.md) first

License: [GPL v3](LICENSE)
