package me.qian2.encounters;

import me.qian2.shared.Text;
import org.bukkit.Bukkit;
import org.bukkit.Difficulty;
import org.bukkit.GameMode;
import org.bukkit.Location;
import org.bukkit.Particle;
import org.bukkit.SoundCategory;
import org.bukkit.attribute.Attribute;
import org.bukkit.block.data.BlockData;
import org.bukkit.entity.AbstractVillager;
import org.bukkit.entity.Ageable;
import org.bukkit.entity.BlockDisplay;
import org.bukkit.entity.Creeper;
import org.bukkit.entity.Display;
import org.bukkit.entity.Entity;
import org.bukkit.entity.Interaction;
import org.bukkit.entity.ItemDisplay;
import org.bukkit.entity.LivingEntity;
import org.bukkit.entity.Mob;
import org.bukkit.entity.Player;
import org.bukkit.entity.Slime;
import org.bukkit.entity.Villager;
import org.bukkit.entity.WanderingTrader;
import org.bukkit.inventory.EntityEquipment;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.Merchant;
import org.bukkit.inventory.MerchantRecipe;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.potion.PotionEffect;
import org.bukkit.util.Transformation;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.function.Consumer;

/** 一個正在場上的奇遇。所有實體都有標記、不存檔，都在 all 裡，收場時一次清掉。 */
final class Scene {
    static final String TAG = "random_encounter";

    /** 一塊會動或會換的展示實體。 */
    private static final class Moving {
        final Display it;
        final Vector3f center, size;
        final Quaternionf turn;
        /** 繞著哪裡轉；null 就是原地轉。 */
        final Vector3f pivot;
        Moving(Display it, Vector3f center, Vector3f size, Quaternionf turn, Vector3f pivot) {
            this.pivot = pivot;
            this.it = it;
            this.center = center;
            this.size = size;
            this.turn = turn;
        }
    }

    /** 掛著會搖的一塊，phase 讓每一串搖得不一樣。 */
    private record Hung(Moving m, int part, float phase) {}

    /** 一個可以右鍵的點，和它屬於哪一件。 */
    private static final class Touch {
        final Parts.Spot spot;
        final int part;
        boolean used;
        /** 敲過幾下。 */
        int chips;
        Touch(Parts.Spot spot, int part) {
            this.spot = spot;
            this.part = part;
        }
    }

    /** 一支路牌，等打聽到消息再把指標裝上去。 */
    private static final class Sign {
        final int part;
        final Location at;
        final double[] arms;
        final Map<String, String> style;
        int done;
        Sign(int part, Location at, double[] arms, Map<String, String> style) {
            this.part = part;
            this.at = at;
            this.arms = arms;
            this.style = style;
        }
    }

    private static final class Watcher {
        final int part;
        final Location home, now;
        Watcher(int part, Location home) {
            this.part = part;
            this.home = home;
            now = home.clone();
        }
    }

    private record Air(Location at, boolean smoke, String sound, boolean beacon) {}

    final Library.Encounter kind;
    final Library.Story story;
    final Location center;
    private final EncountersPlugin plugin;
    private final List<Entity> all = new ArrayList<>();
    private final Map<Integer, List<Entity>> byPart = new HashMap<>();
    /** 每一件裡「被拿走就不見」的那幾塊。 */
    private final Map<Integer, List<Entity>> goods = new HashMap<>();
    private final Map<UUID, Touch> touches = new HashMap<>();
    private final Map<UUID, Library.Npc> npcs = new HashMap<>();
    /** 有東西可以換的人。 */
    private final Map<UUID, Merchant> shops = new HashMap<>();
    private final Map<UUID, Market.Stock> stocks = new HashMap<>();
    private final Map<UUID, Integer> fishSold = new HashMap<>();
    private final Set<String> around = new HashSet<>();
    private final List<Moving> spins = new ArrayList<>();
    private final List<Hung> hung = new ArrayList<>();
    /** 剛被碰過、正在大力搖的那幾件，到什麼時候為止。 */
    private final Map<Integer, Integer> rung = new HashMap<>();
    private final List<BlockDisplay> doors = new ArrayList<>(), soups = new ArrayList<>();
    private final List<Air> airs = new ArrayList<>();
    private final Map<UUID, Long> rested = new HashMap<>();
    private final Map<UUID, Integer> casts = new HashMap<>();
    private final Set<UUID> found = new HashSet<>(), served = new HashSet<>(), fed = new HashSet<>();
    private final List<Library.Taste> stew = new ArrayList<>();
    private final Library.Taste wants;
    private final List<Sign> signs = new ArrayList<>();
    private final List<Watcher> watchers = new ArrayList<>();
    private final List<Rumors.Hint> hints = new ArrayList<>();
    private final Map<UUID, Set<Location>> heard = new HashMap<>();
    private final Map<UUID, Integer> digs = new HashMap<>();
    private List<Object> topics = List.of();
    private int cargo, knocks, age, alone, gust;
    private float angle;
    private boolean angry, gifted, ended;

    Scene(EncountersPlugin plugin, Ground.Plan plan) {
        this.plugin = plugin;
        kind = plan.kind();
        story = plan.story();
        center = plan.center();
        List<Library.Taste> o = new ArrayList<>(plugin.library.offerings.values());
        List<String> only = story.lines().get("wants");
        if (only != null) o.removeIf(t -> !only.contains(t.id()));
        wants = o.isEmpty() ? null : Library.pick(o, plugin.rng);
        Map<String, String> style = plugin.library.style(EncountersPlugin.biome(center), plugin.rng);
        try {
            for (int i = 0; i < plan.parts().size(); i++) build(i, plan.parts().get(i), style);
            for (Ground.Placed p : plan.parts()) around.addAll(p.part().kinds());
            for (int i = 0; i < plan.people().size(); i++) npc(plan.people().get(i), plan.npcs().get(i));
            List<String> own = story.lines().get("arms");
            if (own != null) {
                // 自己寫好字的路牌，方向亂指
                for (Sign s : signs) for (; s.done < s.arms.length && s.done < own.size(); ) arm(s, Text.pick(own.get(s.done)), plugin.rng.nextInt(360));
                signs.clear();
            }
            boolean curious = !signs.isEmpty() || plan.people().stream().anyMatch(Library.Npc::gossip) || plan.parts().stream().anyMatch(p -> p.part().spots().stream().anyMatch(q -> q.acts().stream().anyMatch(a -> a.startsWith("gossip"))));
            if (curious) topics = plugin.library.rumors.topics(center.getWorld(), plugin.rng);
        } catch (RuntimeException | LinkageError e) {
            // 擺到一半壞掉也不能留東西
            end();
            throw e;
        }
    }

    // ==================== 擺出來 ====================

    private static void mark(Entity e) {
        e.setPersistent(false);
        e.addScoreboardTag(TAG);
    }

    private <T extends Entity> T spawn(Location at, Class<T> type, int part, Consumer<T> with) {
        T e = at.getWorld().spawn(at, type, false, x -> {
            mark(x);
            with.accept(x);
        });
        all.add(e);
        if (part >= 0) byPart.computeIfAbsent(part, k -> new ArrayList<>()).add(e);
        return e;
    }

