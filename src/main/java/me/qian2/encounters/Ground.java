package me.qian2.encounters;

import org.bukkit.HeightMap;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.Tag;
import org.bukkit.World;
import org.bukkit.block.Block;
import org.bukkit.block.data.type.Snow;
import org.bukkit.entity.Player;
import org.bukkit.util.Vector;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;

/** 找地方擺：只看已經載入的區塊，每一件都要踩在平的自然地面上，不蓋到別人的東西，也不改任何方塊。 */
final class Ground {
    /** 擺好的一件積木。tilt 是整件傾斜，shift 是傾斜後推回地面的量。 */
    record Placed(Parts.Part part, Location at, Quaternionf tilt, Vector3f shift) {}

    record Plan(Location center, Library.Encounter kind, Library.Story story, List<Placed> parts, List<Library.Npc> people, List<Location> npcs, double score) {}

    /** 一欄地面。y 是可以站的高度，ok 是可以擺東西。 */
    private record Col(double y, boolean ok, boolean wild, boolean plant, int room) {}

    /** 人放的小東西：不算擋路，但也不能壓上去。 */
    private static final Set<Material> LAID = laid();
    /** 地獄從頭頂幾格往下找、最多往下幾格。 */
    private static final int UP = 6, DOWN = 14, TALL = 6;

    private final EncountersPlugin plugin;
    private final World world;
    private final boolean ice, asked, cave;
    private final Set<Material> ground, wilds;
    /** 地獄有天花板，所以從這個高度附近找地面。 */
    private int level;
    /** 有地方是因為旁邊有人蓋東西才不能擺。 */
    boolean builds;
    private final Map<Long, Col> cols = new HashMap<>();
    private final Set<Long> chunks = new HashSet<>();

    /** asked 是有人用指令叫的：在自己家旁邊也可以，只要不壓到蓋好的東西。 */
    Ground(EncountersPlugin plugin, World world, boolean ice, boolean asked) {
        this.plugin = plugin;
        this.world = world;
        this.ice = ice;
        this.asked = asked;
        Library lib = plugin.library;
        World.Environment e = Library.realm(world);
        cave = e == World.Environment.NETHER;
        ground = cave ? lib.netherGround : e == World.Environment.THE_END ? lib.endGround : ice ? lib.iceGround : lib.ground;
        wilds = cave ? lib.netherWild : e == World.Environment.THE_END ? lib.endWild : lib.wild;
    }

    private boolean loaded(int x, int z) {
        long k = key(x >> 4, z >> 4);
        if (chunks.contains(k)) return true;
        if (!world.isChunkLoaded(x >> 4, z >> 4)) return false;
        chunks.add(k);
        return true;
    }

    private static long key(int x, int z) { return ((long) x << 32) ^ (z & 0xffffffffL); }

    private Col col(int x, int z) {
        return cols.computeIfAbsent(key(x, z), k -> {
            if (!loaded(x, z)) return new Col(0, false, true, false, 0);
            Block top = cave ? floor(x, z) : world.getHighestBlockAt(x, z, HeightMap.MOTION_BLOCKING_NO_LEAVES);
            if (top == null) return new Col(0, false, true, false, 0);
            Material m = top.getType();
            boolean wild = wilds.contains(m) || top.isLiquid() || Tag.LOGS.isTagged(m) || Tag.LEAVES.isTagged(m);
            Block a = top.getRelative(0, 1, 0);
            Material on = a.getType();
            if (LAID.contains(on)) return new Col(top.getY() + 1, false, asked && wild, false, 0);
            if (!ground.contains(m) || on == Material.FIRE || on == Material.SOUL_FIRE) return new Col(top.getY() + 1, false, wild, false, 0);
            double y = top.getY() + 1;
            boolean plant = false;
            if (on == Material.SNOW) y += ((Snow) a.getBlockData()).getLayers() / 8.0;
            else if (!a.isEmpty()) plant = true;
            for (int i = 1; i <= 3; i++) {
                Block b = top.getRelative(0, i, 0);
                if (!b.isEmpty() && (!b.isPassable() || b.isLiquid())) return new Col(y, false, wild, plant, 0);
            }
            int room = 3;
            if (cave) while (room < TALL && top.getRelative(0, room + 1, 0).isEmpty()) room++;
            return new Col(y, true, wild, plant, room);
        });
    }

