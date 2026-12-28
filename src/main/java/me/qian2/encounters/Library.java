package me.qian2.encounters;

import me.qian2.shared.Text;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.World;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.EntityType;
import org.bukkit.inventory.ItemStack;

import java.io.File;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import java.util.regex.Pattern;

/** 所有內容：積木、奇遇、獎品、布色。全部從設定檔讀，讀一次就留著。 */
final class Library {
    /** 一個要擺東西的位置。parts 隨機挑一件，chance 不到 100 的擺不下就算了。 */
    record Slot(List<String> parts, double x, double z, double yaw, double pitch, double roll, double chance) {}

    /** 從 parts 挑幾件不重複的，放到 places 裡隨機的位置。 */
    record Scatter(int least, int most, List<String> parts, List<double[]> places) {}

    /** 奇遇裡的人或怪物。calm 是沒被惹怒前不會動。 */
    record Npc(EntityType type, double x, double z, double yaw, double up, String name, List<String> lines, List<String> trades, String hat, String hand, String job, double scale, boolean baby, boolean hostile, boolean gossip, boolean caged, String pool, double chance, List<Pattern> biomes, String shop) {}

    record Story(String id, String name, double weight, boolean absurd, boolean danger, String when, List<Pattern> biomes, List<Slot> slots, List<Scatter> scatters, List<Npc> npcs,
                 List<String> see, Map<String, List<String>> lines, String gift, List<Heard> hear, String near, Set<Material> on, String hint) {}

    /** 遠遠就聽得到的聲音：一次響 least~most 下，中間停 from~to 秒。 */
    record Heard(String sound, double low, double high, int least, int most, int from, int to) {}

    record Encounter(String id, String name, double weight, List<Pattern> biomes, List<Pattern> notIn, boolean ice, int radius, Map<String, Story> stories, World.Environment world, Material icon, boolean tight, boolean small) {}

    record Style(List<Pattern> biomes, Map<String, List<String>> blocks) {}

    record Drop(String item, int least, int most, double weight) {}

    record Table(int least, int most, List<Drop> drops) {}

    /** 湯或供品：放進什麼會怎樣。 */
    record Taste(String id, String name, Set<Material> items, List<String> effects, String say, String color) {}

    final Parts parts = new Parts();
    final Map<String, Encounter> encounters = new LinkedHashMap<>();
    final List<Style> styles = new ArrayList<>();
    final Map<String, Table> loot = new HashMap<>();
    final Map<String, Taste> soups = new LinkedHashMap<>(), offerings = new LinkedHashMap<>(), needs = new LinkedHashMap<>();
    Rumors rumors;
    Market market;
    final Map<String, List<Npc>> people = new HashMap<>();
    final Map<String, List<List<String>>> books = new HashMap<>();
    final Set<Material> ground = new HashSet<>(), wild = new HashSet<>(), iceGround = new HashSet<>(), netherGround = new HashSet<>(), netherWild = new HashSet<>(), endGround = new HashSet<>(), endWild = new HashSet<>();
    private final EncountersPlugin plugin;

    Library(EncountersPlugin plugin) { this.plugin = plugin; }

