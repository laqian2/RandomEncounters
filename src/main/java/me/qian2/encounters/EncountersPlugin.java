package me.qian2.encounters;

import me.qian2.shared.Packs;
import me.qian2.shared.AutoUpdate;
import me.qian2.shared.Chest;
import me.qian2.shared.Text;
import me.qian2.shared.Updates;
import me.qian2.encounters.api.EncounterStartEvent;
import net.md_5.bungee.api.chat.ClickEvent;
import net.md_5.bungee.api.chat.HoverEvent;
import net.md_5.bungee.api.chat.TextComponent;
import org.bukkit.Bukkit;
import org.bukkit.Location;
import org.bukkit.World;
import org.bukkit.command.Command;
import org.bukkit.command.CommandSender;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.Entity;
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.scheduler.BukkitTask;

import java.io.File;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Random;
import java.util.Set;
import java.util.logging.Level;

/** 路上奇遇。沒有人在走動時幾乎不做事：每 10 秒看一次玩家位置，場上有奇遇時才有每半秒的工作。 */
public final class EncountersPlugin extends JavaPlugin {
    /** 裝好後自己會生出來的奇遇檔。使用者刪掉的不會再長回來。 */
    private static final String[] BUILT_IN = {"mix", "camp", "wagon", "pot", "shrine", "picnic", "tiny", "door", "ice",
            "sign", "inn", "fortune", "weather", "balloon", "field", "trap", "boat", "buried", "giant", "animals", "fishing", "peddler", "nether", "piglin", "nook", "end", "ender", "small", "small_nether", "small_end", "example"};
    static final List<String> STORIES = java.util.stream.Stream.of(BUILT_IN).map(f -> "encounters/" + f + ".yml").sorted().toList();

    final Random rng = new Random();
    final List<Scene> scenes = new ArrayList<>();
    /** 每個人是從哪裡進地獄的，迷路時有人會講。只記在記憶體。 */
    final java.util.Map<java.util.UUID, Location> doors = new java.util.HashMap<>();
    Library library;
    Finds finds;
    Roam roam;
    private Compass compass;
    private YamlConfiguration advanced = new YamlConfiguration();
    private Updates updates;
    Packs packs;
    /** 內建的小攤子，新的檔案要加在這裡。 */
    static final List<String> PARTS = java.util.stream.Stream.of("shelters", "fires", "camp", "stalls", "landmarks", "scenes", "small", "nether", "end", "example").map(f -> "parts/" + f + ".yml").toList();
    static final List<String> LOOT = java.util.stream.Stream.of("stories", "fish", "small", "nether", "end", "example").map(f -> "loot/" + f + ".yml").toList();
    /** 後面的蓋過前面的，所以順序有差。 */
    static final List<String> STYLES = java.util.stream.Stream.of("overworld", "nether", "end", "example").map(f -> "styles/" + f + ".yml").toList();
    static final List<String> SHOPS = List.of("shops/road.yml", "shops/nether.yml", "shops/end.yml", "shops/absurd.yml", "shops/example.yml");
    private AutoUpdate auto;
    private BukkitTask ticking;
    private final List<double[]> kept = new ArrayList<>();
    private final List<String> keptIn = new ArrayList<>();
    private int beat;

    @Override
    public void onEnable() {
        updates = new Updates(this);
        packs = new Packs(this, updates);
        auto = new AutoUpdate(this, getFile(), this::getConfig, "encounter.admin", (to, k, a) -> Text.say(k, a));
        read();
        finds = new Finds(this);
        roam = new Roam(this);
        compass = new Compass(this);
        getServer().getPluginManager().registerEvents(compass, this);
        Bukkit.getScheduler().runTaskTimer(this, compass::tick, 60, 60);
        // 上次沒清乾淨的
        for (World w : Bukkit.getWorlds()) for (Entity e : w.getEntities()) if (stray(e)) e.remove();
        getServer().getPluginManager().registerEvents(new Touching(this), this);
        getServer().getPluginManager().registerEvents(new Chest.Guard(), this);
        Bukkit.getScheduler().runTaskTimer(this, this::often, 200, 200);
        Bukkit.getScheduler().runTaskTimer(this, auto::check, 1200, 20L * 60 * 60 * 12);
    }

