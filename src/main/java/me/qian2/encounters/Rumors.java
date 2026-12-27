package me.qian2.encounters;

import me.qian2.shared.Text;
import org.bukkit.Bukkit;
import org.bukkit.Location;
import org.bukkit.NamespacedKey;
import org.bukkit.Registry;
import org.bukkit.World;
import org.bukkit.block.Biome;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.Player;
import org.bukkit.util.BiomeSearchResult;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Locale;
import java.util.Random;

/**
 * 八卦：附近真的有什麼、在哪個方向。結構位置照原版的算法用世界種子算出來，生態域只問地形雜訊，
 * 兩種都不載入也不生成區塊。伺服器自己的「找結構」最慢會卡一秒多，所以不用。
 */
final class Rumors {
    /** 一種結構的擺放規則，數字和原版資料包裡的一樣。 */
    private record Place(String name, int spacing, int separation, int salt, String spigot, boolean triangular, int y, int around, Biome[] biomes, List<String> say, World.Environment world, int[] share) {}

    /** 一種值得去的地方。 */
    private record Land(String name, Biome[] biomes, List<String> say, World.Environment world) {}

    /** 一則打聽到的消息。 */
    record Hint(String name, String say, Location at) {}

    private final EncountersPlugin plugin;
    private final List<Place> places = new ArrayList<>();
    private final List<Land> lands = new ArrayList<>();
    private final java.util.Map<World.Environment, List<String>> nonsense = new java.util.EnumMap<>(World.Environment.class);
    private List<String> anchor = List.of(), bed = List.of(), grave = List.of(), spawn = List.of(), other = List.of(), caravan = List.of(), camped = List.of(), door = List.of(), island = List.of();

    Rumors(EncountersPlugin plugin, YamlConfiguration y) {
        this.plugin = plugin;
        each(y, "places", (id, c) -> {
            int spacing = c.getInt("spacing"), separation = c.getInt("separation");
            if (spacing < 1 || separation < 0 || separation >= spacing) throw new IllegalArgumentException("spacing");
            places.add(new Place(c.getString("name", id), spacing, separation, c.getInt("salt"), c.getString("spigot-seed"), c.getBoolean("triangular"), c.getInt("y", 72), Math.max(0, Math.min(128, c.getInt("around", 20))), biomes(c), c.getStringList("say"), Library.realm(c.getString("world", "overworld")), share(c.getString("share"))));
        });
        each(y, "lands", (id, c) -> lands.add(new Land(c.getString("name", id), biomes(c), c.getStringList("say"), Library.realm(c.getString("world", "overworld")))));
        nonsense.put(World.Environment.NORMAL, y.getStringList("nonsense"));
        nonsense.put(World.Environment.NETHER, y.getStringList("nonsense-nether"));
        nonsense.put(World.Environment.THE_END, y.getStringList("nonsense-end"));
        anchor = y.getStringList("anchor");
        bed = y.getStringList("bed");
        grave = y.getStringList("grave");
        spawn = y.getStringList("spawn");
        other = y.getStringList("other");
        caravan = y.getStringList("caravan");
        camped = y.getStringList("caravan-camped");
        door = y.getStringList("door");
        island = y.getStringList("island");
    }

    /** 最近講過的句子，免得一直聽到同一句。 */
    private final java.util.ArrayDeque<String> told = new java.util.ArrayDeque<>();

    /** 挑一句最近沒講過的。全部都講過就挑最久以前的那句。 */
    private String fresh(List<String> l) {
        List<String> left = new ArrayList<>(l);
        left.removeAll(told);
        String s = left.isEmpty() ? told.stream().filter(l::contains).findFirst().orElse(l.get(0)) : Library.pick(left, plugin.rng);
        told.remove(s);
        told.addLast(s);
        if (told.size() > 80) told.removeFirst();
        return s;
    }

    private interface Reader { void read(String id, ConfigurationSection c); }

    private void each(YamlConfiguration y, String key, Reader r) {
        ConfigurationSection s = y.getConfigurationSection(key);
        if (s == null) return;
        for (String id : s.getKeys(false)) {
            try {
                r.read(id, s.getConfigurationSection(id));
            } catch (RuntimeException e) {
                plugin.getLogger().warning("rumors.yml 的 " + id + " 看不懂，先略過｜skipped, not valid: " + e.getMessage());
            }
        }
    }