    void load(YamlConfiguration advanced) {
        File dir = plugin.getDataFolder();
        parts.load(plugin.packs.read("parts", EncountersPlugin.PARTS, null), plugin.getLogger());
        materials(advanced.getStringList("ground"), ground);
        materials(advanced.getStringList("ice-ground"), iceGround);
        materials(advanced.getStringList("wild-blocks"), wild);
        wild.addAll(ground);
        wild.addAll(iceGround);
        materials(advanced.getStringList("nether-ground"), netherGround);
        materials(advanced.getStringList("nether-wild-blocks"), netherWild);
        netherWild.addAll(netherGround);
        materials(advanced.getStringList("end-ground"), endGround);
        materials(advanced.getStringList("end-wild-blocks"), endWild);
        endWild.addAll(endGround);
        for (me.qian2.shared.Packs.Entry e : plugin.packs.read("styles", EncountersPlugin.STYLES, null).values()) {
            String id = e.id();
            ConfigurationSection c = e.s();
            Map<String, List<String>> b = new HashMap<>();
            for (String k : c.getKeys(false)) if (!k.equals("biomes")) {
                List<String> good = new ArrayList<>();
                for (String s : c.getStringList(k)) {
                    try {
                        Bukkit.createBlockData("minecraft:" + s);
                        good.add(s);
                    } catch (IllegalArgumentException x) {
                        warn(e.file() + " " + id + "." + k, s);
                    }
                }
                if (!good.isEmpty()) b.put(k, good);
            }
            styles.add(new Style(patterns(c.getStringList("biomes")), b));
        }
        YamlConfiguration l = YamlConfiguration.loadConfiguration(new File(dir, "loot.yml"));
        for (me.qian2.shared.Packs.Entry f : plugin.packs.read("loot", EncountersPlugin.LOOT, null).values()) {
            String id = f.id();
            ConfigurationSection c = f.s();
            int[] n = range(c.getString("rolls", "1"));
            List<Drop> drops = new ArrayList<>();
            for (String s : c.getStringList("items")) {
                try {
                    drops.add(drop(s));
                } catch (RuntimeException e) {
                    warn(f.file() + " " + id, s);
                }
            }
            loot.put(id, new Table(n[0], n[1], drops));
        }
        each(l, "soups", (id, c) -> soups.put(id, taste(id, c)));
        each(l, "offerings", (id, c) -> offerings.put(id, taste(id, c)));
        each(l, "needs", (id, c) -> needs.put(id, taste(id, c)));
        rumors = new Rumors(plugin, YamlConfiguration.loadConfiguration(new File(dir, "rumors.yml")));
        market = new Market(plugin, YamlConfiguration.loadConfiguration(new File(dir, "market.yml")), plugin.packs.read("shops", EncountersPlugin.SHOPS, null));
        ConfigurationSection bs = l.getConfigurationSection("books");
        if (bs != null) for (String id : bs.getKeys(false)) {
            List<List<String>> all = new ArrayList<>();
            for (Object o : bs.getList(id, List.of())) if (o instanceof List<?> p && !p.isEmpty()) all.add(p.stream().map(String::valueOf).toList());
            books.put(id, all);
        }
        YamlConfiguration pe = YamlConfiguration.loadConfiguration(new File(dir, "people.yml"));
        for (String pool : pe.getKeys(false)) {
            List<Npc> all = new ArrayList<>();
            for (Map<?, ?> m : pe.getMapList(pool)) {
                try {
                    all.add(npc(m));
                } catch (RuntimeException e) {
                    warn("people.yml " + pool, String.valueOf(m.get("name")));
                }
            }
            people.put(pool, all);
        }
        for (String n : plugin.packs.files("encounters", EncountersPlugin.STORIES)) {
            File f = new File(plugin.getDataFolder(), n);
            String id = f.getName().replace(".yml", "").toLowerCase(Locale.ROOT);
            try {
                YamlConfiguration y = new YamlConfiguration();
                y.load(f);
                if (!y.getBoolean("enabled", true)) continue;
                Encounter e = encounter(id, y);
                if (!e.stories.isEmpty()) encounters.put(id, e);
            } catch (Exception e) {
                warn(n, String.valueOf(e.getMessage()));
            }
        }
    }

    private interface Reader { void read(String id, ConfigurationSection c); }

    private void each(ConfigurationSection y, String key, Reader r) {
        ConfigurationSection s = y.getConfigurationSection(key);
        if (s == null) return;
        for (String id : s.getKeys(false)) {
            try {
                r.read(id, s.getConfigurationSection(id));
            } catch (RuntimeException e) {
                warn(key + "." + id, String.valueOf(e.getMessage()));
            }
        }
    }

    private void warn(String where, String what) { plugin.getLogger().warning(where + " 看不懂，先略過｜skipped, not valid: " + what); }

    private void materials(List<String> names, Set<Material> out) {
        for (String n : names) {
            if (n.contains("*")) {
                Pattern p = Pattern.compile(n.toUpperCase(Locale.ROOT).replace("*", ".*"));
                for (Material m : Material.values()) if (!m.name().startsWith("LEGACY_") && p.matcher(m.name()).matches()) out.add(m);
            } else {
                Material m = Material.matchMaterial(n);
                // 舊版沒有的材料不用吵
                if (m != null) out.add(m);
            }
        }
    }