    @Override
    public void onDisable() {
        Chest.closeAll();
        clear();
        if (finds != null) finds.save(true);
    }

    private void read() {
        // 1.13 以前擺設、獎品、材料各擠在一個檔案裡
        packs.move("parts.yml", y -> y, t -> "", PARTS, "parts/custom.yml", (k, a, b) -> false);
        packs.move("loot.yml", y -> y.getConfigurationSection("loot"), t -> Packs.cut(t, "loot"), LOOT, "loot/custom.yml", (k, a, b) -> false);
        packs.move("advanced.yml", y -> y.getConfigurationSection("styles"), t -> Packs.cut(t, "styles"), STYLES, "styles/custom.yml", (k, a, b) -> false);
        for (String f : List.of("config.yml", "advanced.yml", "loot.yml", "rumors.yml", "people.yml")) updates.sync(f);
        // 1.12.0 以前攤子也寫在 market.yml
        packs.move("market.yml", y -> y.getConfigurationSection("shops"), t -> Packs.cut(t, "shops"), SHOPS, "shops/custom.yml", (k, a, b) -> false);
        updates.sync("market.yml");
        packs.ship(PARTS);
        packs.ship(LOOT);
        packs.ship(STYLES);
        packs.ship(SHOPS);
        packs.ship(STORIES);
        updates.report();
        reloadConfig();
        advanced = new YamlConfiguration();
        try {
            advanced.load(new File(getDataFolder(), "advanced.yml"));
        } catch (Exception e) {
            getLogger().warning("advanced.yml 看不懂，這次先用預設值｜not valid, using defaults: " + e.getMessage());
            try (java.io.InputStreamReader in = new java.io.InputStreamReader(getResource("advanced.yml"), java.nio.charset.StandardCharsets.UTF_8)) {
                advanced = YamlConfiguration.loadConfiguration(in);
            } catch (java.io.IOException x) {
                getLogger().log(Level.WARNING, "advanced.yml", x);
            }
        }
        Text.load(getConfig().getString("language"), advanced.getConfigurationSection("messages"));
        kept.clear();
        keptIn.clear();
        for (String s : getConfig().getStringList("keep-out")) {
            try {
                String[] p = s.trim().split("\\s+");
                double[] n = Parts.numbers(p[1] + " " + p[2] + " " + p[3] + " " + p[4], 4);
                keptIn.add(p[0]);
                kept.add(new double[]{Math.min(n[0], n[2]), Math.min(n[1], n[3]), Math.max(n[0], n[2]), Math.max(n[1], n[3])});
            } catch (RuntimeException e) {
                getLogger().warning("config.yml keep-out 看不懂｜not valid: " + s);
            }
        }
        library = new Library(this);
        library.load(advanced);
        int stories = total();
        getLogger().info("奇遇 " + library.encounters.size() + " 種、" + stories + " 個故事、積木 " + library.parts.all.size() + " 件｜" + library.encounters.size() + " encounters, " + stories + " stories, " + library.parts.all.size() + " parts");
    }

    YamlConfiguration advanced() { return advanced; }

    /** 這個插件自己的東西，沒有或關掉就是 null。 */
    public org.bukkit.inventory.ItemStack item(String what) { return what != null && what.trim().equalsIgnoreCase("compass") && advanced.getBoolean("compass.enabled", true) ? compass.make() : null; }

    org.bukkit.configuration.file.FileConfiguration settings() { return getConfig(); }

    int total() {
        int n = 0;
        for (Library.Encounter e : library.encounters.values()) n += e.stories().size();
        return n;
    }

    /** 這種生物大約多寬（一半）。 */
    double bulk(org.bukkit.entity.EntityType t) {
        return switch (t) {
            case HOGLIN, ZOGLIN, STRIDER, MAGMA_CUBE, HORSE, POLAR_BEAR, SPIDER, LLAMA, CAMEL, COW, MULE, DONKEY, SHEEP, PIG -> 1.0;
            default -> 0.5;
        };
    }

    static String biome(Location l) { return l.getBlock().getBiome().getKey().getKey(); }

    // ==================== 什麼時候 ====================