    /** 地獄：從附近的高度往下，找頭上空著的第一塊實心。沒有就是 null（懸崖或整片石頭）。 */
    private Block floor(int x, int z) {
        int hi = Math.min(level + UP, 122), low = Math.max(level - DOWN, world.getMinHeight() + 1);
        boolean open = false;
        for (int y = hi; y >= low; y--) {
            Block b = world.getBlockAt(x, y, z);
            if (b.isPassable() && !b.isLiquid()) open = true;
            else if (open || y == hi - UP) return b;
        }
        return null;
    }

    private static Set<Material> laid() {
        Set<Material> s = java.util.EnumSet.of(Material.REDSTONE_WIRE, Material.REPEATER, Material.COMPARATOR, Material.LEVER, Material.TORCH, Material.SOUL_TORCH, Material.REDSTONE_TORCH, Material.TRIPWIRE);
        for (Tag<Material> t : List.of(Tag.RAILS, Tag.WOOL_CARPETS, Tag.PRESSURE_PLATES, Tag.BUTTONS, Tag.PORTALS)) s.addAll(t.getValues());
        return s;
    }

    /** 附近有人蓋的東西，或有人長期待著，就不去。 */
    private boolean untouched(int x, int z, int radius) {
        long lived = asked ? 0 : plugin.advanced().getLong("place.lived-in-minutes", 60) * 1200;
        int far = radius + (asked ? 0 : plugin.advanced().getInt("place.away-from-builds", 8));
        for (int dx = -far; dx <= far; dx += 2) for (int dz = -far; dz <= far; dz += 2) {
            if (!loaded(x + dx, z + dz)) return false;
            if (!col(x + dx, z + dz).wild) {
                builds = true;
                return false;
            }
        }
        return lived <= 0 || world.getChunkAt(x >> 4, z >> 4).getInhabitedTime() <= lived;
    }

    /**
     * 這一點現在沒有任何人看得到：離得比 reach 遠（遊戲根本不會畫出來）、不在視線方向、或被擋住。
     * 用在東西出現和收掉的時候，不能在人眼前憑空冒出來或不見。
     */
    static boolean hidden(Location at, double tall, double reach) {
        for (Player p : at.getWorld().getPlayers()) {
            if (p.getGameMode() == org.bukkit.GameMode.SPECTATOR) continue;
            Location eye = p.getEyeLocation();
            for (double up : new double[]{tall, 0.4}) {
                Vector to = at.toVector().setY(at.getY() + up).subtract(eye.toVector());
                double d = to.length();
                if (d > reach) continue;
                if (d < 4) return false;
                if (eye.getDirection().dot(to) / d < 0.3) continue;
                if (at.getWorld().rayTraceBlocks(eye, to, d - 1, org.bukkit.FluidCollisionMode.NEVER, true) == null) return false;
            }
        }
        return true;
    }

    /** 整組擺下去，每一件都沒有人看得到。view 是設定檔的顯示距離。 */
    static boolean hidden(Plan t, double view) {
        for (Placed p : t.parts()) if (!hidden(p.at(), Math.max(0.6, Math.min(6, p.part().tall())), view * p.part().view() * 64 + 4)) return false;
        for (Location l : t.npcs()) if (!hidden(l, 1.8, 52)) return false;
        return true;
    }