    private Taste taste(String id, ConfigurationSection c) {
        Set<Material> m = new HashSet<>();
        materials(c.getStringList("items"), m);
        List<String> effects = new ArrayList<>();
        for (String e : c.getStringList("effects")) {
            if (Doings.effect(e) == null) warn(id, e);
            else effects.add(e);
        }
        return new Taste(id, c.getString("name", id), m, effects, c.getString("say", ""), c.getString("color", "orange_terracotta"));
    }

    static int[] range(String s) {
        String[] p = s.trim().split("-");
        int a = Math.max(0, Math.min(64, Integer.parseInt(p[0].trim()))), b = p.length > 1 ? Math.max(a, Math.min(64, Integer.parseInt(p[1].trim()))) : a;
        return new int[]{a, b};
    }

    /** 「數量 物品 *權重」，例如 1-3 bread *4。 */
    private static Drop drop(String s) {
        String t = s.trim();
        double w = 1;
        int star = t.lastIndexOf(" *");
        if (star > 0) {
            w = Double.parseDouble(t.substring(star + 2));
            t = t.substring(0, star).trim();
        }
        int gap = t.indexOf(' ');
        int[] n = range(t.substring(0, gap));
        String item = t.substring(gap + 1).trim();
        if (!Doings.special(item)) stack(item, 1);
        return new Drop(item, n[0], n[1], w);
    }

    private static final Pattern BOTH = Pattern.compile("\"([^\"]*\\|[^\"]*)\"");

    /** 物品名稱也可以寫「中文 | English」。 */
    static ItemStack stack(String item, int amount) {
        if (item.indexOf('|') >= 0) item = BOTH.matcher(item).replaceAll(m -> java.util.regex.Matcher.quoteReplacement("\"" + Text.pick(m.group(1)) + "\""));
        ItemStack i = Bukkit.getItemFactory().createItemStack(item.contains(":") && !item.contains("[") ? item : "minecraft:" + item);
        i.setAmount(Math.max(1, Math.min(i.getMaxStackSize(), amount)));
        return i;
    }

    private static List<Pattern> patterns(List<String> l) { return l.stream().map(s -> Pattern.compile(s.toLowerCase(Locale.ROOT))).toList(); }

    static boolean any(List<Pattern> l, String biome) {
        for (Pattern p : l) if (p.matcher(biome).matches()) return true;
        return false;
    }

    private static final Pattern HEARD = Pattern.compile("([a-z0-9_.:]+)\\s+([0-9.]+)(?:[~-]([0-9.]+))?\\s+(\\d+)(?:[~-](\\d+))?\\s+(\\d+)(?:[~-](\\d+))?");

    /** 「聲音 音高 幾下 停幾秒」，看不懂的那行略過。 */
    private List<Heard> heard(String where, List<String> l) {
        List<Heard> out = new ArrayList<>();
        for (String s : l) {
            java.util.regex.Matcher m = HEARD.matcher(s.trim());
            if (!m.matches()) {
                plugin.getLogger().warning(where + " hear 看不懂，略過｜not valid, skipped: " + s);
                continue;
            }
            double low = Double.parseDouble(m.group(2));
            int least = Integer.parseInt(m.group(4)), from = Math.max(2, Integer.parseInt(m.group(6)));
            out.add(new Heard(m.group(1), low, m.group(3) == null ? low : Math.max(low, Double.parseDouble(m.group(3))), Math.max(1, least),
                    Math.min(12, m.group(5) == null ? Math.max(1, least) : Math.max(1, Integer.parseInt(m.group(5)))), from, m.group(7) == null ? from : Math.max(from, Integer.parseInt(m.group(7)))));
        }
        return out;
    }