    private void build(int n, Ground.Placed p, Map<String, String> style) {
        float view = (float) (plugin.view() * p.part().view());
        if (p.part().watch()) watchers.add(new Watcher(n, p.at().clone()));
        if (p.part().arms() != null) signs.add(new Sign(n, p.at(), p.part().arms(), style));
        for (Parts.Piece q : p.part().pieces()) {
            String id = q.block();
            if (id.startsWith("$")) {
                int b = id.indexOf('[');
                String v = style.get(b < 0 ? id.substring(1) : id.substring(1, b));
                id = v == null ? "white_terracotta" : b < 0 ? v : v + id.substring(b);
            }
            Quaternionf turn = new Quaternionf(p.tilt()).mul(q.turn());
            Vector3f mid = p.tilt().transform(new Vector3f(q.at())).add(p.shift());
            Display d;
            if (q.item()) {
                ItemStack item = Library.stack(id, 1);
                d = spawn(p.at(), ItemDisplay.class, n, e -> {
                    e.setItemStack(item);
                    dress(e, new Transformation(mid, turn, new Vector3f(q.size()), new Quaternionf()), view, q.flag());
                });
            } else {
                BlockData data = data(id);
                d = spawn(p.at(), BlockDisplay.class, n, e -> {
                    e.setBlock(data);
                    dress(e, new Transformation(corner(mid, turn, q.size()), turn, new Vector3f(q.size()), new Quaternionf()), view, q.flag());
                });
                if (q.flag().equals("door")) doors.add((BlockDisplay) d);
                if (q.flag().equals("soup")) soups.add((BlockDisplay) d);
            }
            if (q.take()) goods.computeIfAbsent(n, k -> new ArrayList<>()).add(d);
            if (q.flag().equals("spin")) spins.add(new Moving(d, mid, q.size(), turn, null));
            if (q.flag().equals("mill") && p.part().axle() != null) spins.add(new Moving(d, mid, q.size(), turn, new Vector3f((float) p.part().axle()[0], (float) p.part().axle()[1], (float) p.part().axle()[2])));
            if (q.flag().equals("sway")) hung.add(new Hung(new Moving(d, mid, q.size(), turn, p.tilt().transform(new Vector3f(q.at().x, (float) p.part().hang(), q.at().z)).add(p.shift())), n, q.at().x * 5));
        }
        for (Parts.Spot s : p.part().spots()) {
            Location at = Ground.local(p.at(), p.at().getYaw(), s.x(), s.z());
            at.setY(p.at().getY() + s.y());
            Interaction i = spawn(at, Interaction.class, n, e -> {
                e.setInteractionWidth(s.w());
                e.setInteractionHeight(s.h());
                e.setResponsive(true);
            });
            touches.put(i.getUniqueId(), new Touch(s, n));
            if (s.acts().contains("cargo")) cargo++;
        }
        if (p.part().smoke() != null || p.part().sound() != null) {
            double[] s = p.part().smoke() == null ? new double[3] : p.part().smoke();
            Location at = Ground.local(p.at(), p.at().getYaw(), s[0], s[2]);
            at.setY(p.at().getY() + s[1]);
            airs.add(new Air(at, p.part().smoke() != null, p.part().sound(), p.part().beacon()));
        }
    }

    /** 裝上一支指標，兩面都有字。 */
    private void arm(Sign s, String words, float yaw) {
        Parts.Part p = plugin.library.parts.all.get("sign_arm");
        if (p == null) return;
        Location at = s.at.clone().add(0, s.arms[s.done++], 0);
        at.setYaw(yaw);
        build(s.part, new Ground.Placed(p, at, new Quaternionf(), new Vector3f()), s.style);
        for (int side = -1; side <= 1; side += 2) {
            Quaternionf t = new Quaternionf().rotationY((float) Math.toRadians(side * 90));
            Vector3f mid = new Vector3f(side * 0.045f, -0.085f, 0.72f);
            // 從左邊看箭頭在左，從右邊看箭頭在右
            String text = side > 0 ? "◀ " + words : words + " ▶";
            spawn(at, org.bukkit.entity.TextDisplay.class, s.part, e -> {
                e.setText("§f" + text);
                e.setBackgroundColor(org.bukkit.Color.fromARGB(0, 0, 0, 0));
                e.setLineWidth(400);
                e.setTransformation(new Transformation(mid, t, new Vector3f(0.62f), new Quaternionf()));
                e.setViewRange(0.4f);
                e.setBrightness(new Display.Brightness(12, 15));
            });
        }
    }

    /** 每半秒打聽一件事，直到夠了為止。 */
    private void wonder() {
        if (topics.isEmpty()) return;
        Rumors.Hint h = plugin.library.rumors.ask(topics.remove(0), center);
        if (h != null) {
            hints.add(h);
            for (Sign s : signs) if (s.done < s.arms.length) {
                double dx = h.at().getX() - s.at.getX(), dz = h.at().getZ() - s.at.getZ();
                arm(s, Text.pick(h.name()) + " " + Rumors.about(Rumors.flat(h.at(), center)), (float) Math.toDegrees(Math.atan2(-dx, dz)));
                break;
            }
        }
        if (hints.size() >= 6) topics = List.of();
        // 附近什麼都沒有的話，至少指得到世界開始的地方
        boolean end = Library.realm(center.getWorld()) == org.bukkit.World.Environment.THE_END;
        Location home = end ? new Location(center.getWorld(), 0, 64, 0) : center.getWorld().getSpawnLocation();
        if (topics.isEmpty() && Library.realm(center.getWorld()) != org.bukkit.World.Environment.NETHER && Rumors.flat(home, center) > 60) for (Sign s : signs) {
            if (s.done == 0) arm(s, Text.say(end ? "sign-island" : "sign-spawn") + " " + Rumors.about(Rumors.flat(home, center)), (float) Math.toDegrees(Math.atan2(-(home.getX() - s.at.getX()), home.getZ() - s.at.getZ())));
        }
    }

    /** 趁沒有人看著的時候轉過來。creep 還會靠近一點。 */
    private void watch(List<Player> near) {
        for (Watcher w : watchers) {
            Player best = null;
            boolean seen = false;
            for (Player p : near) {
                double d = p.getLocation().distanceSquared(w.now);
                if (d > 24 * 24) continue;
                if (best == null || d < best.getLocation().distanceSquared(w.now)) best = p;
                seen |= p.getEyeLocation().getDirection().dot(w.now.toVector().add(new org.bukkit.util.Vector(0, 1, 0)).subtract(p.getEyeLocation().toVector()).normalize()) > 0.35;
            }
            if (best == null || seen) continue;
            double dx = best.getLocation().getX() - w.now.getX(), dz = best.getLocation().getZ() - w.now.getZ(), far = Math.hypot(dx, dz);
            w.now.setYaw((float) Math.toDegrees(Math.atan2(-dx, dz)));
            if (story.lines().containsKey("creep") && far > 2.6) {
                Location to = w.now.clone().add(dx / far * 0.8, 0, dz / far * 0.8);
                // 只在平地上走，不離家太遠
                if (to.distanceSquared(w.home) < 81 && to.getBlock().isPassable() && to.clone().add(0, 1, 0).getBlock().isPassable() && !to.clone().add(0, -0.6, 0).getBlock().isPassable()) w.now.add(dx / far * 0.8, 0, dz / far * 0.8);
            }
            for (Entity e : byPart.getOrDefault(w.part, List.of())) e.teleport(w.now);
        }
    }

    /** 材料換掉後，原本寫的狀態（例如 axis）不一定合用，不合就只用方塊本身。 */
    private static BlockData data(String id) {
        try {
            return Bukkit.createBlockData("minecraft:" + id);
        } catch (IllegalArgumentException e) {
            int b = id.indexOf('[');
            if (b < 0) throw e;
            return Bukkit.createBlockData("minecraft:" + id.substring(0, b));
        }
    }

    private static Vector3f corner(Vector3f mid, Quaternionf turn, Vector3f size) { return new Vector3f(mid).sub(turn.transform(new Vector3f(size).mul(0.5f))); }

    private static void dress(Display e, Transformation t, float view, String flag) {
        e.setTransformation(t);
        e.setViewRange(view);
        if (flag.equals("glow")) e.setBrightness(new Display.Brightness(15, 15));
    }