    private void often() {
        if (Bukkit.getOnlinePlayers().isEmpty()) return;
        try {
            roam.check();
        } catch (RuntimeException | LinkageError e) {
            getLogger().log(Level.WARNING, "找地方時出錯，請把這段貼給作者｜Please report this", e);
        }
        if (++beat % 30 == 0) {
            finds.save(false);
            roam.clean();
        }
    }

    boolean allowed(World w) {
        List<String> l = getConfig().getStringList("worlds");
        if (!l.isEmpty()) return l.contains(w.getName());
        return switch (w.getEnvironment()) {
            case NORMAL -> true;
            case NETHER -> getConfig().getBoolean("nether", true);
            case THE_END -> getConfig().getBoolean("end", true);
            default -> false;
        };
    }

    boolean keptOut(Location at) {
        for (int i = 0; i < kept.size(); i++) {
            double[] k = kept.get(i);
            if (keptIn.get(i).equals(at.getWorld().getName()) && at.getX() >= k[0] - 8 && at.getX() <= k[2] + 8 && at.getZ() >= k[1] - 8 && at.getZ() <= k[3] + 8) return true;
        }
        return false;
    }

    /** 場上還有沒有位子，附近是不是已經有一個。 */
    boolean room(Location at) {
        if (scenes.stream().filter(s -> !s.kind.small()).count() >= Math.max(1, Math.min(12, getConfig().getInt("most-at-once", 3)))) return false;
        double far = Math.max(48, advanced.getDouble("place.apart", 160));
        for (Scene s : scenes) if (!s.kind.small() && s.center.getWorld().equals(at.getWorld()) && s.center.distanceSquared(at) < far * far) return false;
        return true;
    }

    /** 小東西還有沒有位子，會不會跟別的擠在一起。 */
    boolean spare(Location at) {
        if (scenes.stream().filter(s -> s.kind.small()).count() >= Math.max(0, Math.min(40, getConfig().getInt("small.most-at-once", 12)))) return false;
        double far = Math.max(8, advanced.getDouble("small.apart", 24));
        for (Scene s : scenes) if (s.center.getWorld().equals(at.getWorld()) && s.center.distanceSquared(at) < far * far) return false;
        return true;
    }

    Scene start(Ground.Plan plan) {
        EncounterStartEvent e = new EncounterStartEvent(plan.center().clone(), plan.kind().id(), plan.story().id());
        Bukkit.getPluginManager().callEvent(e);
        if (e.isCancelled()) return null;
        Scene s = new Scene(this, plan);
        scenes.add(s);
        if (ticking == null) ticking = Bukkit.getScheduler().runTaskTimer(this, this::tick, 10, 10);
        return s;
    }

    private void tick() {
        for (Scene s : new ArrayList<>(scenes)) {
            boolean stay = false;
            try {
                stay = s.tick();
            } catch (RuntimeException | LinkageError e) {
                getLogger().log(Level.WARNING, "奇遇 " + s.kind.id() + "." + s.story.id() + " 出錯，先收掉｜removed after an error", e);
            }
            if (!stay) {
                s.end();
                scenes.remove(s);
            }
        }
        if (scenes.isEmpty() && ticking != null) {
            ticking.cancel();
            ticking = null;
        }
    }

    private void clear() {
        for (Scene s : scenes) s.end();
        scenes.clear();
        if (ticking != null) ticking.cancel();
        ticking = null;
    }

    Scene of(Entity e) {
        if (!e.getScoreboardTags().contains(Scene.TAG)) return null;
        for (Scene s : scenes) if (s.has(e)) return s;
        return null;
    }

    /** 有我們的標記，卻不屬於任何一個正在場上的奇遇。 */
    boolean stray(Entity e) {
        if (!e.getScoreboardTags().contains(Scene.TAG)) return false;
        for (Scene s : scenes) if (s.owns(e)) return false;
        return true;
    }

    void greet(Player p) { if (p.hasPermission("encounter.admin")) Bukkit.getScheduler().runTaskLater(this, () -> { if (p.isOnline()) auto.greet(p); }, 60); }

    void left(Player p) {
        roam.forget(p.getUniqueId());
        Doings.talking.remove(p.getUniqueId());
    }

    // ==================== 指令 ====================

    private static final List<String> EVERYONE = List.of("help", "list"), ADMIN = List.of("menu", "come", "clear", "status", "reload", "update");