    private Encounter encounter(String id, YamlConfiguration y) {
        List<Slot> base = slots(y.getStringList("layout"));
        List<Scatter> scatter = scatters(y.getMapList("scatter"));
        Map<String, Story> stories = new LinkedHashMap<>();
        each(y, "stories", (k, c) -> {
            // 要搭配別的插件才說得通的故事，沒裝就當作沒有
            if (!c.getBoolean("enabled", true)) return;
            if (c.contains("plugin") && !Friends.here(c.getString("plugin"))) return;
            List<Slot> s = new ArrayList<>(c.contains("layout") ? slots(c.getStringList("layout")) : base);
            s.addAll(slots(c.getStringList("extra")));
            List<Npc> npcs = new ArrayList<>();
            for (Map<?, ?> m : c.getMapList("npcs")) npcs.add(npc(m));
            Map<String, List<String>> lines = new HashMap<>();
            ConfigurationSection ls = c.getConfigurationSection("lines");
            if (ls != null) for (String q : ls.getKeys(false)) lines.put(q, ls.getStringList(q));
            String near = c.getString("near", "").trim().toLowerCase(Locale.ROOT);
            if (!near.isEmpty() && !near.equals("water") && !near.equals("tree")) throw new IllegalArgumentException("near: " + near);
            Set<Material> on = new HashSet<>();
            materials(c.getStringList("on"), on);
            stories.put(k, new Story(k, c.getString("name", k), Math.max(0, c.getDouble("weight", 10)), c.getBoolean("absurd"), c.getBoolean("danger"), c.getString("when", "any"), patterns(c.getStringList("biomes")), s,
                    c.contains("scatter") ? scatters(c.getMapList("scatter")) : scatter, npcs, c.getStringList("see"), lines, c.getString("gift"), heard(id + "." + k, c.getStringList("hear")), near, on, c.getString("hint")));
        });
        return new Encounter(id, y.getString("name", id), Math.max(0, y.getDouble("weight", 10)), patterns(y.getStringList("biomes")), patterns(y.getStringList("not-in")), "ice".equals(y.getString("ground")),
                Math.max(1, Math.min(8, y.getInt("radius", 5))), stories, realm(y.getString("world", "overworld")), Material.matchMaterial(y.getString("icon", "")), y.getBoolean("tight"), y.getBoolean("small"));
    }

    /** 奇遇檔的 world：overworld、nether、end。 */
    static World.Environment realm(String s) {
        return switch (s.trim().toLowerCase(Locale.ROOT)) {
            case "nether" -> World.Environment.NETHER;
            case "end" -> World.Environment.THE_END;
            case "overworld" -> World.Environment.NORMAL;
            default -> throw new IllegalArgumentException("world: " + s);
        };
    }

    /** 自訂的世界當成主世界。 */
    static World.Environment realm(World w) { return w.getEnvironment() == World.Environment.NETHER || w.getEnvironment() == World.Environment.THE_END ? w.getEnvironment() : World.Environment.NORMAL; }

    private List<String> known(String names) {
        List<String> out = new ArrayList<>();
        for (String n : names.trim().split("\\s*/\\s*")) {
            if (n.startsWith("#")) {
                // 整個分類：新的積木貼上分類就會自動出現
                for (Parts.Part p : parts.all.values()) if (p.kinds().contains(n.substring(1))) out.add(p.id());
                java.util.Collections.sort(out);
                if (out.isEmpty()) warn("parts", "沒有分類 " + n + "｜no kind called " + n);
            } else if (parts.all.containsKey(n)) out.add(n);
            else warn("parts", "沒有 " + n + "｜no part called " + n);
        }
        return out;
    }

    /** 「積木/積木 @ x z 朝向 [前傾 側傾] 機率%」 */
    private List<Slot> slots(List<String> l) {
        List<Slot> out = new ArrayList<>();
        for (String s : l) {
            String[] p = s.split("@");
            String r = p[1].trim();
            double chance = 100;
            if (r.endsWith("%")) {
                int g = r.lastIndexOf(' ');
                chance = Double.parseDouble(r.substring(g + 1, r.length() - 1));
                r = r.substring(0, g);
            }
            double[] n = Parts.numbers(r, 2);
            List<String> names = known(p[0]);
            if (names.isEmpty()) continue;
            out.add(new Slot(names, n[0], n[1], n.length > 2 ? n[2] : 0, n.length > 4 ? n[3] : 0, n.length > 4 ? n[4] : 0, chance));
        }
        return out;
    }

    private List<Scatter> scatters(List<Map<?, ?>> l) {
        List<Scatter> out = new ArrayList<>();
        for (Map<?, ?> m : l) {
            int[] n = range(String.valueOf(m.get("pick")));
            List<double[]> at = new ArrayList<>();
            if (m.get("places") instanceof List<?> ps) for (Object o : ps) at.add(Parts.numbers(String.valueOf(o), 3));
            out.add(new Scatter(n[0], n[1], known(String.valueOf(m.get("parts"))), at));
        }
        return out;
    }