    private void npc(Library.Npc n, Location at) {
        Class<? extends Entity> type = n.type().getEntityClass();
        if (type == null) return;
        Entity made = spawn(at, type, -1, e -> {
            if (!(e instanceof LivingEntity l)) return;
            if (e instanceof Mob m) {
                m.setAware(false);
                m.setAI(false);
                // 這樣就不佔原版的生怪名額，生怪塔不受影響
                m.setRemoveWhenFarAway(false);
            }
            l.setCanPickupItems(false);
            l.setSilent(true);
            if (n.name() != null) l.setCustomName("§f" + Text.pick(n.name()));
            if (n.scale() != 1 && l.getAttribute(Attribute.SCALE) != null) l.getAttribute(Attribute.SCALE).setBaseValue(n.scale());
            if (e instanceof Ageable a) {
                if (n.baby()) a.setBaby();
                else a.setAdult();
            }
            if (e instanceof Slime s) s.setSize(2);
            if (e instanceof WanderingTrader t) t.setDespawnDelay(0);
            if (e instanceof Villager v && n.job() != null) {
                Villager.Profession job = org.bukkit.Registry.VILLAGER_PROFESSION.get(org.bukkit.NamespacedKey.minecraft(n.job()));
                if (job != null) v.setProfession(job);
            }
            if (e instanceof AbstractVillager v) {
                // 原版會自己補一批貨，先清空
                v.setRecipes(List.of());
            }
            EntityEquipment q = l.getEquipment();
            if (q != null) {
                q.clear();
                if (n.hat() != null) q.setHelmet(tough(n.hat()));
                if (n.hand() != null) q.setItemInMainHand(tough(n.hand()));
                if (e instanceof Mob) {
                    q.setHelmetDropChance(0);
                    q.setItemInMainHandDropChance(0);
                }
            }
            // 終界使者手上的方塊是另外記的
            if (e instanceof org.bukkit.entity.Enderman m && n.hand() != null) {
                org.bukkit.Material b = org.bukkit.Material.matchMaterial(n.hand());
                if (b != null && b.isBlock()) m.setCarriedBlock(b.createBlockData());
            }
            if (!n.hostile()) l.setInvulnerable(true);
        });
        if (!made.isValid()) return;
        npcs.put(made.getUniqueId(), n);
        open(made, n);
    }

    /** 擺出這個人的貨。村民和流浪商人用自己的，其他生物另外做一個交易視窗。 */
    private void open(Entity e, Library.Npc n) {
        List<MerchantRecipe> r = new ArrayList<>();
        for (String s : n.trades()) r.add(Doings.trade(s));
        if (n.shop() != null) {
            org.bukkit.World w = center.getWorld();
            Market.Stock s = plugin.library.market.stock(n.shop(), around, EncountersPlugin.biome(center), w.getTime() >= 13000 && w.getTime() < 23000, w.hasStorm(), plugin.rng);
            if (s != null) {
                stocks.put(e.getUniqueId(), s);
                r.addAll(s.trades());
            }
        }
        if (r.isEmpty()) return;
        Merchant m = e instanceof AbstractVillager v ? v : Doings.merchant(n.name() == null ? "" : Text.pick(n.name()));
        m.setRecipes(r);
        shops.put(e.getUniqueId(), m);
    }

    /** 帽子不會被太陽曬壞，怪物白天才不會燒起來。 */
    private static ItemStack tough(String id) {
        ItemStack i = Library.stack(id, 1);
        ItemMeta m = i.getItemMeta();
        if (m != null) {
            m.setUnbreakable(true);
            i.setItemMeta(m);
        }
        return i;
    }

    // ==================== 每半秒 ====================

    /** 回傳 false 就是該收了。 */
    boolean tick() {
        if (ended || !center.getWorld().isChunkLoaded(center.getBlockX() >> 4, center.getBlockZ() >> 4)) return false;
        age++;
        if (!touches.isEmpty() || !npcs.isEmpty()) point();
        if (kind.small()) return little();
        wonder();
        List<Player> near = new ArrayList<>();
        boolean around = false;
        double keep = Math.max(32, plugin.advanced().getDouble("leave.distance", 80));
        for (Player p : center.getWorld().getPlayers()) {
            if (p.getGameMode() == GameMode.SPECTATOR) continue;
            double d = p.getLocation().distanceSquared(center);
            if (d < keep * keep) around = true;
            if (d < 32 * 32) near.add(p);
        }
        if (around && !story.hear().isEmpty()) call();
        // 炊煙：很遠就看得到，才知道那裡有人
        if (around && age % 3 == 0) for (Air a : airs) if (a.beacon) a.at.getWorld().spawnParticle(Particle.CAMPFIRE_SIGNAL_SMOKE, a.at, 0, 0, 0.08, 0, 1, null, true);
        alone = around ? 0 : alone + 1;
        if (alone > plugin.advanced().getInt("leave.after-seconds", 120) * 2) return false;
        // 一直沒人發現，或待太久沒人理，也收掉
        if (near.isEmpty() && age > plugin.advanced().getInt("leave.longest-minutes", 20) * 120 && (age % 4 == 0 && unseen() || age > plugin.advanced().getInt("leave.longest-minutes", 20) * 240)) return false;
        if (near.isEmpty()) return true;
        if (!spins.isEmpty()) {
            // 風雨越大轉得越快
            angle += (float) Math.toRadians(center.getWorld().isThundering() ? 55 : center.getWorld().hasStorm() ? 32 : 14) + (age < gust ? 0.6f : 0);
            for (Moving m : spins) {
                Quaternionf t = m.pivot == null ? new Quaternionf(m.turn).rotateZ(angle) : new Quaternionf().rotateZ(angle).mul(m.turn);
                Vector3f mid = m.pivot == null ? m.center : new Quaternionf().rotateZ(angle).transform(new Vector3f(m.center).sub(m.pivot)).add(m.pivot);
                m.it.setInterpolationDelay(0);
                m.it.setInterpolationDuration(10);
                m.it.setTransformation(new Transformation(corner(mid, t, m.size), t, new Vector3f(m.size), new Quaternionf()));
            }
        }
        if (age % 2 != 0) return true;
        // 微風裡慢慢搖，一秒才動一次；風雨越大搖得越開
        if (!hung.isEmpty()) {
            float wide = center.getWorld().isThundering() ? 0.42f : center.getWorld().hasStorm() ? 0.24f : 0.1f;
            for (Hung h : hung) if (rung.getOrDefault(h.part, 0) <= age) lean(h, wide * (float) Math.sin(age * Math.PI / 4 + h.phase), 20);
        }
        if (!watchers.isEmpty()) watch(near);
        for (Air a : airs) {
            if (a.smoke && !a.beacon) a.at.getWorld().spawnParticle(Particle.CAMPFIRE_COSY_SMOKE, a.at, 0, 0, 0.05, 0, 1);
            if (a.sound != null && age % 6 == 0) Doings.sound(a.at, a.sound, 0.7f, 1);
        }
        for (Player p : near) {
            double d = p.getLocation().distanceSquared(center);
            if (d < 15 * 15 && found.add(p.getUniqueId())) discover(p);
            if (d < 8 * 8 && !angry && story.lines().containsKey("ambush") && fair(p)) {
                say(p, null, story.lines().get("ambush"));
                anger(p);
            }
        }
        if (!angry) for (Map.Entry<UUID, Library.Npc> n : npcs.entrySet()) {
            // 睡著的不會轉頭
            if (story.lines().containsKey("asleep") || !(Bukkit.getEntity(n.getKey()) instanceof LivingEntity l)) continue;
            Player best = null;
            for (Player p : near) if (p.getLocation().distanceSquared(l.getLocation()) < 100 && (best == null || p.getLocation().distanceSquared(l.getLocation()) < best.getLocation().distanceSquared(l.getLocation()))) best = p;
            if (best == null) continue;
            Location look = l.getLocation().setDirection(best.getEyeLocation().toVector().subtract(l.getEyeLocation().toVector()));
            l.setRotation(look.getYaw(), look.getPitch());
        }
        return true;
    }