    private static Biome[] biomes(ConfigurationSection c) {
        List<Biome> out = new ArrayList<>();
        for (String s : c.getStringList("biomes")) {
            NamespacedKey k = NamespacedKey.fromString(s.toLowerCase(Locale.ROOT));
            Biome b = k == null ? null : Registry.BIOME.get(k);
            if (b != null) out.add(b);
        }
        if (out.isEmpty()) throw new IllegalArgumentException("biomes");
        return out.toArray(new Biome[0]);
    }

    /** 要去打聽的事，順序隨機。每一件都很快，但還是一次只做一件。 */
    List<Object> topics(World w, Random rng) {
        World.Environment e = Library.realm(w);
        List<Object> l = new ArrayList<>(places.stream().filter(p -> p.world == e).toList()), m = new ArrayList<>(lands.stream().filter(p -> p.world == e).toList());
        Collections.shuffle(l, rng);
        Collections.shuffle(m, rng);
        // 結構比較有用，先問
        for (int i = 0; i < m.size(); i++) l.add(Math.min(l.size(), 3 + i * 3), m.get(i));
        return l;
    }

    /** 沒有就是 null。 */
    Hint ask(Object topic, Location from) {
        double far = Math.max(200, plugin.advanced().getDouble("rumors.farthest", 1400));
        Location at = null;
        String name;
        List<String> say;
        if (topic instanceof Place p) {
            at = nearest(p, from, far);
            name = p.name;
            say = p.say;
        } else {
            Land l = (Land) topic;
            BiomeSearchResult r = from.getWorld().locateNearestBiome(from, (int) Math.min(far, 1024), 128, 512, l.biomes);
            if (r != null) at = r.getLocation();
            name = l.name;
            say = l.say;
        }
        // 就在腳邊的不用人家講
        if (at == null || flat(at, from) < 90 || say.isEmpty()) return null;
        return new Hint(name, fresh(say), at);
    }

    private Location nearest(Place p, Location from, double far) {
        World w = from.getWorld();
        int salt = p.salt;
        if (p.spigot != null) {
            YamlConfiguration s = Bukkit.spigot().getConfig();
            salt = s.getInt("world-settings." + w.getName() + "." + p.spigot, s.getInt("world-settings.default." + p.spigot, salt));
        }
        int rx = Math.floorDiv(from.getBlockX() >> 4, p.spacing), rz = Math.floorDiv(from.getBlockZ() >> 4, p.spacing), reach = (int) Math.max(1, Math.min(4, Math.ceil(far / 16 / p.spacing)));
        List<Location> found = new ArrayList<>();
        for (int x = rx - reach; x <= rx + reach; x++) for (int z = rz - reach; z <= rz + reach; z++) {
            // 和原版一樣：每一大格用種子決定結構落在哪個區塊
            Random r = new Random(x * 341873128712L + z * 132897987541L + w.getSeed() + salt);
            int k = p.spacing - p.separation;
            int dx = p.triangular ? (r.nextInt(k) + r.nextInt(k)) / 2 : r.nextInt(k), dz = p.triangular ? (r.nextInt(k) + r.nextInt(k)) / 2 : r.nextInt(k);
            Location l = new Location(w, (x * p.spacing + dx) * 16 + 8, p.y, (z * p.spacing + dz) * 16 + 8);
            if (flat(l, from) <= far) found.add(l);
        }
        found.sort(java.util.Comparator.comparingDouble(l -> flat(l, from)));
        for (Location l : found) if (fits(l, p) && chosen(l, p)) return l;
        return null;
    }

    /** 「前面的 自己的 總共的」：同一個位置只會有其中一種時，自己抽到的範圍。 */
    private static int[] share(String s) {
        if (s == null) return null;
        String[] p = s.trim().split("\\s+");
        int[] n = {Integer.parseInt(p[0]), Integer.parseInt(p[1]), Integer.parseInt(p[2])};
        if (n[0] < 0 || n[1] < 1 || n[2] < n[0] + n[1]) throw new IllegalArgumentException("share");
        return n;
    }