    private static List<String> strings(Object o) { return o instanceof List<?> l ? l.stream().map(String::valueOf).toList() : o == null ? List.of() : List.of(String.valueOf(o)); }

    private static double chance(Map<?, ?> m) { return m.get("chance") instanceof Number n ? n.doubleValue() : 100; }

    private Npc npc(Map<?, ?> m) {
        if (m.get("pool") != null) {
            double[] at = Parts.numbers(String.valueOf(m.get("at")), 3);
            return new Npc(null, at[0], at[1], at[2], at.length > 3 ? at[3] : 0, null, List.of(), List.of(), null, null, null, 1, false, false, false, false, String.valueOf(m.get("pool")), chance(m), List.of(), null);
        }
        EntityType t = EntityType.valueOf(String.valueOf(m.get("mob")).toUpperCase(Locale.ROOT));
        if (!t.isAlive() || t == EntityType.PLAYER) throw new IllegalArgumentException(t.name());
        double[] at = Parts.numbers(m.get("at") == null ? "0 0 0" : String.valueOf(m.get("at")), 3);
        for (String s : strings(m.get("trades"))) Doings.trade(s);
        String hat = m.get("hat") == null ? null : String.valueOf(m.get("hat")), hand = m.get("hand") == null ? null : String.valueOf(m.get("hand"));
        if (hat != null) stack(hat, 1);
        if (hand != null) stack(hand, 1);
        return new Npc(t, at[0], at[1], at[2], at.length > 3 ? at[3] : 0, m.get("name") == null ? null : String.valueOf(m.get("name")), strings(m.get("lines")), strings(m.get("trades")), hat, hand, m.get("job") == null ? null : String.valueOf(m.get("job")),
                m.get("scale") instanceof Number n ? Math.max(0.1, Math.min(4, n.doubleValue())) : 1, Boolean.TRUE.equals(m.get("baby")), Boolean.TRUE.equals(m.get("hostile")), Boolean.TRUE.equals(m.get("gossip")), Boolean.TRUE.equals(m.get("caged")), null, chance(m), patterns(strings(m.get("biomes"))), m.get("shop") == null ? null : String.valueOf(m.get("shop")));
    }

    /** 這個生態域的材料，每一種隨機挑一個，整個場景用同一套。 */
    Map<String, String> style(String biome, Random rng) {
        Map<String, String> out = new HashMap<>(Map.of("stone", "stone", "stone2", "cobblestone", "soil", "coarse_dirt"));
        out.putAll(Map.of("cloth", "green_terracotta", "trim", "white_terracotta", "post", "stripped_spruce_log", "plank", "spruce_planks", "dark", "dark_oak_planks", "log", "spruce_log", "leaf", "oak_leaves", "soup", "orange_terracotta"));
        for (Style s : styles) if (s.biomes.isEmpty() || any(s.biomes, biome)) s.blocks.forEach((k, v) -> out.put(k, v.get(rng.nextInt(v.size()))));
        return out;
    }

    /** 從池子裡抽一個適合這裡、還沒來過的人；沒有就是 null。 */
    Npc someone(Npc slot, String biome, List<Npc> here, Random rng) {
        List<Npc> l = new ArrayList<>(people.getOrDefault(slot.pool, List.of()));
        l.removeIf(n -> !n.biomes.isEmpty() && !any(n.biomes, biome) || here.stream().anyMatch(h -> java.util.Objects.equals(h.name, n.name)));
        if (l.isEmpty()) return null;
        // 只有這種地方才有的人，優先出現
        List<Npc> local = l.stream().filter(n -> !n.biomes.isEmpty()).toList();
        Npc n = !local.isEmpty() && rng.nextInt(3) == 0 ? pick(local, rng) : pick(l, rng);
        return new Npc(n.type, slot.x, slot.z, slot.yaw, slot.up, n.name, n.lines, n.trades, n.hat, n.hand, n.job, n.scale, n.baby, n.hostile, n.gossip, n.caged, null, 100, List.of(), n.shop);
    }

    static <T> T pick(List<T> l, Random r) { return l.get(r.nextInt(l.size())); }
}