    /** 小東西：兩秒看一次就夠了。拿光了、沒人在附近、放太久都會收掉。 */
    private boolean little() {
        if (all.isEmpty()) return false;
        if (age % 4 != 0) return true;
        double keep = Math.max(32, plugin.advanced().getDouble("small.leave-distance", 72));
        boolean around = false;
        for (Player p : center.getWorld().getPlayers()) {
            if (p.getGameMode() == GameMode.SPECTATOR) continue;
            double d = p.getLocation().distanceSquared(center);
            around |= d < keep * keep;
            if (d > 14 * 14 || touches.values().stream().allMatch(t -> t.used)) continue;
            // 偶爾閃一下，讓人知道這個可以碰
            if (age % 8 == 0) p.spawnParticle(Particle.ELECTRIC_SPARK, center.clone().add(0, 0.6, 0), 2, 0.3, 0.2, 0.3, 0);
            if (d < 4.5 * 4.5 && found.add(p.getUniqueId())) Doings.bar(p, "§f" + Text.pick(story.name()) + " §7· " + (story.hint() == null ? Text.say("small-hint") : Text.pick(story.hint())));
        }
        alone = around ? 0 : alone + 1;
        if (alone > Math.max(1, plugin.advanced().getInt("small.leave-seconds", 30) / 2)) return false;
        return age < Math.max(1, plugin.advanced().getInt("small.longest-minutes", 15)) * 120 || !unseen();
    }

    /** 敲一下也算按的：小東西，和寫了 chip 的擺設。 */
    boolean brittle(Entity e) {
        Touch t = touches.get(e.getUniqueId());
        return t != null && (kind.small() || !t.spot.acts().isEmpty() && t.spot.acts().get(0).startsWith("chip "));
    }

    /** 「chip 幾下 獎品 [聲音]」：每敲一下掉一次東西、少一點，敲完就沒了。標了 take 的先掉，其他的留著。 */
    private void chip(Player p, Touch t, Entity e) {
        String[] w = t.spot.acts().get(0).split("\\s+");
        // 數字寫錯就當作敲一下
        int need = w.length > 1 && w[1].matches("\\d{1,2}") ? Math.max(1, Math.min(12, Integer.parseInt(w[1]))) : 1;
        Location at = e.getLocation().add(0, t.spot.h() / 2, 0);
        t.chips++;
        List<Entity> body = goods.getOrDefault(t.part, byPart.getOrDefault(t.part, List.of()));
        Doings.sound(at, w.length > 3 ? w[3] : "block.wood.hit", 1, 0.9f + t.chips * 0.08f);
        crumbs(at, body, t.spot.w() / 4);
        if (w.length > 2) Doings.spill(plugin, at, w[2]);
        if (kind.small() && plugin.finds.add(p.getUniqueId(), kind.id() + "." + story.id())) p.playSound(p.getLocation(), "block.amethyst_block.chime", 0.6f, 1.3f);
        if (t.chips < need) {
            // 每敲一下少一點，剩下的抖一下
            List<Entity> loose = new ArrayList<>();
            if (goods.containsKey(t.part)) for (int i = 0, n = Math.max(1, body.size() / (need - t.chips + 1)); i < n && i < body.size() - 1; i++) loose.add(body.get(body.size() - 1 - i));
            if (!loose.isEmpty()) {
                goods.get(t.part).removeAll(loose);
                byPart.getOrDefault(t.part, new ArrayList<>()).removeAll(loose);
                gone(loose);
            }
            shake(t.part);
            return;
        }
        t.used = true;
        for (String a : t.spot.acts().subList(1, t.spot.acts().size())) act(p, t.part, a);
        if (kind.small() && !story.lines().getOrDefault("done", List.of()).isEmpty()) Doings.bar(p, "§7" + Doings.line(plugin, Library.pick(story.lines().get("done"), plugin.rng)));
        if (goods.containsKey(t.part)) taken(t.part, at);
        else drop(t.part);
    }

    private void crumbs(Location at, List<Entity> body, double wide) {
        BlockData b = null;
        for (Entity e : body) if (e instanceof BlockDisplay d && (b == null || plugin.rng.nextInt(3) == 0)) b = d.getBlock();
        if (b == null || b.getMaterial().isAir()) at.getWorld().spawnParticle(Particle.POOF, at, 4, wide, 0.1, wide, 0.01);
        else at.getWorld().spawnParticle(Particle.BLOCK, at, 14, wide, 0.15, wide, 0, b);
    }

    private void shake(int part) {
        List<Display> l = new ArrayList<>();
        for (Entity e : byPart.getOrDefault(part, List.of())) if (e instanceof Display d) l.add(d);
        float s = plugin.rng.nextBoolean() ? 0.09f : -0.09f;
        for (int i = 0; i < 2; i++) {
            Quaternionf lean = new Quaternionf().rotationZ(i == 0 ? s : -s);
            Bukkit.getScheduler().runTaskLater(plugin, () -> {
                for (Display d : l) if (d.isValid()) {
                    Transformation t = d.getTransformation();
                    d.setInterpolationDelay(0);
                    d.setInterpolationDuration(2);
                    d.setTransformation(new Transformation(lean.transform(new Vector3f(t.getTranslation())), new Quaternionf(lean).mul(t.getLeftRotation()), t.getScale(), t.getRightRotation()));
                }
            }, 1 + i * 3L);
        }
    }

    /** 鍋裡煮好的，一人一碗。 */
    private void bowl(Player p) {
        if (!served.add(p.getUniqueId())) {
            Text.send(p, "soup-once");
            return;
        }
        List<Library.Taste> l = new ArrayList<>(plugin.library.soups.values());
        p.setFoodLevel(Math.min(20, p.getFoodLevel() + 6));
        Doings.sound(p.getLocation(), "entity.generic.drink", 1, 1);
        if (l.isEmpty()) return;
        Library.Taste t = Library.pick(l, plugin.rng);
        for (String e : t.effects()) p.addPotionEffect(Doings.effect(e));
        Text.send(p, "soup-drink", Text.pick(t.name()));
        if (!t.say().isEmpty()) p.sendMessage("§7" + Doings.line(plugin, t.say()));
    }

    /** 遠遠就聽得到：打鐵、說笑。每個人聽到的大小照距離調，遠的小聲、近的也不吵。 */
    private void call() {
        if (angry || npcs.isEmpty()) return;
        if (hits <= 0) {
            if (age < heardAt) return;
            tune = Library.pick(story.hear(), plugin.rng);
            hits = plugin.rng.nextInt(tune.least(), Math.max(tune.least(), tune.most()) + 1);
        }
        for (Player p : center.getWorld().getPlayers()) {
            double d = p.getLocation().distance(center);
            if (d < 72 && !found.contains(p.getUniqueId()) && rounds.getOrDefault(p.getUniqueId(), 0) < 4) p.playSound(center, tune.sound(), SoundCategory.NEUTRAL, d > 20 ? (float) (d / 12) : 0.5f, (float) plugin.rng.nextDouble(tune.low(), tune.high() + 0.001));
        }
        if (--hits > 0) return;
        // 每個人最多聽四輪，走到了就不響；一直重複會煩
        for (Player p : center.getWorld().getPlayers()) if (p.getLocation().distanceSquared(center) < 72 * 72) rounds.merge(p.getUniqueId(), 1, Integer::sum);
        heardAt = age + 2 * plugin.rng.nextInt(tune.from(), tune.to() + 1);
    }

    private final Map<UUID, Integer> rounds = new HashMap<>();
    private Library.Heard tune;
    private int hits, heardAt = 6;

    /** 現在收掉不會有人看到。 */
    private boolean unseen() {
        double view = plugin.view();
        for (Entity e : all) if (e.isValid() && (e instanceof LivingEntity || e instanceof Display) && !Ground.hidden(e.getLocation(), 1.6, view * 90)) return false;
        return true;
    }

