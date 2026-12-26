package me.qian2.encounters;

import org.bukkit.Difficulty;
import org.bukkit.GameMode;
import org.bukkit.Location;
import org.bukkit.World;
import org.bukkit.entity.Player;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/**
 * 什麼時候遇到什麼。每 10 秒看一次玩家在哪，只有走到「最近沒來過的地方」才算路程，
 * 所以掛機、原地繞圈、傳送、飛行都刷不出來。
 */
final class Roam {
    /** 地獄彎來彎去，看不到的地方比較近，不用離那麼遠。 */
    private static final int CELL = 32, CAVE = 26;

    private static final class Walker {
        Location last;
        double walked, goal;
        long ready;
        final Set<Long> cells = new LinkedHashSet<>();
        final Deque<String> recent = new ArrayDeque<>();
    }

    private final EncountersPlugin plugin;
    /** 上一次找不到地方，是不是因為旁邊有人蓋東西。 */
    boolean builds;
    private final Map<UUID, Walker> walkers = new HashMap<>();

    Roam(EncountersPlugin plugin) { this.plugin = plugin; }

    private double goal() { return Math.max(100, plugin.getConfig().getDouble("distance", 900)) * plugin.rng.nextDouble(0.6, 1.4); }

    void forget(UUID id) {
        Walker w = walkers.get(id);
        if (w != null) w.last = null;
    }

    void clean() { walkers.keySet().removeIf(id -> plugin.getServer().getPlayer(id) == null && walkers.get(id).last == null && walkers.get(id).ready < System.currentTimeMillis() - 3_600_000); }

    void check() {
        for (Player p : plugin.getServer().getOnlinePlayers()) {
            Walker w = walkers.computeIfAbsent(p.getUniqueId(), k -> new Walker());
            if (w.goal == 0) w.goal = goal();
            Location now = p.getLocation(), before = w.last;
            w.last = now;
            if (before == null || !before.getWorld().equals(now.getWorld()) || !counts(p)) continue;
            double d = Math.hypot(now.getX() - before.getX(), now.getZ() - before.getZ());
            // 太快就是傳送
            if (d < 4 || d > 250) continue;
            long cell = ((long) Math.floorDiv(now.getBlockX(), CELL) << 32) ^ (Math.floorDiv(now.getBlockZ(), CELL) & 0xffffffffL);
            if (!w.cells.add(cell)) continue;
            if (w.cells.size() > 400) w.cells.remove(w.cells.iterator().next());
            w.walked += d;
            if (w.walked < w.goal || System.currentTimeMillis() < w.ready) continue;
            double way = Math.atan2(now.getZ() - before.getZ(), now.getX() - before.getX());
            if (!plugin.room(now)) continue;
            Ground.Plan plan = find(p, way, null, null, 0, 0);
            if (plan == null || plugin.start(plan) == null) continue;
            w.walked = 0;
            w.goal = goal();
            w.ready = System.currentTimeMillis() + plugin.getConfig().getLong("rest-minutes", 4) * 60_000;
            w.recent.addFirst(plan.kind().id() + "." + plan.story().id());
            if (w.recent.size() > 10) w.recent.removeLast();
        }
    }

    private boolean counts(Player p) {
        if (p.getGameMode() == GameMode.SPECTATOR || p.isFlying() || p.isGliding() || p.isDead()) return false;
        return plugin.allowed(p.getWorld()) && switch (Library.realm(p.getWorld())) {
            // 基岩天花板上不算
            case NETHER -> p.getLocation().getY() < 122;
            case THE_END -> true;
            default -> p.getLocation().getY() >= p.getWorld().getSeaLevel() - 12;
        };
    }

