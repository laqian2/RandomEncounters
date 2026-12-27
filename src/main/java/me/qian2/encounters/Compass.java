package me.qian2.encounters;

import me.qian2.shared.Text;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.World;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.player.PlayerItemHeldEvent;
import org.bukkit.event.player.PlayerSwapHandItemsEvent;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.PlayerInventory;
import org.bukkit.inventory.meta.CompassMeta;
import org.bukkit.persistence.PersistentDataContainer;
import org.bukkit.persistence.PersistentDataType;

import java.util.List;

/**
 * 奇遇羅盤：拿在手上，指針會帶你去下一個奇遇。本體是原版指南針，方向用磁石的組件，拔掉插件還是指南針。
 * 目標記在物品上。先在遠處挑一個方向，走近了才照平常的規則在沒人看到的地方擺出來。
 */
final class Compass implements Listener {
    private static final NamespacedKey LEFT = NamespacedKey.fromString("randomencounters:compass"), GOAL = NamespacedKey.fromString("randomencounters:goal");
    /** 走到這麼近算找到；離開這麼遠才指下一個。 */
    private static final double THERE = 14, GONE = 40;

    /** met 0 還沒擺出來，1 已經在那裡，2 去過了。px、pz 是上一個去過的，不會再帶去同一處。 */
    private record Goal(String world, int x, int z, int met, int px, int pz) {
        static Goal read(String s) {
            if (s == null) return null;
            try {
                String[] p = s.split(";");
                return new Goal(p[0], Integer.parseInt(p[1]), Integer.parseInt(p[2]), Integer.parseInt(p[3]), Integer.parseInt(p[4]), Integer.parseInt(p[5]));
            } catch (RuntimeException e) {
                return null;
            }
        }

        String text() { return world + ";" + x + ";" + z + ";" + met + ";" + px + ";" + pz; }

        double far(Location l) { return Math.hypot(l.getX() - x, l.getZ() - z); }
    }

    private final EncountersPlugin plugin;

    Compass(EncountersPlugin plugin) { this.plugin = plugin; }

    private int uses() { return Math.max(1, Math.min(99, plugin.advanced().getInt("compass.uses", 3))); }

    ItemStack make() {
        ItemStack i = new ItemStack(Material.COMPASS);
        CompassMeta m = (CompassMeta) i.getItemMeta();
        m.setDisplayName("§r§e" + Text.say("compass-name"));
        m.setMaxStackSize(1);
        m.getPersistentDataContainer().set(LEFT, PersistentDataType.INTEGER, uses());
        lore(m, uses());
        i.setItemMeta(m);
        return i;
    }

    private static void lore(CompassMeta m, int left) { m.setLore(List.of("§7" + Text.say("compass-lore"), "§7" + Text.say("compass-left", left))); }

    private static boolean ours(ItemStack i) {
        return i != null && i.getType() == Material.COMPASS && i.hasItemMeta() && i.getItemMeta().getPersistentDataContainer().has(LEFT, PersistentDataType.INTEGER);
    }

    @EventHandler(ignoreCancelled = true, priority = EventPriority.MONITOR)
    public void hold(PlayerItemHeldEvent e) {
        if (ours(e.getPlayer().getInventory().getItem(e.getNewSlot()))) soon(e.getPlayer());
    }

    @EventHandler(ignoreCancelled = true, priority = EventPriority.MONITOR)
    public void swap(PlayerSwapHandItemsEvent e) { if (ours(e.getMainHandItem()) || ours(e.getOffHandItem())) soon(e.getPlayer()); }

    private void soon(Player p) { plugin.getServer().getScheduler().runTask(plugin, () -> { if (p.isOnline()) look(p, true); }); }

    /** 每三秒一次。沒有人拿著指南針就只是看一眼手上的東西。 */
    void tick() { for (Player p : plugin.getServer().getOnlinePlayers()) look(p, false); }

    private void look(Player p, boolean tell) {
        PlayerInventory v = p.getInventory();
        if (ours(v.getItemInMainHand())) {
            ItemStack now = point(p, v.getItemInMainHand(), tell);
            if (now != null) v.setItemInMainHand(now);
        } else if (ours(v.getItemInOffHand())) {
            ItemStack now = point(p, v.getItemInOffHand(), tell);
            if (now != null) v.setItemInOffHand(now);
        }
    }