    private void discover(Player p) {
        boolean first = plugin.finds.add(p.getUniqueId(), kind.id() + "." + story.id());
        Doings.bar(p, "§e" + Text.pick(kind.name()) + " §7· §f" + Text.pick(story.name()));
        if (!story.see().isEmpty()) p.sendMessage("§7§o" + Doings.line(plugin, Library.pick(story.see(), plugin.rng)));
        p.playSound(p.getLocation(), first ? "block.amethyst_block.chime" : "block.bamboo_wood.hit", 0.7f, first ? 1.2f : 0.8f);
        if (first) Text.send(p, "found", plugin.finds.count(p.getUniqueId()), plugin.total());
    }

    /** 可以被打的玩家。 */
    private static boolean fair(Player p) { return p.getGameMode() == GameMode.SURVIVAL || p.getGameMode() == GameMode.ADVENTURE; }

    // ==================== 提示 ====================

    /** 每個人正看著哪一個，和那句話下次什麼時候要再送，不然會自己淡掉。 */
    private final Map<UUID, UUID> eyeing = new HashMap<>();

    /** 準心對到可以按的東西，就在快捷欄上面說右鍵會做什麼；移開就收掉。只算走到旁邊的人。 */
    private void point() {
        if (!plugin.settings().getBoolean("hints", true)) return;
        double reach = Math.max(12, reach());
        for (Player p : center.getWorld().getPlayers()) {
            UUID id = p.getUniqueId();
            boolean had = eyeing.containsKey(id);
            if (p.getGameMode() == GameMode.SPECTATOR || p.getLocation().distanceSquared(center) > reach * reach) {
                if (had) eyeing.remove(id);
                continue;
            }
            boolean busy = Doings.talking.getOrDefault(id, 0L) > System.currentTimeMillis();
            Entity e = facing(p);
            String s = e == null ? null : purpose(p, e);
            if (s == null) {
                if (had && !busy) Doings.hint(p, "");
                eyeing.remove(id);
                continue;
            }
            if (busy || e.getUniqueId().equals(eyeing.get(id)) && age % 4 != 0) continue;
            eyeing.put(id, e.getUniqueId());
            Doings.hint(p, "§7" + s);
        }
    }

    private double wide;

    /** 最遠的那個可以按的東西離中心多遠，再加上手的長度。 */
    private double reach() {
        if (wide == 0) for (Entity e : all) if (has(e)) wide = Math.max(wide, e.getLocation().distance(center) + 6);
        return wide;
    }

    /** 手碰得到的東西裡，準心先對到的那一個。中間隔著方塊就不算。 */
    private Entity facing(Player p) {
        Location eye = p.getEyeLocation();
        org.bukkit.util.Vector from = eye.toVector(), look = eye.getDirection();
        Entity best = null;
        double least = 3.5;
        for (Entity e : all) {
            if (!has(e) || !e.isValid() || e.getLocation().distanceSquared(eye) > 49) continue;
            org.bukkit.util.RayTraceResult r = e.getBoundingBox().rayTrace(from, look, least);
            double d = e.getBoundingBox().contains(from) ? 0 : r == null ? -1 : r.getHitPosition().distance(from);
            if (d < 0 || d >= least) continue;
            least = d;
            best = e;
        }
        return best == null || least > 0.05 && center.getWorld().rayTraceBlocks(eye, look, least, org.bukkit.FluidCollisionMode.NEVER, true) != null ? null : best;
    }

    /** 右鍵會做什麼，寫成一句話。沒有事可做就是 null。 */
    private String purpose(Player p, Entity e) {
        Library.Npc n = npcs.get(e.getUniqueId());
        if (n != null) {
            if (angry && n.hostile()) return null;
            Market.Stock s = stocks.get(e.getUniqueId());
            if (s != null && s.fish() && buys(p.getInventory().getItemInMainHand()) != null) return Text.say("hint-sell");
            return Text.say(shops.containsKey(e.getUniqueId()) ? "hint-shop" : "hint-talk");
        }
        Touch t = touches.get(e.getUniqueId());
        if (t == null || t.used) return null;
        if (t.spot.hint() != null) return Text.pick(t.spot.hint());
        // 小東西走近時已經說過要敲一下了
        if (kind.small()) return null;
        String what = "say";
        for (String a : t.spot.acts()) {
            String verb = a.split(" ", 2)[0];
            if (List.of("sound", "effect", "remove", "say").contains(verb)) {
                if (verb.equals("effect") && what.equals("say")) what = "effect";
                continue;
            }
            what = verb;
            break;
        }
        if (what.equals("cook") && stew.size() >= 3) what = "bowl";
        String s = Text.say("hint-" + what);
        return s.equals("hint-" + what) ? Text.say("hint-say") : s;
    }

    // ==================== 互動 ====================

    boolean owns(Entity e) { return all.contains(e); }

    boolean has(Entity e) { return touches.containsKey(e.getUniqueId()) || npcs.containsKey(e.getUniqueId()); }

    void click(Player p, Entity e) {
        Library.Npc n = npcs.get(e.getUniqueId());
        if (n != null) {
            talk(p, e, n);
            return;
        }
        Touch t = touches.get(e.getUniqueId());
        if (t == null) return;
        if (t.used) {
            Doings.bar(p, "§7" + Text.say("empty"));
            return;
        }
        if (!t.spot.acts().isEmpty() && t.spot.acts().get(0).startsWith("chip ")) {
            chip(p, t, e);
            return;
        }
        if (!t.spot.acts().isEmpty() && t.spot.acts().get(0).startsWith("dig ")) {
            dig(p, t);
            return;
        }
        if (t.spot.once()) {
            t.used = true;
            taken(t.part, e.getLocation().add(0, t.spot.h() / 2, 0));
        }
        for (String a : t.spot.acts()) act(p, t.part, a);
    }

    private void say(Player p, String who, List<String> lines) {
        if (lines == null || lines.isEmpty()) return;
        String s = Doings.line(plugin, Library.pick(lines, plugin.rng));
        p.sendMessage(who == null ? "§7" + s : "§f" + who + "§7" + Text.colon() + s);
    }

    private void talk(Player p, Entity e, Library.Npc n) {
        if (angry && n.hostile()) return;
        String name = n.name() == null ? null : Text.pick(n.name());
        ItemStack hand = p.getInventory().getItemInMainHand();
        if (n.hostile() && (hand.getType().isEdible() || e instanceof org.bukkit.entity.PiglinAbstract && (hand.getType() == org.bukkit.Material.GOLD_INGOT || hand.getType() == org.bukkit.Material.GOLD_NUGGET))) {
            if (!fed.add(e.getUniqueId())) say(p, name, story.lines().get("full"));
            else {
                take(p, hand);
                e.getWorld().spawnParticle(Particle.HEART, e.getLocation().add(0, 1.6, 0), 4, 0.3, 0.2, 0.3);
                Doings.sound(e.getLocation(), "entity.generic.eat", 1, 0.9f);
                say(p, name, story.lines().get("friend"));
                gift(p);
            }
            return;
        }
        Market.Stock s = stocks.get(e.getUniqueId());
        if (s != null && s.fish() && sellFish(p, hand)) return;
        if (n.caged()) say(p, name, n.lines());
        else if (!n.gossip() || !gossip(p, name)) say(p, name, n.lines());
        Merchant m = shops.get(e.getUniqueId());
        if (m == null) return;
        if (m.getTrader() != null && m.getTrader() != p) {
            Text.send(p, "shop-busy");
            return;
        }
        if (s != null) {
            say(p, name, s.says());
            if (s.fish() && !fishSold.containsKey(p.getUniqueId())) {
                fishSold.put(p.getUniqueId(), 0);
                Text.send(p, "fish-hint");
            }
        }
        p.openMerchant(m, true);
    }