    @Override
    public boolean onCommand(CommandSender s, Command c, String label, String[] a) {
        String what = a.length == 0 ? "help" : a[0].toLowerCase(Locale.ROOT);
        boolean admin = s.hasPermission("encounter.admin");
        if ((ADMIN.contains(what) || what.equals("go")) && !admin) {
            Text.send(s, "no-permission");
            return true;
        }
        switch (what) {
            case "list" -> list(s);
            case "menu", "items" -> {
                if (!admin) Text.send(s, "no-permission");
                else if (!(s instanceof Player p)) Text.send(s, "players-only");
                else if (a.length > 1) new Menu(this).search(p, String.join(" ", java.util.Arrays.copyOfRange(a, 1, a.length)));
                else new Menu(this).open(p);
            }
            case "come" -> come(s, a);
            case "go" -> go(s, a);
            case "clear" -> {
                int n = scenes.size();
                clear();
                Text.send(s, "cleared", n);
            }
            case "status" -> {
                Text.send(s, "status", scenes.size());
                for (Scene x : scenes) place(s, "§7- " + Text.pick(x.kind.name()) + " · " + Text.pick(x.story.name()) + " §8" + x.center.getWorld().getName() + " " + at(x) + " (" + x.size() + ")", x);
            }
            case "reload" -> {
                Chest.closeAll();
                clear();
                read();
                Text.send(s, "reloaded", library.encounters.size(), total());
            }
            case "update" -> auto.all(s, a);
            default -> {
                for (String k : EVERYONE) help(s, k);
                if (admin) for (String k : ADMIN) help(s, k);
                page(s);
            }
        }
        return true;
    }

    private static final String PAGE = "https://github.com/laqian2/RandomEncounters";

    /** 最後一行：點了打開 GitHub 頁面。後台不能點，直接印網址。 */
    private static void page(CommandSender s) {
        if (!(s instanceof Player p)) {
            s.sendMessage(PAGE);
            return;
        }
        TextComponent t = new TextComponent(TextComponent.fromLegacyText("§b§nGitHub§r §7" + Text.say("help-github")));
        t.setClickEvent(new ClickEvent(ClickEvent.Action.OPEN_URL, PAGE));
        p.spigot().sendMessage(t);
    }

    private void help(CommandSender s, String k) {
        TextComponent t = new TextComponent(TextComponent.fromLegacyText("§e/encounter " + k + " §7" + Text.say("help-" + k)));
        t.setClickEvent(new ClickEvent(ClickEvent.Action.SUGGEST_COMMAND, "/encounter " + k));
        if (s instanceof Player p) p.spigot().sendMessage(t);
        else s.sendMessage(t.toLegacyText());
    }

    private void list(CommandSender s) {
        if (!(s instanceof Player p)) {
            Text.send(s, "players-only");
            return;
        }
        Text.send(s, "list", finds.count(p.getUniqueId()), total());
        for (Library.Encounter e : library.encounters.values()) {
            List<String> l = new ArrayList<>();
            for (Library.Story x : e.stories().values()) l.add(finds.has(p.getUniqueId(), e.id() + "." + x.id()) ? "§f" + Text.pick(x.name()) : "§8？？？");
            s.sendMessage("§e" + Text.pick(e.name()) + "§7" + Text.colon() + String.join("§7" + Text.comma(), l));
        }
    }

    void come(CommandSender s, String[] a) {
        if (!(s instanceof Player p)) {
            Text.send(s, "players-only");
            return;
        }
        String only = a.length > 1 ? a[1].toLowerCase(Locale.ROOT) : null, which = a.length > 2 ? a[2].toLowerCase(Locale.ROOT) : null;
        if (only != null && (!library.encounters.containsKey(only) || which != null && !library.encounters.get(only).stories().containsKey(which))) {
            Text.send(s, "no-such", String.join(" ", library.encounters.keySet()));
            return;
        }
        if (only != null && library.encounters.get(only).world() != Library.realm(p.getWorld())) {
            Text.send(s, "wrong-world-" + library.encounters.get(only).world().name().toLowerCase(Locale.ROOT));
            return;
        }
        Scene x = null;
        if (only != null) x = summon(p, only, which);
        // 沒指定種類時，抽到難擺的就換一種再試
        else for (int i = 0; i < 4 && x == null; i++) {
            Object[] c = roam.choose(p, biome(p.getLocation()), null, null);
            if (c == null) break;
            x = summon(p, ((Library.Encounter) c[0]).id(), ((Library.Story) c[1]).id());
        }
        if (x == null) Text.send(s, roam.builds ? "near-builds" : "no-place");
        else place(s, "§7" + Text.say("come", Text.pick(x.kind.name()), Text.pick(x.story.name()), x.center.getBlockX(), x.center.getBlockY(), x.center.getBlockZ()), x);
    }