    /** 地獄要塞和堡壘遺蹟搶同一個位置，照原版的算法看這次輪到誰。 */
    private static boolean chosen(Location l, Place p) {
        if (p.share == null) return true;
        long seed = l.getWorld().getSeed();
        Random r = new Random(seed);
        long a = r.nextLong(), b = r.nextLong();
        r.setSeed((l.getBlockX() >> 4) * a ^ (l.getBlockZ() >> 4) * b ^ seed);
        int n = r.nextInt(p.share[2]);
        return n >= p.share[0] && n < p.share[0] + p.share[1];
    }

    /** 生態域對了才會有。有些結構地勢太低就不會生成，所以四周也要是同樣的生態域。 */
    private static boolean fits(Location l, Place p) {
        if (!in(l, p.biomes)) return false;
        if (p.around > 0) for (int i = 0; i < 8; i++) {
            double a = i * Math.PI / 4;
            if (!in(l.clone().add(Math.cos(a) * p.around, 0, Math.sin(a) * p.around), p.biomes)) return false;
        }
        return true;
    }

    private static boolean in(Location l, Biome[] b) { return l.getWorld().locateNearestBiome(l, 1, 1, 1024, b) != null; }

    static double flat(Location a, Location b) { return Math.hypot(a.getX() - b.getX(), a.getZ() - b.getZ()); }

    /** 只有這位玩家才在意的：上次死在哪、床在哪、附近別的奇遇。 */
    List<Hint> personal(Player p, Scene here) {
        List<Hint> out = new ArrayList<>();
        Location me = p.getLocation(), g = p.getLastDeathLocation(), b = p.getRespawnLocation();
        if (g != null && near(g, me, 3000) && !grave.isEmpty()) out.add(new Hint("", fresh(grave), g));
        World.Environment e = Library.realm(me.getWorld());
        // 地獄裡的重生點是重生錨，不能說成床
        List<String> home = e == World.Environment.NETHER ? anchor : bed;
        if (b != null && near(b, me, 20000) && !home.isEmpty()) out.add(new Hint("", fresh(home), b));
        else if (e == World.Environment.NORMAL && near(me.getWorld().getSpawnLocation(), me, 20000) && !spawn.isEmpty()) out.add(new Hint("", fresh(spawn), me.getWorld().getSpawnLocation()));
        Location in = plugin.doors.get(p.getUniqueId());
        if (in != null && near(in, me, 20000) && !door.isEmpty() && Library.realm(me.getWorld()) == World.Environment.NETHER) out.add(new Hint("", fresh(door), in));
        Location mid = new Location(me.getWorld(), 0, 64, 0);
        if (Library.realm(me.getWorld()) == World.Environment.THE_END && near(mid, me, 20000) && !island.isEmpty()) out.add(new Hint("", fresh(island), mid));
        for (Scene s : plugin.scenes) if (s != here && !s.kind.small() && near(s.center, me, 700) && !other.isEmpty()) out.add(new Hint(s.kind.name(), fresh(other), s.center));
        // 商團不管多遠都查得到位置，太遠的就不講了
        if (!caravan.isEmpty() || !camped.isEmpty()) for (Friends.Caravan c : Friends.caravans()) {
            List<String> say = c.camped() ? camped : caravan;
            if (!say.isEmpty() && near(c.at(), me, 1400)) out.add(new Hint(c.goal(), fresh(say), c.at()));
        }
        return out;
    }

    private static boolean near(Location a, Location b, double far) { return a.getWorld() != null && a.getWorld().equals(b.getWorld()) && flat(a, b) > 60 && flat(a, b) < far; }

    /** 沒消息時的廢話，只講這個世界的。這個世界沒有寫就不說話。 */
    String joke(World w) {
        List<String> l = nonsense.getOrDefault(Library.realm(w), List.of());
        return l.isEmpty() ? null : Text.pick(fresh(l));
    }

    /** 距離只講個大概：五十格為單位。 */
    static int about(double d) { return Math.max(50, (int) Math.round(d / 50) * 50); }

    static String direction(Location from, Location to) {
        int i = Math.floorMod((int) Math.round(Math.toDegrees(Math.atan2(to.getX() - from.getX(), -(to.getZ() - from.getZ()))) / 45), 8);
        return Text.say("dir-" + i);
    }

    static String tell(Hint h, Location from) {
        return Text.pick(h.say).replace("{dir}", direction(from, h.at)).replace("{far}", String.valueOf(about(flat(from, h.at)))).replace("{name}", Text.pick(h.name));
    }
}