    /** 在 x z 擺看看；擺不下就回傳 null。 */
    Plan plan(int x, int z, Library.Encounter kind, Library.Story story, Random rng, Location viewer) {
        if (cave) {
            // 玩家的高度先找；每個地點的高度不同，之前看過的不能沿用
            cols.clear();
            level = viewer.getBlockY();
        }
        Col mid = col(x, z);
        if (cave && mid.ok && Math.abs(mid.y - level) > 2) {
            level = (int) mid.y;
            cols.clear();
            mid = col(x, z);
        }
        if (!mid.ok || !untouched(x, z, kind.radius())) return null;
        Location center = new Location(world, x + 0.5, mid.y, z + 0.5);
        if (plugin.keptOut(center) || !world.getNearbyEntities(center, 40, 24, 40, e -> e.getScoreboardTags().contains("random_caravan")).isEmpty()) return null;
        // 正面大致朝著玩家來的方向，左右偏一點才不會每次一樣
        double yaw = Math.toDegrees(Math.atan2(-(viewer.getX() - center.getX()), viewer.getZ() - center.getZ())) + rng.nextDouble(-50, 50);
        boolean mirror = rng.nextBoolean();
        Set<Long> taken = new HashSet<>();
        List<Placed> out = new ArrayList<>();
        Map<Library.Slot, Placed> slots = new HashMap<>();
        int pieces = 0, most = Math.max(20, plugin.advanced().getInt("max-pieces", 100));
        double score = rng.nextDouble();
        for (Library.Slot s : story.slots()) {
            boolean must = s.chance() >= 100;
            if (!must && rng.nextDouble() * 100 >= s.chance()) continue;
            Parts.Part p = plugin.library.parts.all.get(Library.pick(s.parts(), rng));
            Placed put = !must && pieces + p.pieces().size() > most ? null : put(center, yaw, mirror, p, s.x(), s.z(), s.yaw() + (must ? 0 : rng.nextDouble(-8, 8)), s.pitch(), s.roll(), taken, must ? 2 : 1);
            if (put == null) {
                if (must) return null;
                score += 0.6;
                continue;
            }
            pieces += p.pieces().size();
            out.add(put);
            slots.put(s, put);
        }
        List<Location> npcs = new ArrayList<>();
        List<Library.Npc> people = new ArrayList<>();
        String biome = EncountersPlugin.biome(center);
        for (Library.Npc slot : story.npcs()) {
            if (slot.chance() < 100 && rng.nextDouble() * 100 >= slot.chance()) continue;
            Library.Npc n = slot.pool() == null ? slot : plugin.library.someone(slot, biome, people, rng);
            if (n == null) continue;
            Location l = local(center, yaw, (mirror ? -1 : 1) * n.x(), n.z());
            Col c = col(l.getBlockX(), l.getBlockZ());
            Placed on = null;
            Library.Slot under = null;
            if (n.up() > 0) for (Map.Entry<Library.Slot, Placed> e : slots.entrySet()) {
                // 站在積木上或關在裡面的：找最近的那一件，跟著它一起挪
                double d = Math.hypot(e.getKey().x() - n.x(), e.getKey().z() - n.z());
                if (d < 1.7 && (under == null || d < Math.hypot(under.x() - n.x(), under.z() - n.z()))) {
                    under = e.getKey();
                    on = e.getValue();
                }
            }
            if (on != null) l = local(on.at(), yaw, (mirror ? -1 : 1) * (n.x() - under.x()), n.z() - under.z());
            else if (!c.ok || Math.abs(c.y - center.getY()) > 1.6) return null;
            l.setY((on != null ? on.at().getY() : c.y) + n.up());
            l.setYaw((float) (yaw + (mirror ? -n.yaw() : n.yaw())));
            npcs.add(l);
            people.add(n);
            // 先幫人和動物留位子，擺設才不會疊上去
            double wide = Math.max(0.5, n.scale() * plugin.bulk(n.type()));
            for (double i = -wide; i <= wide; i += 0.5) for (double j = -wide; j <= wide; j += 0.5) taken.add(key((int) Math.floor((l.getX() + i) * 2), (int) Math.floor((l.getZ() + j) * 2)));
        }
        for (Library.Scatter s : story.scatters()) {
            List<String> names = new ArrayList<>(s.parts());
            // 已經擺過的不要再來一份
            for (Placed p : out) names.remove(p.part().id());
            List<double[]> places = new ArrayList<>(s.places());
            Collections.shuffle(names, rng);
            Collections.shuffle(places, rng);
            int want = rng.nextInt(s.least(), s.most() + 1);
            for (int i = 0; i < names.size() && want > 0; i++) {
                Parts.Part p = plugin.library.parts.all.get(names.get(i));
                if (pieces + p.pieces().size() > most) continue;
                for (int j = 0; j < places.size(); j++) {
                    double[] a = places.get(j);
                    Placed put = put(center, yaw, mirror, p, a[0], a[1], a[2] + rng.nextDouble(-15, 15), 0, 0, taken, 0);
                    if (put == null) continue;
                    places.remove(j);
                    out.add(put);
                    pieces += p.pieces().size();
                    want--;
                    break;
                }
            }
            score += want * 0.5;
        }
        for (Col c : cols.values()) if (c.plant) score += 0.004;
        return new Plan(center, kind, story, out, people, npcs, score);
    }

