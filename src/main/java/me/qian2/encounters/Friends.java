package me.qian2.encounters;

import org.bukkit.Bukkit;
import org.bukkit.Location;
import org.bukkit.NamespacedKey;
import org.bukkit.inventory.ItemRarity;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.Plugin;

import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.List;

/** 和旅行商團、釣魚插件的接頭，全部集中在這裡。沒裝、太舊或對方出錯，都當成沒有。 */
final class Friends {
    private static final String CARAVAN = "RandomCaravan";
    private static final NamespacedKey KIND = NamespacedKey.fromString("randomfishing:kind"), LENGTH = NamespacedKey.fromString("randomfishing:length");

    /** 一支正在趕路的商隊。 */
    record Caravan(Location at, String goal, boolean camped) {}

    /** 釣魚插件的特殊魚。big 是量過長度的大魚。 */
    record Fish(String rarity, boolean big) {}

    private Friends() {}

    static boolean here(String plugin) { return Bukkit.getPluginManager().isPluginEnabled(plugin); }

    private static Object ask(String method, Class<?>[] types, Object... args) {
        Plugin p = Bukkit.getPluginManager().getPlugin(CARAVAN);
        if (p == null || !p.isEnabled()) return null;
        try {
            Method m = Class.forName(p.getClass().getPackageName() + ".api.CaravanApi", true, p.getClass().getClassLoader()).getMethod(method, types);
            return m.invoke(null, args);
        } catch (ReflectiveOperationException | RuntimeException | LinkageError e) {
            return null;
        }
    }

    /** 商團的一件商品（要 2.19.0 以上），沒有就是 null。 */
    static ItemStack goods(String what) { return ask("item", new Class<?>[]{String.class}, what) instanceof ItemStack i && !i.getType().isAir() ? i.clone() : null; }

    /** 正在趕路的商隊（要 2.24.0 以上），沒有就是空的。 */
    static List<Caravan> caravans() {
        List<Caravan> out = new ArrayList<>();
        if (ask("travelers", new Class<?>[0]) instanceof List<?> l) for (Object o : l) {
            try {
                Class<?> c = o.getClass();
                if (c.getMethod("at").invoke(o) instanceof Location at) out.add(new Caravan(at.clone(), String.valueOf(c.getMethod("goalName").invoke(o)), Boolean.TRUE.equals(c.getMethod("camped").invoke(o))));
            } catch (ReflectiveOperationException | RuntimeException e) {
                return out;
            }
        }
        return out;
    }

    /** 不是特殊魚就是 null。只看物品上的標記，不碰釣魚插件的程式。 */
    static Fish fish(ItemStack i) {
        if (i == null || !i.hasItemMeta()) return null;
        ItemMeta m = i.getItemMeta();
        String k = m.getPersistentDataContainer().get(KIND, PersistentDataType.STRING);
        if (k == null || !k.startsWith("fish:")) return null;
        ItemRarity r = m.hasRarity() ? m.getRarity() : ItemRarity.COMMON;
        return new Fish(r.name().toLowerCase(java.util.Locale.ROOT), m.getPersistentDataContainer().has(LENGTH, PersistentDataType.DOUBLE));
    }
}