    /** 手上的魚他收不收：特殊魚一條一條收，普通的魚八條一次。不是魚就是 null。 */
    private static Friends.Fish buys(ItemStack hand) {
        Friends.Fish f = Friends.fish(hand);
        if (f != null) return f;
        // 不放進交易視窗，不然自動放料會把特殊魚也放進去
        boolean raw = switch (hand.getType()) {
            case COD, SALMON, TROPICAL_FISH, PUFFERFISH -> !hand.hasItemMeta();
            default -> false;
        };
        return raw && hand.getAmount() >= 8 ? new Friends.Fish("plain", false) : null;
    }

    /** 拿著魚右鍵就是賣，跟商團的魚販一樣。不是魚就是 false，照常打開攤子。 */
    private boolean sellFish(Player p, ItemStack hand) {
        Friends.Fish f = buys(hand);
        if (f == null) return false;
        int each = f.rarity().equals("plain") ? 8 : 1;
        UUID id = p.getUniqueId();
        int sold = fishSold.getOrDefault(id, 0), most = plugin.library.market.fishEach;
        Library.Table prize = plugin.library.loot.get("fish-" + f.rarity());
        // 傳說和神話的太珍貴，不收，免得手滑賣掉
        if (prize == null || prize.drops().isEmpty()) {
            Text.send(p, "fish-keep");
            return true;
        }
        if (sold >= most) {
            Text.send(p, "fish-enough", most);
            return true;
        }
        fishSold.put(id, sold + 1);
        // 創造模式也真的收走，不然可以一直賣
        hand.setAmount(hand.getAmount() - each);
        Doings.loot(plugin, p, "fish-" + f.rarity());
        if (f.big()) Doings.loot(plugin, p, "fish-big");
        Doings.sound(p.getLocation(), "entity.villager.yes", 0.8f, 1);
        Text.send(p, "fish-sold", most - sold - 1);
        return true;
    }

    private static void take(Player p, ItemStack hand) {
        if (p.getGameMode() != GameMode.CREATIVE) hand.setAmount(hand.getAmount() - 1);
    }

    private void gift(Player p) {
        if (gifted || story.gift() == null) return;
        gifted = true;
        say(p, null, story.lines().get("thanks"));
        Doings.loot(plugin, p, story.gift());
    }

    private void act(Player p, int part, String line) {
        int gap = line.indexOf(' ');
        String verb = gap < 0 ? line : line.substring(0, gap), rest = gap < 0 ? "" : line.substring(gap + 1);
        switch (verb) {
            case "say" -> {
                // 小東西很常遇到，話寫在快捷欄上面，不洗聊天欄
                if (kind.small()) Doings.bar(p, "§7" + Doings.line(plugin, rest));
                else p.sendMessage("§7" + Doings.line(plugin, rest));
            }
            case "bowl" -> bowl(p);
            case "spill" -> Doings.spill(plugin, center.clone().add(0, 0.5, 0), rest);
            case "letter" -> {
                ItemStack b = Doings.book(plugin, rest, center.getWorld());
                if (b != null) Doings.pop(plugin, center.clone().add(0, 0.5, 0), b);
            }
            case "loot" -> Doings.loot(plugin, p, rest);
            case "sound" -> Doings.sound(p.getLocation(), rest, 1, 1);
            case "effect" -> {
                PotionEffect f = Doings.effect(rest);
                if (f != null) p.addPotionEffect(f);
            }
            case "book" -> {
                ItemStack b = Doings.book(plugin, rest, center.getWorld());
                if (b == null) return;
                Doings.give(p, b);
                Doings.sound(p.getLocation(), "item.book.page_turn", 1, 1);
                Text.send(p, "book");
            }
            case "remove" -> drop(part);
            case "anger" -> anger(p);
            case "rest" -> rest(p);
            case "cook" -> cook(p);
            case "offer" -> offer(p);
            case "steal" -> steal(p, part);
            case "cargo" -> cargo(p, part);
            case "knock" -> knock(p, part);
            case "fish" -> fish(p);
            case "gossip" -> {
                if (!gossip(p, null)) {
                    String j = plugin.library.rumors.joke(center.getWorld());
                    if (j != null) p.sendMessage("§7" + j);
                }
            }
            case "mend" -> mend(p);
            case "feed" -> feed(p);
            case "sky" -> sky(p, rest.trim());
            case "whirl" -> {
                gust = age + 12;
                Doings.sound(center, "block.wooden_trapdoor.open", 0.8f, 0.6f);
            }
            case "chime" -> chime(part);
            case "need" -> need(p, rest);
            case "free" -> free(p, part);
            case "tiny" -> {
                say(p, null, story.lines().get("tiny"));
                Doings.sound(p.getLocation(), "entity.villager.no", 0.6f, 1.9f);
            }
            default -> { }
        }
    }

    /** 裡面的東西被拿走了：標了 take 的那幾塊不見，其他留著。 */
    private void taken(int part, Location at) {
        at.getWorld().spawnParticle(Particle.POOF, at, 5, 0.25, 0.15, 0.25, 0.01);
        List<Entity> l = goods.remove(part);
        if (l == null) return;
        List<Entity> rest = byPart.get(part);
        if (rest != null) rest.removeAll(l);
        gone(l);
    }

    /** 拿走一整件。 */
    private void drop(int part) {
        goods.remove(part);
        List<Entity> l = byPart.remove(part);
        if (l != null) gone(l);
    }

    private void gone(List<Entity> l) {
        for (Entity e : l) {
            touches.remove(e.getUniqueId());
            e.remove();
        }
        all.removeAll(l);
        spins.removeIf(m -> l.contains(m.it));
        hung.removeIf(h -> l.contains(h.m.it));
    }

    private void rest(Player p) {
        long now = System.currentTimeMillis(), last = rested.getOrDefault(p.getUniqueId(), 0L);
        if (now - last < 60_000) {
            Text.send(p, "rested");
            return;
        }
        rested.put(p.getUniqueId(), now);
        p.addPotionEffect(Doings.effect("regeneration 10"));
        Text.send(p, "rest");
        if (!angry && story.lines().containsKey("rest")) say(p, null, story.lines().get("rest"));
    }

    private void cook(Player p) {
        ItemStack hand = p.getInventory().getItemInMainHand();
        Location at = p.getLocation();
        if (stew.size() >= 3) {
            if (!served.add(p.getUniqueId())) {
                Text.send(p, "soup-once");
                return;
            }
            Library.Taste main = null;
            int most = 0;
            for (Library.Taste t : stew) {
                int n = (int) stew.stream().filter(x -> x == t).count();
                if (n > most) {
                    most = n;
                    main = t;
                }
            }
            // 三樣都不一樣就看運氣
            if (most == 1) main = Library.pick(new ArrayList<>(plugin.library.soups.values()), plugin.rng);
            p.setFoodLevel(Math.min(20, p.getFoodLevel() + 6));
            for (String e : main.effects()) {
                PotionEffect f = Doings.effect(e);
                p.addPotionEffect(most == 3 ? new PotionEffect(f.getType(), f.getDuration() * 2, f.getAmplifier(), true, true, true) : f);
            }
            Doings.sound(at, "entity.generic.drink", 1, 1);
            Text.send(p, "soup-drink", Text.pick(main.name()));
            if (!main.say().isEmpty()) p.sendMessage("§7" + Doings.line(plugin, main.say()));
            return;
        }
        Library.Taste t = null;
        for (Library.Taste x : plugin.library.soups.values()) if (x.items().contains(hand.getType())) {
            t = x;
            break;
        }
        if (t == null || hand.getType().isAir()) {
            Text.send(p, hand.getType().isAir() ? "soup-more" : "soup-no", 3 - stew.size());
            return;
        }
        take(p, hand);
        stew.add(t);
        for (BlockDisplay s : soups) {
            try {
                s.setBlock(data(t.color()));
            } catch (IllegalArgumentException e) {
                // 顏色寫錯就不換色
            }
            s.getWorld().spawnParticle(Particle.SPLASH, s.getLocation().add(0, 1.3, 0), 12, 0.2, 0.1, 0.2);
        }
        Doings.sound(at, "entity.generic.splash", 0.5f, 1.4f);
        if (stew.size() >= 3) Text.send(p, "soup-ready");
        else Text.send(p, "soup-more", 3 - stew.size());
    }

