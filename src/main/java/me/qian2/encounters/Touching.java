package me.qian2.encounters;

import org.bukkit.entity.Entity;
import org.bukkit.entity.Player;
import org.bukkit.entity.Projectile;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.entity.EntityCombustEvent;
import org.bukkit.event.entity.EntityDamageByEntityEvent;
import org.bukkit.event.entity.EntityExplodeEvent;
import org.bukkit.event.entity.EntityTargetEvent;
import org.bukkit.event.entity.EntityTransformEvent;
import org.bukkit.event.player.PlayerInteractEntityEvent;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.event.player.PlayerTeleportEvent;
import org.bukkit.event.world.EntitiesLoadEvent;
import org.bukkit.inventory.EquipmentSlot;

/** 事件。每個都先用最便宜的條件擋掉跟奇遇無關的。 */
final class Touching implements Listener {
    private final EncountersPlugin plugin;

    Touching(EncountersPlugin plugin) { this.plugin = plugin; }

    /** 比釣魚插件早一步，不然拿著魚點這裡的漁夫，會打開它的攤子。 */
    @EventHandler(priority = EventPriority.NORMAL, ignoreCancelled = true)
    public void click(PlayerInteractEntityEvent e) {
        if (plugin.scenes.isEmpty()) return;
        Scene s = plugin.of(e.getRightClicked());
        if (s == null) return;
        if (e.getHand() != EquipmentSlot.HAND) {
            e.setCancelled(true);
            return;
        }
        // 交易視窗也由我們打開，所以原版和其他插件的反應都不用跑
        e.setCancelled(true);
        s.click(e.getPlayer(), e.getRightClicked());
    }

    @EventHandler(ignoreCancelled = true)
    public void hit(EntityDamageByEntityEvent e) {
        if (plugin.scenes.isEmpty()) return;
        Scene s = plugin.of(e.getEntity());
        if (s == null) return;
        Entity by = e.getDamager() instanceof Projectile q && q.getShooter() instanceof Entity x ? x : e.getDamager();
        if (!(by instanceof Player p)) return;
        // 敲一下和右鍵一樣；拿箭射也算
        if (s.brittle(e.getEntity())) {
            e.setCancelled(true);
            s.click(p, e.getEntity());
        } else s.anger(p);
    }

    /** 奇遇裡的東西爆炸不能炸壞地形。 */
    @EventHandler(ignoreCancelled = true)
    public void boom(EntityExplodeEvent e) { if (e.getEntity().getScoreboardTags().contains(Scene.TAG)) e.blockList().clear(); }

    @EventHandler(ignoreCancelled = true)
    public void burn(EntityCombustEvent e) {
        if (plugin.scenes.isEmpty()) return;
        Scene s = plugin.of(e.getEntity());
        if (s != null && s.calm(e.getEntity())) e.setCancelled(true);
    }

    /** 分裂、溺水變身後的新生物沒有人管，所以不讓它變。 */
    @EventHandler(ignoreCancelled = true)
    public void split(EntityTransformEvent e) { if (e.getEntity().getScoreboardTags().contains(Scene.TAG)) e.setCancelled(true); }

    /** 別的怪物不要去打奇遇裡的人。 */
    @EventHandler(ignoreCancelled = true)
    public void target(EntityTargetEvent e) {
        if (plugin.scenes.isEmpty() || e.getTarget() == null || e.getTarget() instanceof Player) return;
        if (e.getTarget().getScoreboardTags().contains(Scene.TAG)) e.setCancelled(true);
    }

    /** 當機或卡頓留下的，區塊載入時清掉。 */
    @EventHandler
    public void load(EntitiesLoadEvent e) { for (Entity x : e.getEntities()) if (plugin.stray(x)) x.remove(); }

    @EventHandler(priority = EventPriority.MONITOR)
    public void arrive(org.bukkit.event.player.PlayerChangedWorldEvent e) {
        if (e.getPlayer().getWorld().getEnvironment() == org.bukkit.World.Environment.NETHER) plugin.doors.put(e.getPlayer().getUniqueId(), e.getPlayer().getLocation());
    }

    @EventHandler
    public void join(PlayerJoinEvent e) { plugin.greet(e.getPlayer()); }

    @EventHandler
    public void quit(PlayerQuitEvent e) { plugin.left(e.getPlayer()); }

    @EventHandler(ignoreCancelled = true, priority = EventPriority.MONITOR)
    public void teleport(PlayerTeleportEvent e) { if (e.getCause() != PlayerTeleportEvent.TeleportCause.ENDER_PEARL) plugin.roam.forget(e.getPlayer().getUniqueId()); }
}
