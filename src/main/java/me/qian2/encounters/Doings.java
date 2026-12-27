package me.qian2.encounters;

import me.qian2.shared.Text;
import net.md_5.bungee.api.ChatMessageType;
import net.md_5.bungee.api.chat.TextComponent;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.Registry;
import org.bukkit.Sound;
import org.bukkit.SoundCategory;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.MerchantRecipe;
import org.bukkit.inventory.meta.BookMeta;
import org.bukkit.potion.PotionEffect;
import org.bukkit.potion.PotionEffectType;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.Map;
import java.util.HashMap;
import java.util.Locale;

/** 共用的小動作：說話、給東西、效果、交易的寫法。 */
final class Doings {
    private Doings() {}

    /** 「speed 60」或「speed 60 2」：效果、秒數、等級。看不懂就是 null。 */
    static PotionEffect effect(String s) {
        try {
            String[] p = s.trim().split("\\s+");
            PotionEffectType t = Registry.EFFECT.get(NamespacedKey.minecraft(p[0].toLowerCase(Locale.ROOT)));
            int level = p.length > 2 ? Integer.parseInt(p[2]) : 1;
            return t == null ? null : new PotionEffect(t, Math.max(1, Math.min(600, Integer.parseInt(p[1]))) * 20, Math.max(1, Math.min(5, level)) - 1, true, true, true);
        } catch (RuntimeException e) {
            return null;
        }
    }

    /** 「2 bread + 1 emerald > 1 compass x3」：最多換 3 次。 */
    static MerchantRecipe trade(String s) {
        String[] side = s.split(">");
        String right = side[1].trim();
        int uses = 1, x = right.lastIndexOf(" x");
        if (x > 0) {
            uses = Integer.parseInt(right.substring(x + 2).trim());
            right = right.substring(0, x);
        }
        MerchantRecipe r = new MerchantRecipe(goods(right), 0, Math.max(1, Math.min(64, uses)), false);
        for (String c : side[0].split("\\+")) r.addIngredient(goods(c));
        if (r.getIngredients().size() > 2) throw new IllegalArgumentException(s);
        return r;
    }

    /** 「caravan:」是旅行商團的商品，「encounter:」是這個插件自己的。 */
    static boolean special(String item) { return item.startsWith("caravan:") || item.startsWith("encounter:"); }

    /** 沒有就是 null。 */
    static ItemStack special(EncountersPlugin plugin, String item) { return item.startsWith("caravan:") ? Friends.goods(item.substring(8)) : plugin.item(item.substring(10)); }

    private static ItemStack goods(String s) {
        String t = s.trim();
        int gap = t.indexOf(' ');
        return Library.stack(t.substring(gap + 1).trim(), Integer.parseInt(t.substring(0, gap)));
    }

    /** 帶標題的寫法已經被標記為舊的，哪天拿掉了就用沒有標題的。 */
    @SuppressWarnings("deprecation")
    static org.bukkit.inventory.Merchant merchant(String title) {
        try {
            return org.bukkit.Bukkit.createMerchant(title);
        } catch (NoSuchMethodError e) {
            return org.bukkit.Bukkit.createMerchant();
        }
    }

    /** 背包放不下就掉在腳邊。 */
    static void give(Player p, ItemStack i) {
        for (ItemStack rest : p.getInventory().addItem(i).values()) p.getWorld().dropItem(p.getLocation(), rest);
    }

    static boolean loot(EncountersPlugin plugin, Player p, String table) {
        List<ItemStack> l = draw(plugin, table);
        for (ItemStack i : l) give(p, i);
        if (l.isEmpty()) return false;
        sound(p.getLocation(), "entity.item.pickup", 0.6f, 1);
        return true;
    }

    /** 從東西身上蹦出來，掉在地上。 */
    static void spill(EncountersPlugin plugin, Location at, String table) {
        for (ItemStack i : draw(plugin, table)) pop(plugin, at, i);
    }