    private void offer(Player p) {
        if (wants == null) return;
        if (served.contains(p.getUniqueId())) {
            Text.send(p, "shrine-done");
            return;
        }
        ItemStack hand = p.getInventory().getItemInMainHand();
        if (hand.getType().isAir()) {
            Text.send(p, "shrine-wants", Text.pick(wants.name()));
            return;
        }
        if (!wants.items().contains(hand.getType())) {
            Text.send(p, "shrine-no", Text.pick(wants.name()));
            return;
        }
        served.add(p.getUniqueId());
        take(p, hand);
        for (String e : wants.effects()) p.addPotionEffect(Doings.effect(e));
        p.getWorld().spawnParticle(Particle.HAPPY_VILLAGER, center.clone().add(0, 1, 0), 18, 0.6, 0.6, 0.6);
        Doings.sound(center, "block.beacon.activate", 0.6f, 1.5f);
        p.sendMessage("§7" + Doings.line(plugin, wants.say()));
        say(p, null, story.lines().get("offer"));
        gift(p);
    }

    private void steal(Player p, int part) {
        if (gifted) {
            Doings.bar(p, "§7" + Text.say("empty"));
            return;
        }
        gifted = true;
        taken(part, p.getLocation().add(p.getLocation().getDirection()).add(0, 0.5, 0));
        Doings.loot(plugin, p, story.gift() == null ? "picnic" : story.gift());
        say(p, null, story.lines().get("steal"));
        anger(p);
    }

    private void cargo(Player p, int part) {
        drop(part);
        cargo--;
        Doings.sound(p.getLocation(), "entity.item_frame.remove_item", 1, 0.8f);
        if (cargo > 0) Text.send(p, "cargo", cargo);
        else {
            Text.send(p, "cargo-done");
            gift(p);
        }
    }

    private void knock(Player p, int part) {
        List<String> says = story.lines().getOrDefault("knock", List.of());
        Doings.sound(p.getLocation(), "block.wood.hit", 1, 0.7f);
        if (knocks < says.size()) p.sendMessage("§7" + Doings.line(plugin, says.get(knocks)));
        knocks++;
        if (knocks != says.size() || doors.isEmpty()) {
            if (knocks > says.size()) Text.send(p, "door-quiet");
            return;
        }
        swing(true);
        for (String a : story.lines().getOrDefault("open", List.of())) act(p, part, a);
        gift(p);
        Bukkit.getScheduler().runTaskLater(plugin, () -> {
            if (!ended) swing(false);
        }, 60);
    }

    private void swing(boolean open) {
        for (BlockDisplay d : doors) if (d.getBlock() instanceof org.bukkit.block.data.type.Door s) {
            s.setOpen(open);
            d.setBlock(s);
        }
        Doings.sound(center, open ? "block.wooden_door.open" : "block.wooden_door.close", 1, 0.9f);
    }

    private void fish(Player p) {
        int n = casts.getOrDefault(p.getUniqueId(), 0);
        if (n < 0) return;
        if (n >= 3) {
            Text.send(p, "ice-done");
            return;
        }
        // 等的時候先記成負的，不能連點
        casts.put(p.getUniqueId(), -1);
        Text.send(p, "ice-wait");
        Doings.sound(p.getLocation(), "entity.fishing_bobber.throw", 0.6f, 0.8f);
        UUID id = p.getUniqueId();
        Bukkit.getScheduler().runTaskLater(plugin, () -> {
            if (ended) return;
            casts.put(id, n + 1);
            Player now = Bukkit.getPlayer(id);
            if (now == null || now.isDead() || !now.getWorld().equals(center.getWorld()) || now.getLocation().distanceSquared(center) > 100) return;
            Doings.sound(now.getLocation(), "entity.fishing_bobber.splash", 0.7f, 1);
            say(now, null, story.lines().get("catch"));
            Doings.loot(plugin, now, story.gift() == null ? "ice" : story.gift());
        }, 50 + plugin.rng.nextInt(40));
    }

    // ==================== 旅途上的幫忙 ====================

    /** 商隊會走動，所以差不多的地方就算講過了。 */
    private static boolean known(Set<Location> told, Rumors.Hint h) { return told.stream().anyMatch(t -> t.getWorld().equals(h.at().getWorld()) && Rumors.flat(t, h.at()) < 60); }

    /** 講一則這位玩家還沒聽過的，並用幾點光指個方向。每人最多三則，沒得講就是 false。 */
    private boolean gossip(Player p, String who) {
        Set<Location> told = heard.computeIfAbsent(p.getUniqueId(), k -> new HashSet<>());
        if (told.size() >= 3) return false;
        List<Rumors.Hint> l = new ArrayList<>(hints), mine = plugin.library.rumors.personal(p, this);
        // 跟自己有關的多半先講
        if (!mine.isEmpty() && plugin.rng.nextInt(3) > 0) l = mine;
        else l.addAll(mine);
        l.removeIf(h -> known(told, h));
        if (l.isEmpty()) {
            l = new ArrayList<>(hints);
            l.addAll(mine);
            l.removeIf(h -> known(told, h));
        }
        if (l.isEmpty()) return false;
        Rumors.Hint h = Library.pick(l, plugin.rng);
        told.add(h.at());
        String s = Rumors.tell(h, p.getLocation());
        p.sendMessage(who == null ? "§7" + s : "§f" + who + "§7" + Text.colon() + s);
        Location eye = p.getEyeLocation().add(0, -0.3, 0);
        org.bukkit.util.Vector way = h.at().toVector().subtract(eye.toVector()).setY(0).normalize();
        for (int i = 3; i <= 14; i++) p.spawnParticle(Particle.WAX_ON, eye.clone().add(way.clone().multiply(i * 0.5)), 1, 0, 0, 0, 0);
        return true;
    }

    /** 修一點手上的東西，一人一次。 */
    private void mend(Player p) {
        if (served.contains(p.getUniqueId())) {
            Text.send(p, "mend-once");
            return;
        }
        ItemStack hand = p.getInventory().getItemInMainHand();
        ItemMeta m = hand.getItemMeta();
        if (!(m instanceof org.bukkit.inventory.meta.Damageable d) || !d.hasDamage() || hand.getType().getMaxDurability() <= 0) {
            Text.send(p, "mend-hold");
            return;
        }
        served.add(p.getUniqueId());
        d.setDamage(Math.max(0, d.getDamage() - Math.max(20, hand.getType().getMaxDurability() / 5)));
        hand.setItemMeta(m);
        Doings.sound(p.getLocation(), "block.anvil.use", 0.5f, 1.2f);
        Text.send(p, "mend");
    }

    /** 餵飽坐騎：騎著的，或旁邊自己馴服的。 */
    private void feed(Player p) {
        LivingEntity mount = p.getVehicle() instanceof LivingEntity l ? l : null;
        if (mount == null) for (Entity e : p.getNearbyEntities(8, 4, 8)) if (e instanceof org.bukkit.entity.Tameable t && p.equals(t.getOwner())) {
            mount = (LivingEntity) t;
            break;
        }
        if (mount == null) {
            Text.send(p, "feed-none");
            return;
        }
        mount.addPotionEffect(Doings.effect("regeneration 20 2"));
        mount.addPotionEffect(Doings.effect("speed 180"));
        mount.getWorld().spawnParticle(Particle.HEART, mount.getLocation().add(0, 1.4, 0), 6, 0.4, 0.3, 0.4);
        Doings.sound(mount.getLocation(), "entity.horse.eat", 1, 1);
        Text.send(p, "feed");
    }