    /** 回傳換過的羅盤，沒變就是 null。物品一換手上會晃一下，所以沒變就不動它。 */
    private ItemStack point(Player p, ItemStack old, boolean tell) {
        ItemStack item = old.clone();
        CompassMeta m = (CompassMeta) item.getItemMeta();
        PersistentDataContainer d = m.getPersistentDataContainer();
        int left = d.getOrDefault(LEFT, PersistentDataType.INTEGER, 1);
        Goal was = Goal.read(d.get(GOAL, PersistentDataType.STRING)), goal = was;
        int px = was == null ? 0 : was.px, pz = was == null ? 0 : was.pz;
        Location me = p.getLocation();
        World w = p.getWorld();
        if (!plugin.allowed(w)) {
            if (tell) Doings.bar(p, "§7" + Text.say("compass-lost"));
            return null;
        }
        if (goal != null && !goal.world.equals(w.getName())) goal = null;
        // 還沒走到就被收掉了，不算次數，換下一個
        if (goal != null && goal.met == 1 && scene(w, goal) == null) goal = null;
        if (goal != null && goal.met == 2 && goal.far(me) > GONE) goal = null;
        if (goal == null || goal.met == 0) goal = next(p, goal, px, pz);
        if (goal != null && goal.met == 1 && goal.far(me) < THERE) {
            left--;
            if (left <= 0) {
                Doings.bar(p, "§7" + Text.say("compass-done"));
                return new ItemStack(Material.COMPASS);
            }
            goal = new Goal(goal.world, goal.x, goal.z, 2, goal.x, goal.z);
            d.set(LEFT, PersistentDataType.INTEGER, left);
            lore(m, left);
        }
        if (tell) Doings.bar(p, "§7" + (goal == null ? Text.say("compass-lost") : goal.met == 2 ? Text.say("compass-here", left) : Text.say("compass-far", Math.max(1, Math.round(goal.far(me) / 10)) * 10, left)));
        if (goal == null || goal.equals(was)) return null;
        d.set(GOAL, PersistentDataType.STRING, goal.text());
        m.setLodestone(new Location(w, goal.x, me.getBlockY(), goal.z));
        m.setLodestoneTracked(false);
        item.setItemMeta(m);
        return item;
    }

    private Scene scene(World w, Goal g) {
        for (Scene s : plugin.scenes) if (!s.kind.small() && s.center.getWorld().equals(w) && s.center.getBlockX() == g.x && s.center.getBlockZ() == g.z) return s;
        return null;
    }

    /** 附近已經有的先帶去看；沒有就往目標走，夠近了才擺一個。 */
    private Goal next(Player p, Goal goal, int px, int pz) {
        Location me = p.getLocation();
        World w = p.getWorld();
        Scene near = null;
        for (Scene s : plugin.scenes) {
            if (s.center.getBlockX() == px && s.center.getBlockZ() == pz) continue;
            double far = s.center.getWorld().equals(w) && !s.kind.small() ? s.center.distance(me) : 1e9;
            if (far < 240 && far > 24 && (near == null || far < near.center.distance(me))) near = s;
        }
        if (near != null) return new Goal(w.getName(), near.center.getBlockX(), near.center.getBlockZ(), 1, px, pz);
        if (goal == null) return pick(p, plugin.rng.nextDouble(Math.PI * 2), px, pz);
        double far = goal.far(me), way = Math.atan2(goal.z - me.getZ(), goal.x - me.getX());
        if (far > 80) return goal;
        Scene s = plugin.roam.lead(p, way);
        if (s != null) return new Goal(w.getName(), s.center.getBlockX(), s.center.getBlockZ(), 1, px, pz);
        // 走到了還是擺不下，就再往前面一點
        return far > 20 ? goal : pick(p, way + plugin.rng.nextDouble(-0.6, 0.6), px, pz);
    }

    /** 往那個方向挑一個遠處的點，盡量不要在水裡。只問地形，不載入區塊。 */
    private Goal pick(Player p, double way, int px, int pz) {
        World w = p.getWorld();
        Location me = p.getLocation();
        double least = Math.max(90, plugin.advanced().getDouble("compass.nearest", 180)), most = Math.max(least + 10, plugin.advanced().getDouble("compass.farthest", 320));
        // 地獄難走，終界的島不大
        if (w.getEnvironment() != World.Environment.NORMAL) {
            least = Math.max(90, least / 2);
            most = Math.max(least + 10, most / 2);
        }
        Goal best = null;
        for (int i = 0; i < 16; i++) {
            double a = way + plugin.rng.nextDouble(-0.2, 0.2) * i, far = plugin.rng.nextDouble(least, most);
            int x = (int) Math.floor(me.getX() + Math.cos(a) * far), z = (int) Math.floor(me.getZ() + Math.sin(a) * far);
            if (!w.getWorldBorder().isInside(new Location(w, x, 64, z)) || plugin.keptOut(new Location(w, x, 64, z))) continue;
            Goal g = new Goal(w.getName(), x, z, 0, px, pz);
            if (best == null) best = g;
            String biome = w.getBiome(x, w.getEnvironment() == World.Environment.NORMAL ? w.getSeaLevel() : me.getBlockY(), z).getKey().getKey();
            if (!biome.contains("ocean") && !biome.contains("river") && !biome.equals("small_end_islands") && !biome.equals("the_void")) return g;
        }
        return best;
    }
}
