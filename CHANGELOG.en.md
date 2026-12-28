# Changelog

[繁體中文](CHANGELOG.md) | **English**

## 1.14.0

- Props, rewards and materials now have the folders `parts`, `loot` and `styles`. Copy `example.yml` to add some. Soups, offerings and diaries stay in `loot.yml`. Your changes, additions and deletions move over by themselves, and the old file is in `backup/before-split`

## 1.13.1

- Tells floating islands from the ground. Under an island, encounters appear on the ground below it. On an island, they appear on that island and not far beneath it
- The `encounters` folder now has an `example.yml` to copy for your own encounters. It is off by default and safe to delete

## 1.13.0

- What stalls sell moved to the `shops` folder, a file each for the road, the Nether, the End and the absurd ones, plus an `example.yml`
- Much like MythicMobs: the outermost name is the id, a file can hold many, name files as you like, and subfolders work. `encounters` takes subfolders too
- Everything you changed, added or removed moves over by itself. The old file is in `backup/before-split`

## 1.12.0

- Looking at something you can use, a hint above the hotbar says what a right-click does, such as "Right-click: have a bowl". Look away and it is gone. Turn it off with `hints` in `config.yml`
- Right-click a fish stall with a fish in hand to sell it at once, just like the caravan fishmonger
- `spots` in `parts.yml` can have their own `hint`

## 1.11.0

- Wind chimes move now. They sway gently, swing wider in rain and storms, and swing hard when you right-click them, with three notes instead of one
- Works for your own props too: put `sway` on `pieces` and set `hang` for the height, see the customizing guide

## 1.10.0

- New: the encounter compass. Hold it and the needle leads to the next encounter. It finds 3, then turns back into an ordinary compass. Peddlers sell it, and so do antique and curio dealers with RandomCaravan 2.28.0
- Peddlers and caravan scouts sell the caravan compass (needs RandomCaravan 2.28.0)
- Uses and distances are under `compass` in `advanced.yml`. Set `enabled` to `false` to turn it off
- For other plugins: `EncountersApi.item("compass")`
- Coordinates in `/encounter come` and `/encounter status` are clickable and teleport you next to the encounter. Admins only (`encounter.admin`). Encounters placed from the test chest work too

## 1.9.0

- Much more gossip: 5 lines for every structure, 4 for every kind of land, and new ones about your bed, where you died and passing caravans
- Small talk for when there is no news: 30 lines in the overworld, 20 in the Nether, 20 in the End
- Lines just used are skipped, so you do not hear the same one twice in a row

## 1.8.0

- New: little things by the road. A shoe, a nest, a sandcastle, a fish in a block of ice... Nobody is around. Hit or right-click them and something falls out. 43 in the overworld, 10 in the Nether, 7 in the End
- Much more common than encounters, about one every 220 blocks, and counted apart from them. Set how common, or turn them off, under `small` in `config.yml`
- They turn up where they belong: shells and sandcastles by the water, nests near trees, beehives among flowers, skulls in the desert, resin in the pale garden
- Very large bones in the Nether. Knock pieces off for bones and bone blocks
- Smoke you can see from afar, with somebody cooking soup under it. Have a bowl
- Make your own: `small: true` in an encounter file and `chip` on a prop, see the customizing guide

## 1.7.0

- Encounters and stories can be turned off with `enabled: false`
- The parts all four Random plugins share now come from one copy, so a fix reaches every one of them

## 1.6.2

- Fixed: every description in the test chest was hidden
- The customizing guide now lists every option for encounters, stories, people, props and what right-clicking does
- The marks in the encounter list (absurd, dangerous, certain places) did not show and now do

## 1.6.1

- People and signs only talk about the world they are in. With no news to share, signs and card tables in the Nether and the End used to bring up meadows, llamas and villagers. Both now have 8 lines of their own
- A respawn point in the Nether is called a respawn anchor, not "your bed"
- The bottle in the End rowboat now holds letters written for the End
- `rumors.yml` gains `nonsense-nether`, `nonsense-end` and `anchor`. Books in `loot.yml` can end in `-nether` or `-end` to be used only in that world

## 1.6.0

- The Nether is far less empty. Encounters used to need a wide flat area, so tunnels and basalt deltas had almost none. They now follow ground you can walk to, on every level, and never end up in a cave you cannot reach
- In a test of 80 random spots, each try found a place 91% of the time, up from 14%
- Props and people in the Nether shift aside to fit, across height differences of up to two blocks
- New encounter "Nether nooks" with 10 stories that fit in two or three blocks: a man stuck in a crack, someone hiding from a ghast, a miner who dug the wrong way, a piglin hiding its savings...
- Encounter files can set `tight: true` to be picked when there is little room