    /**
     * 看天。每種擺設只講自己知道的，寫在動作列：sun 日晷、rain 雨量筒、change 風向雞。
     * 什麼都沒寫就照舊全部講在聊天欄，自己改過擺設的人不受影響。
     */
    private void sky(Player p, String what) {
        org.bukkit.World w = center.getWorld();
        long t = w.getTime();
        boolean day = t < 12542 || t >= 23460, all = what.isEmpty();
        List<String> out = new ArrayList<>();
        if (all || what.equals("sun")) {
            long left = day ? Math.floorMod(12542 - t, 24000L) : 23460 - t;
            if (day || all) out.add(Text.say(day ? "sky-day" : "sky-night", Math.max(1, Math.round(left / 1200.0))));
            if (!day || all) out.add(Text.say("moon-" + Math.floorMod(w.getFullTime() / 24000, 8L)));
        }
        // 用指令放晴時，真正的倒數在另一個計時
        int turn = Math.max(w.getWeatherDuration(), w.hasStorm() ? 0 : w.getClearWeatherDuration());
        boolean soon = turn > 0 && turn < 6000;
        if (all || what.equals("rain")) out.add(Text.say(w.hasStorm() ? w.isThundering() ? "sky-thunder" : "sky-rain" : soon ? "sky-soon" : "sky-clear", Math.max(1, Math.round(turn / 1200.0))));
        if (what.equals("change")) out.add(Text.say(w.hasStorm() ? soon ? "vane-ending" : "vane-lasting" : soon ? "vane-turning" : "vane-steady"));
        if (all && center.getChunk().isSlimeChunk()) out.add(Text.say("sky-slime"));
        for (String s : out) {
            if (all) p.sendMessage("§7" + s);
            else Doings.bar(p, "§f" + s);
        }
        if (what.equals("change")) Doings.sound(center, "block.copper.hit", 0.6f, 1.4f);
    }

    /** 風鈴響一聲。腳下是史萊姆區塊時，聲音會黏黏的。 */
    private void chime(int part) {
        boolean slime = center.getChunk().isSlimeChunk();
        if (slime) Doings.sound(center, "entity.slime.squish", 0.6f, 0.7f);
        Doings.sound(center, "block.amethyst_block.chime", 1, slime ? 0.5f : 1.2f);
        List<Hung> l = hung.stream().filter(h -> h.part == part).toList();
        // 還在搖就只響一聲，不要疊上去
        if (l.isEmpty() || rung.getOrDefault(part, 0) > age) return;
        rung.put(part, age + 7);
        new org.bukkit.scheduler.BukkitRunnable() {
            int n;

            @Override
            public void run() {
                if (ended || n >= 14) {
                    cancel();
                    return;
                }
                // 盪出去再盪回來，一次比一次小；長的那幾串慢半拍
                for (Hung h : l) lean(h, (float) (0.75 * Math.exp(-n * 0.2) * Math.sin((n + 1) * Math.PI / 3 - Math.abs(h.phase) * 0.15)), 5);
                if (n == 1 || n == 3) Doings.sound(center, "block.amethyst_block.chime", 0.7f, (slime ? 0.5f : 1.2f) * (n == 1 ? 1.26f : 0.84f));
                n++;
            }
        }.runTaskTimer(plugin, 1, 5);
    }

    /** 從掛的地方前後搖。 */
    private static void lean(Hung h, float angle, int ticks) {
        Moving m = h.m;
        if (!m.it.isValid()) return;
        // 以這件擺設自己的左右當軸，擺設轉了方向也對
        Quaternionf r = new Quaternionf().rotateX(angle), t = new Quaternionf(r).mul(m.turn);
        Vector3f mid = r.transform(new Vector3f(m.center).sub(m.pivot)).add(m.pivot);
        m.it.setInterpolationDelay(0);
        m.it.setInterpolationDuration(ticks);
        m.it.setTransformation(new Transformation(corner(mid, t, m.size), t, new Vector3f(m.size), new Quaternionf()));
    }

    /** 有人缺一樣東西，拿給他就有謝禮，整個場景一次。 */
    private void need(Player p, String id) {
        Library.Taste t = plugin.library.needs.get(id);
        if (t == null) return;
        if (gifted) {
            Text.send(p, "need-done");
            return;
        }
        ItemStack hand = p.getInventory().getItemInMainHand();
        if (!t.items().contains(hand.getType())) {
            Text.send(p, "need-wants", Text.pick(t.name()));
            return;
        }
        take(p, hand);
        for (String e : t.effects()) p.addPotionEffect(Doings.effect(e));
        if (!t.say().isEmpty()) p.sendMessage("§7" + Doings.line(plugin, t.say()));
        Doings.sound(p.getLocation(), "entity.experience_orb.pickup", 0.6f, 1.2f);
        gift(p);
    }

    /** 打開籠子：拿掉那一件，關著的都放出來。裡面是怪物就會撲上來。 */
    private void free(Player p, int part) {
        drop(part);
        Doings.sound(p.getLocation(), "block.iron_door.open", 0.8f, 1.1f);
        boolean trap = false;
        for (Map.Entry<UUID, Library.Npc> n : npcs.entrySet()) {
            trap |= n.getValue().hostile();
            if (!n.getValue().caged() || n.getValue().hostile() || !(Bukkit.getEntity(n.getKey()) instanceof Mob m)) continue;
            m.setAI(true);
            m.setAware(true);
            m.setSilent(false);
            m.getWorld().spawnParticle(Particle.HEART, m.getLocation().add(0, 1, 0), 5, 0.3, 0.3, 0.3);
        }
        say(p, null, story.lines().get("freed"));
        gift(p);
        if (trap) anger(p);
    }

    /** 要挖三下。拿刷子一下抵兩下。 */
    private void dig(Player p, Touch t) {
        boolean brush = p.getInventory().getItemInMainHand().getType() == org.bukkit.Material.BRUSH;
        int n = digs.merge(p.getUniqueId(), brush ? 2 : 1, Integer::sum);
        Doings.sound(p.getLocation(), "item.brush.brushing.generic", 1, 0.9f + n * 0.1f);
        p.getWorld().spawnParticle(Particle.CLOUD, p.getLocation().add(p.getLocation().getDirection().multiply(1.2)).add(0, 0.6, 0), 6, 0.2, 0.1, 0.2, 0.01);
        if (n < 3) {
            Text.send(p, "dig");
            return;
        }
        digs.remove(p.getUniqueId());
        t.used = true;
        taken(t.part, p.getLocation().add(p.getLocation().getDirection().multiply(1.2)).add(0, 0.4, 0));
        for (String a : t.spot.acts()) act(p, t.part, a.startsWith("dig ") ? "loot " + a.substring(4) : a);
        say(p, null, story.lines().get("dug"));
    }

    /** 惹怒所有怪物。和平難度沒有怪物。 */
    void anger(Player p) {
        if (angry || center.getWorld().getDifficulty() == Difficulty.PEACEFUL) return;
        boolean any = false;
        for (Map.Entry<UUID, Library.Npc> n : npcs.entrySet()) {
            if (!n.getValue().hostile() || !(Bukkit.getEntity(n.getKey()) instanceof Mob m)) continue;
            any = true;
            m.setAI(true);
            m.setAware(true);
            m.setSilent(false);
            if (p != null && fair(p)) m.setTarget(p);
            if (m instanceof Creeper c) c.setMaxFuseTicks(45);
        }
        angry = any;
    }

    boolean calm(Entity e) { return !angry && npcs.containsKey(e.getUniqueId()); }

    void end() {
        ended = true;
        for (Merchant m : shops.values()) if (m.getTrader() != null) m.getTrader().closeInventory();
        for (Entity e : all) e.remove();
        shops.clear();
        stocks.clear();
        all.clear();
        byPart.clear();
        goods.clear();
        touches.clear();
        npcs.clear();
    }

    int size() { return all.size(); }
}