    /** 場景裡的 x z 換成世界座標。+z 是正面。 */
    static Location local(Location center, double yaw, double x, double z) {
        double r = Math.toRadians(yaw), c = Math.cos(r), s = Math.sin(r);
        return new Location(center.getWorld(), center.getX() + x * c - z * s, center.getY(), center.getZ() + x * s + z * c, (float) yaw, 0);
    }

    private Placed put(Location center, double yaw, boolean mirror, Parts.Part p, double x, double z, double turn, double pitch, double roll, Set<Long> taken, int nudge) {
        double sx = mirror ? -1 : 1, fx = p.fx(), fz = p.fz();
        Quaternionf tilt = new Quaternionf();
        Vector3f shift = new Vector3f();
        if (pitch != 0 || roll != 0) {
            tilt.rotationXYZ((float) Math.toRadians(pitch), 0, (float) Math.toRadians(roll));
            // 歪了之後最低的角要剛好碰到地面，左右前後也重新置中
            Vector3f lo = new Vector3f(1e9f), hi = new Vector3f(-1e9f);
            for (Parts.Piece q : p.pieces()) for (int i = 0; i < 8; i++) {
                Vector3f v = new Vector3f((i & 1) - 0.5f, (i >> 1 & 1) - 0.5f, (i >> 2) - 0.5f).mul(q.size());
                tilt.transform(q.turn().transform(v).add(q.at()));
                lo.min(v);
                hi.max(v);
            }
            shift.set(-(lo.x + hi.x) / 2, -lo.y - 0.05f, -(lo.z + hi.z) / 2);
            fx = (hi.x - lo.x) / 2;
            fz = (hi.z - lo.z) / 2;
        }
        for (int i = 0; i < 1 + nudge * 4; i++) {
            double ox = i == 0 ? 0 : (i % 2 == 0 ? 0 : i % 4 == 1 ? 0.8 : -0.8) * ((i + 3) / 4), oz = i == 0 || i % 2 != 0 ? 0 : (i % 4 == 2 ? 0.8 : -0.8) * ((i + 3) / 4);
            Location at = local(center, yaw, sx * x + ox, z + oz);
            at.setYaw((float) (yaw + sx * turn));
            Set<Long> cells = new HashSet<>();
            double y = flat(at, fx, fz, center.getY(), taken, cells, (int) Math.ceil(p.tall()));
            if (Double.isNaN(y)) continue;
            at.setY(y);
            taken.addAll(cells);
            return new Placed(p, at, tilt, shift);
        }
        return null;
    }

    /** 腳下每一格都一樣高、沒被別件佔走，回傳高度，不行就是 NaN。 */
    private double flat(Location at, double fx, double fz, double near, Set<Long> taken, Set<Long> cells, int tall) {
        double y = Double.NaN;
        int nx = Math.max(1, (int) Math.ceil(fx * 2 / 0.45)), nz = Math.max(1, (int) Math.ceil(fz * 2 / 0.45));
        for (int i = 0; i <= nx; i++) for (int j = 0; j <= nz; j++) {
            Location l = local(at, at.getYaw(), -fx + 2 * fx * i / nx, -fz + 2 * fz * j / nz);
            long cell = key((int) Math.floor(l.getX() * 2), (int) Math.floor(l.getZ() * 2));
            if (taken.contains(cell)) return Double.NaN;
            cells.add(cell);
            Col c = col(l.getBlockX(), l.getBlockZ());
            if (!c.ok || Math.abs(c.y - near) > 1.01) return Double.NaN;
            // 高的東西上面不能有樹葉
            if (cave) {
                if (tall > c.room) return Double.NaN;
            } else if (tall > 3 && world.getHighestBlockYAt(l.getBlockX(), l.getBlockZ(), HeightMap.MOTION_BLOCKING) + 1 > c.y + 0.01) return Double.NaN;
            if (Double.isNaN(y)) y = c.y;
            // 積雪厚度差一點點沒關係，取低的，才不會浮起來
            else if (Math.abs(c.y - y) > 0.26) return Double.NaN;
            else y = Math.min(y, c.y);
        }
        return y;
    }

    static boolean clear(Location at, double far) {
        for (Player p : at.getWorld().getPlayers()) if (p.getLocation().distanceSquared(at) < far * far) return false;
        return true;
    }
}