    private static String at(Scene x) { return x.center.getBlockX() + " " + x.center.getBlockY() + " " + x.center.getBlockZ(); }

    /** 帶座標的一行。管理員點座標就傳送過去，其他人和後台只看到字。 */
    private static void place(CommandSender s, String line, Scene x) {
        String at = at(x);
        int i = line.indexOf(at);
        if (i < 0 || !(s instanceof Player p) || !p.hasPermission("encounter.admin")) {
            s.sendMessage(line);
            return;
        }
        TextComponent spot = new TextComponent(TextComponent.fromLegacyText("§f§n" + at));
        spot.setClickEvent(new ClickEvent(ClickEvent.Action.RUN_COMMAND, "/encounter go " + at));
        spot.setHoverEvent(new HoverEvent(HoverEvent.Action.SHOW_TEXT, new net.md_5.bungee.api.chat.hover.content.Text(Text.say("go-hint"))));
        TextComponent out = new TextComponent(TextComponent.fromLegacyText(line.substring(0, i)));
        out.addExtra(spot);
        // 座標後面的字接回原本的顏色
        String rest = line.substring(i + at.length());
        if (!rest.isEmpty()) out.addExtra(new TextComponent(TextComponent.fromLegacyText(org.bukkit.ChatColor.getLastColors(line.substring(0, i)) + rest)));
        p.spigot().sendMessage(out);
    }

    /** 點座標用的：只去得了還在場上的奇遇，停在旁邊站得住的地方，面向它。 */
    private void go(CommandSender s, String[] a) {
        if (!(s instanceof Player p)) {
            Text.send(s, "players-only");
            return;
        }
        String to = a.length < 4 ? "" : a[1] + " " + a[2] + " " + a[3];
        Scene x = null;
        for (Scene one : scenes) if (at(one).equals(to) && (x == null || one.center.getWorld().equals(p.getWorld()))) x = one;
        if (x == null) {
            Text.send(s, "go-gone");
            return;
        }
        Location l = Ground.beside(x.center);
        l.setDirection(x.center.toVector().subtract(l.toVector()).setY(0));
        p.teleport(l);
    }

    /** 擺設的顯示距離倍數。 */
    double view() { return Math.max(0.2, Math.min(2, advanced().getDouble("view-range", 0.8))); }

    /** 在玩家附近放一個。只放在擺得下的地方，找不到就是 null。 */
    Scene summon(Player p, String only, String which) {
        Ground.Plan plan = roam.find(p, 0, only, which, 9, 30);
        return plan == null ? null : start(plan);
    }

    @Override
    public List<String> onTabComplete(CommandSender s, Command c, String label, String[] a) {
        Set<String> out = new HashSet<>();
        boolean admin = s.hasPermission("encounter.admin");
        if (a.length == 1) {
            out.addAll(EVERYONE);
            if (admin) out.addAll(ADMIN);
        } else if (admin && a[0].equalsIgnoreCase("come")) {
            if (a.length == 2) for (Library.Encounter e : library.encounters.values()) {
                // 只列出這個世界叫得出來的
                if (!(s instanceof Player p) || e.world() == Library.realm(p.getWorld())) out.add(e.id());
            }
            else if (a.length == 3 && library.encounters.containsKey(a[1].toLowerCase(Locale.ROOT))) out.addAll(library.encounters.get(a[1].toLowerCase(Locale.ROOT)).stories().keySet());
        }
        String typed = a[a.length - 1].toLowerCase(Locale.ROOT);
        return out.stream().filter(x -> x.startsWith(typed)).sorted().toList();
    }
}