    /** way 是走的方向（弧度）。only、which 是指定的奇遇和故事，near、far 是 0 就照設定。 */
    Ground.Plan find(Player p, double way, String only, String which, double near, double far) {
        World world = p.getWorld();
        Location me = p.getLocation();
        if (far <= 0) {
            near = Math.max(16, plugin.advanced().getDouble("place.nearest", 40));
            far = Math.max(near + 4, plugin.advanced().getDouble("place.farthest", 64));
        }
        Library.Encounter kind = null;
        Library.Story story = null;
        Ground.Plan best = null;
        Ground g = null;
        int good = 0, tries = only == null ? 24 : 60;
        double view = plugin.view();
        // 地獄只看走得到的地方；四周都是岩漿走不出去，才照直線距離碰運氣
        boolean cave = world.getEnvironment() == World.Environment.NETHER;
        List<int[]> spots = cave ? Ground.walk(me, only == null ? Math.min(near, CAVE) : near, far) : List.of();
        if (cave) tries = only == null ? 60 : 90;
        for (int i = 0; i < tries && good < (only == null ? 1 : 3); i++) {
            // 前面大多看得到，所以也找兩側的；還沒轉頭看過的地方，走過去才會發現
            double a = only == null ? way + (i % 2 == 0 ? plugin.rng.nextDouble(-0.75, 0.75) : (plugin.rng.nextBoolean() ? 1 : -1) * plugin.rng.nextDouble(0.75, 1.9)) : plugin.rng.nextDouble(Math.PI * 2), d = plugin.rng.nextDouble(near, far);
            int x = (int) Math.floor(me.getX() + Math.cos(a) * d), z = (int) Math.floor(me.getZ() + Math.sin(a) * d);
            int y = me.getBlockY();
            if (spots.size() >= 30) {
                int[] s = spots.get(plugin.rng.nextInt(spots.size()));
                // 多半往前面挑
                if (only == null && i % 3 != 0) for (int k = 0; k < 6 && Math.cos(Math.atan2(s[2] - me.getZ(), s[0] - me.getX()) - way) < 0.3; k++) s = spots.get(plugin.rng.nextInt(spots.size()));
                x = s[0];
                y = s[1];
                z = s[2];
            }
            if (!world.isChunkLoaded(x >> 4, z >> 4)) continue;
            // 抽一次就固定，不會因為某一種難擺就老是換成別種；走到一半都擺不下才重抽
            if (kind == null || i % 7 == 0 && best == null || cave && only == null && i == tries * 2 / 3) {
                Object[] c = choose(p, EncountersPlugin.biome(new Location(world, x, y, z)), only, which, cave && only == null && i >= tries * 2 / 3);
                if (c == null) continue;
                kind = (Library.Encounter) c[0];
                story = (Library.Story) c[1];
                g = new Ground(plugin, world, kind.ice(), only != null);
            }
            // 先看這一帶有沒有人看得到，省得白擺
            if (only == null && !Ground.hidden(new Location(world, x + 0.5, world.getEnvironment() == World.Environment.NETHER ? y : world.getHighestBlockYAt(x, z) + 1, z + 0.5), 1.8, view * 64 + 4)) continue;
            Ground.Plan t = g.plan(x, y, z, kind, story, plugin.rng, me);
            if (t == null || only == null && !fits(kind, story, EncountersPlugin.biome(t.center()), world)) continue;
            // 不要突然冒在別人眼前
            if (only == null && (!Ground.clear(t.center(), 24) || !Ground.hidden(t, view))) continue;
            good++;
            if (best == null || t.score() < best.score()) best = t;
        }
        builds = best == null && g != null && g.builds;
        return best;
    }

    static boolean fits(Library.Encounter e, Library.Story s, String biome, World w) {
        if (!e.biomes().isEmpty() && !Library.any(e.biomes(), biome) || Library.any(e.notIn(), biome) || !s.biomes().isEmpty() && !Library.any(s.biomes(), biome)) return false;
        if (s.danger() && w.getDifficulty() == Difficulty.PEACEFUL) return false;
        boolean night = w.getTime() >= 13000 && w.getTime() < 23000;
        return s.when().equals("any") || s.when().equals(night ? "night" : "day");
    }

    /** 先決定離不離譜，再抽種類，最後抽故事。最近遇過的機會很小，沒遇過的機會加倍。 */
    Object[] choose(Player p, String biome, String only, String which) { return choose(p, biome, only, which, false); }

    /** tight 是地方太小，只抽小的那種。 */
    private Object[] choose(Player p, String biome, String only, String which, boolean tight) {
        World world = p.getWorld();
        boolean absurd = plugin.rng.nextDouble() * 100 < plugin.getConfig().getDouble("absurd", 4);
        Walker w = walkers.get(p.getUniqueId());
        for (int round = 0; round < 2; round++, absurd = !absurd) {
            // 離譜的抽不到可以換普通的，普通的抽不到不能換成離譜的
            if (round == 1 && absurd && only == null) return null;
            List<Library.Encounter> kinds = new ArrayList<>();
            List<Double> weights = new ArrayList<>();
            for (Library.Encounter e : plugin.library.encounters.values()) {
                if (only != null ? !e.id().equals(only) : plugin.getConfig().getDouble("chance." + e.id(), e.weight()) <= 0) continue;
                if (tight && !e.tight()) continue;
                boolean any = false;
                for (Library.Story s : e.stories().values()) any |= suits(e, s, biome, world, absurd, which, only != null);
                if (!any) continue;
                double k = only != null ? 1 : plugin.getConfig().getDouble("chance." + e.id(), e.weight());
                if (w != null) {
                    int i = 0;
                    for (String r : w.recent) if (i++ < 2 && r.startsWith(e.id() + ".")) k *= 0.15;
                }
                kinds.add(e);
                weights.add(k);
            }
            if (kinds.isEmpty()) continue;
            Library.Encounter e = kinds.get(draw(weights));
            List<Library.Story> stories = new ArrayList<>();
            weights = new ArrayList<>();
            for (Library.Story s : e.stories().values()) {
                if (!suits(e, s, biome, world, absurd, which, only != null)) continue;
                String id = e.id() + "." + s.id();
                double k = Math.max(0.001, s.weight());
                if (!plugin.finds.has(p.getUniqueId(), id)) k *= 2;
                if (w != null && w.recent.contains(id)) k *= 0.05;
                stories.add(s);
                weights.add(k);
            }
            return new Object[]{e, stories.get(draw(weights))};
        }
        return null;
    }

    private static boolean suits(Library.Encounter e, Library.Story s, String biome, World w, boolean absurd, String which, boolean forced) {
        if (e.world() != Library.realm(w)) return false;
        if (which != null) return s.id().equals(which);
        return s.absurd() == absurd && s.weight() > 0 && (forced ? !s.danger() || w.getDifficulty() != Difficulty.PEACEFUL : fits(e, s, biome, w));
    }

    private int draw(List<Double> w) {
        double sum = 0;
        for (double d : w) sum += d;
        double at = plugin.rng.nextDouble() * sum;
        for (int i = 0; i < w.size(); i++) if ((at -= w.get(i)) < 0) return i;
        return w.size() - 1;
    }
}