## 1.5.0

- Encounters no longer pop up in front of you. They are only placed where nobody present can see them at that moment
- Encounters left alone for too long also wait until nobody is looking before they go
- Some can be heard from afar: the travelling smith hammering, laughter from the family trip and the tea house, the hunter chopping wood. Follow the sound to find them. Each player hears it four times at most, and it stops once you arrive
- Stories can take `hear`, see `docs/CUSTOMIZE.en.md`

## 1.4.0

- Encounters in the Nether and the End: 36 new stories, each only in its own world
- Nether: an ice bar, a half-mended portal, a grave keeper, a strider stop, a magma hot spring... Piglins only take gold ingots, and one bar settles the toll
- End: wing repairs, a chorus grower, a museum of blocks, a tea where nobody looks, fishing in the void... Endermen take chorus fruit for the blocks they picked up
- Signposts and gossip point to Nether fortresses, bastions and End cities (cities are right about 4 times in 5). In the Nether, someone may tell you where you came in
- 27 new props and 25 new passers-by. Tents and cloth match crimson and warped forests and the End
- Not for you? Set `nether` or `end` to `false` in `config.yml`
- Encounters no longer appear by themselves near rails, redstone, torches, carpets or portals, and never sit on top of them
- Mobs in encounters no longer count towards the vanilla mob cap

## 1.3.0

- New test chest for admins: type `/encounter menu`, left-click an encounter to place it nearby, right-click to see each of its stories
- Books, bottled air and other things found only here can be taken directly
- `/encounter menu drowned` searches
- Everything in it is read from the settings files. Whatever you add shows up after a `reload`, with an icon picked for you. Write `icon` in the file to choose one
- Admins only. Things come out but never go in, you take copies, and it closes by itself on a reload or shutdown

## 1.2.1

- Fixed: near your own base, `/encounter come` kept saying there was no flat spot, however flat it was. It now ignores how long you have lived there and only avoids builds
- `/encounter come` with no kind given now tries another kind when the first does not fit
- When builds are the real reason, it says so

## 1.2.0

- `/encounter update` now checks and downloads every installed Random plugin at once. `/encounter update only` does just this one
- Before a download is used, the Minecraft and Java it needs are checked. If this server is too old, the current version stays and you are told what is missing
- If an even newer version comes out before you restart, that one is downloaded instead

## 1.1.2

- `/encounter help` now ends with a GitHub line. Click it to open this page

## 1.1.1

- You can now tell what has been taken: backpacks, supplies, woodpiles, diaries, vegetable crates and herb racks vanish, while fish racks, fields, mine carts, mailboxes, boats, statues and picnic blankets only lose what was in them
- Weather props each say their own thing, above the hotbar instead of in chat: sundials give the time until dark (the moon at night), rain gauges how long the rain or clear sky lasts, weathercocks whether a change is coming
- Right-click a windmill and it spins faster for a moment. Right-click wind chimes to ring them. They sound different on a slime chunk
- Fixed: after clearing the weather with a command, props kept saying a change was close
- For your own props: end a line under `pieces` with `take` and that piece goes when the prop is emptied

## 1.1.0

- New encounter "Anglers" with 10 stories: a roadside fish stall, a night fish market, smoked fish, two people arguing over whose was bigger...
- New encounter "Small trades" with 7 stories: a peddler with a shop on his back, a swap meet, the caravan's scout, the returns desk...
- Stalls: goods and needs are drawn fresh every time. Pay in emeralds, or in what they are short of right now, such as coal when the fire is dying or slimeballs when it rains and leaks
- Sell fish: hold it and right-click a fish buyer. Plain fish go 8 at a time, special fish from [RandomFishing](https://github.com/laqian2/RandomFishing) pay by rarity, big ones earn extra, and legendary and mythic fish are refused. They always ask once first
- With [RandomCaravan](https://github.com/laqian2/RandomCaravan), stalls also carry its goods. From 2.24.0, travellers tell you where a caravan on the road is and where it is heading
- New file `market.yml` for your own goods and stalls. 11 new props and 16 new people, all part of the free mix
- Works without either plugin, just without their items

## 1.0.0

The first version.

- 20 kinds of encounter with 128 stories: camps, signposts, waystations, soup pots, shrines, tipped wagons, balloons, traps, monster picnics and more
- Free mix: props and people drawn from categories and put together on the spot
- Signposts and gossip point to real villages, shipwrecks and ruins, and to your bed and last death
- Absurd ones are about 4 in 100, and you can change that
- Never places or breaks a block, and clears itself away after you leave