    static void pop(EncountersPlugin plugin, Location at, ItemStack i) {
        at.getWorld().dropItem(at, i, e -> {
            e.setVelocity(new org.bukkit.util.Vector(plugin.rng.nextDouble(-0.09, 0.09), 0.22, plugin.rng.nextDouble(-0.09, 0.09)));
            e.setPickupDelay(12);
        });
    }

    /** 照獎品表抽一次。沒有這張表就是空的。 */
    static List<ItemStack> draw(EncountersPlugin plugin, String table) {
        List<ItemStack> out = new ArrayList<>();
        Library.Table t = plugin.library.loot.get(table);
        if (t == null || t.drops().isEmpty()) return out;
        double sum = 0;
        for (Library.Drop d : t.drops()) sum += d.weight();
        for (int n = plugin.rng.nextInt(t.least(), t.most() + 1), miss = 0; n > 0; n--) {
            double at = plugin.rng.nextDouble() * sum;
            for (Library.Drop d : t.drops()) if ((at -= d.weight()) < 0) {
                if (special(d.item())) {
                    ItemStack i = special(plugin, d.item());
                    if (i != null) out.add(i);
                    // 沒裝商團或關掉了就重抽
                    else if (miss++ < 50) n++;
                    break;
                }
                int amount = plugin.rng.nextInt(d.least(), d.most() + 1);
                while (amount > 0) {
                    ItemStack i = Library.stack(d.item(), amount);
                    amount -= i.getAmount();
                    out.add(i);
                }
                break;
            }
        }
        return out;
    }

    /** 書是原版的書，拔掉插件也能看。每一篇：書名、作者、內文…… */
    /** 這個世界有自己的版本就用它的：地獄找「代號-nether」、終界找「代號-end」。 */
    static ItemStack book(EncountersPlugin plugin, String id, org.bukkit.World w) {
        String own = id.trim() + switch (Library.realm(w)) {
            case NETHER -> "-nether";
            case THE_END -> "-end";
            default -> "";
        };
        List<List<String>> l = plugin.library.books.get(own);
        return book(plugin, l == null || l.isEmpty() ? id : own);
    }

    static ItemStack book(EncountersPlugin plugin, String id) {
        List<List<String>> all = plugin.library.books.get(id);
        if (all == null || all.isEmpty()) return null;
        List<String> b = Library.pick(all, plugin.rng);
        ItemStack i = new ItemStack(Material.WRITTEN_BOOK);
        BookMeta m = (BookMeta) i.getItemMeta();
        String title = Text.pick(b.get(0));
        m.setTitle(title.length() > 32 ? title.substring(0, 32) : title);
        m.setAuthor(b.size() > 1 ? Text.pick(b.get(1)) : "?");
        List<String> pages = new ArrayList<>();
        for (int n = 2; n < b.size(); n++) pages.add(Text.pick(b.get(n)));
        m.setPages(pages);
        i.setItemMeta(m);
        return i;
    }

    /** 快捷欄上面剛說過話的人，說到什麼時候。提示要讓給它。 */
    static final Map<UUID, Long> talking = new HashMap<>();

    static void bar(Player p, String text) {
        talking.put(p.getUniqueId(), System.currentTimeMillis() + 2500);
        hint(p, text);
    }

    /** 不占位子的提示，馬上會被別的話蓋掉。 */
    static void hint(Player p, String text) { p.spigot().sendMessage(ChatMessageType.ACTION_BAR, TextComponent.fromLegacyText(text)); }

    /** 多句用 // 隔開，隨機挑一句。 */
    static String line(EncountersPlugin plugin, String s) {
        String[] all = s.split("\\s*//\\s*");
        return Text.pick(all[plugin.rng.nextInt(all.length)]);
    }

    static void sound(Location at, String name, float volume, float pitch) { at.getWorld().playSound(at, name, SoundCategory.NEUTRAL, volume, pitch); }
}
