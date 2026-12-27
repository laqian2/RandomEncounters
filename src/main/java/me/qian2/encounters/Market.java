package me.qian2.encounters;

import org.bukkit.Material;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.MerchantRecipe;

import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.function.ToDoubleFunction;
import java.util.regex.Pattern;

/** 小攤子：貨從 shops 資料夾隨機抽，每樣可以付綠寶石，有些也能用他現在缺的東西換。 */
final class Market {
    /** 「3 cooked_cod = 1 x3 *8」：數量、東西、幾顆綠寶石、換幾次、多常見。 */
    private record Good(String item, int amount, int price, int times, double weight) {}

    /** 他可能缺的東西：amount 個抵一顆綠寶石。near、biomes、when 都對才會缺。 */
    private record Need(String item, int amount, String say, List<String> near, List<Pattern> biomes, String when) {}

    private record Shop(int[] offers, int[] needs, List<String> wants, List<Good> goods, List<String> buys, boolean fish, String money) {}

    /** 擺好的攤子。says 是他說自己缺什麼。 */
    record Stock(List<MerchantRecipe> trades, List<String> says, boolean fish) {}

    private final Map<String, Need> needs = new HashMap<>();
    private final Map<String, Shop> shops = new HashMap<>();
    final int fishEach;

    private final EncountersPlugin plugin;

    Market(EncountersPlugin plugin, YamlConfiguration y, Map<String, me.qian2.shared.Packs.Entry> stalls) {
        this.plugin = plugin;
        fishEach = Math.max(0, Math.min(64, y.getInt("fish-each", 3)));
        ConfigurationSection lack = y.getConfigurationSection("needs");
        if (lack != null) for (String id : lack.getKeys(false)) each("market.yml", id, lack.getConfigurationSection(id), c -> {
            String item = c.getString("item", "");
            int gap = item.indexOf(' ');
            Material m = Material.matchMaterial(item.substring(gap + 1).trim());
            if (m == null || !m.isItem()) throw new IllegalArgumentException(item);
            needs.put(id, new Need(item.substring(gap + 1).trim(), Math.max(1, Integer.parseInt(item.substring(0, gap))), c.getString("say", ""), words(c.getString("near", "")),
                    c.getStringList("biomes").stream().map(Pattern::compile).toList(), c.getString("when", "any")));
        });
        for (me.qian2.shared.Packs.Entry e : stalls.values()) each(e.file(), e.id(), e.s(), c -> {
            List<Good> goods = new ArrayList<>();
            for (String s : c.getStringList("goods")) {
                try {
                    goods.add(good(s));
                } catch (RuntimeException x) {
                    bad(e.file(), e.id(), s);
                }
            }
            List<String> buys = new ArrayList<>();
            for (String s : c.getStringList("buys")) {
                try {
                    Doings.trade(s);
                    buys.add(s);
                } catch (RuntimeException x) {
                    bad(e.file(), e.id(), s);
                }
            }
            List<String> wants = words(c.getString("wants", ""));
            for (String w : wants) if (!needs.containsKey(w)) bad(e.file(), e.id(), "wants " + w);
            shops.put(e.id(), new Shop(Library.range(c.getString("offers", "3-4")), Library.range(c.getString("needs", "1-2")), wants, goods, buys, c.getBoolean("fish"), money(c.getString("money", "emerald"))));
        });
    }

    private static String money(String s) {
        Library.stack(s, 1);
        return s;
    }

    private void each(String file, String id, ConfigurationSection c, java.util.function.Consumer<ConfigurationSection> r) {
        try {
            r.accept(c);
        } catch (RuntimeException e) {
            bad(file, id, String.valueOf(e.getMessage()));
        }
    }

    private void bad(String file, String id, String what) { plugin.getLogger().warning(file + " > " + id + " 看不懂，先略過｜skipped, not valid: " + what); }

    private static List<String> words(String s) { return s.isBlank() ? List.of() : List.of(s.trim().split("\\s+")); }

    /** 每個攤子賣的東西，測試箱子用。 */
    List<String> goods() { return new java.util.TreeMap<>(shops).values().stream().flatMap(s -> s.goods.stream()).map(Good::item).toList(); }

    private static Good good(String s) {
        int eq = s.lastIndexOf(" = ");
        String left = s.substring(0, eq).trim();
        int gap = left.indexOf(' '), times = 1;
        double weight = 10;
        String[] right = s.substring(eq + 3).trim().split("\\s+");
        for (int i = 1; i < right.length; i++) {
            if (right[i].startsWith("x")) times = Math.max(1, Math.min(64, Integer.parseInt(right[i].substring(1))));
            else if (right[i].startsWith("*")) weight = Math.max(0, Double.parseDouble(right[i].substring(1)));
            else throw new IllegalArgumentException(s);
        }
        Good g = new Good(left.substring(gap + 1).trim(), Integer.parseInt(left.substring(0, gap)), Integer.parseInt(right[0]), times, weight);
        if (g.price < 1 || g.price > 64 || g.amount < 1) throw new IllegalArgumentException(s);
        if (!Doings.special(g.item)) Library.stack(g.item, 1);
        return g;
    }

    /** 擺一攤。near 是旁邊擺設的分類；沒有這種攤子就是 null。 */
    Stock stock(String id, Collection<String> near, String biome, boolean night, boolean rain, Random rng) {
        Shop s = shops.get(id);
        if (s == null) return null;
        List<Need> all = new ArrayList<>();
        for (String w : s.wants) {
            Need n = needs.get(w);
            if (n == null || !n.near.isEmpty() && n.near.stream().noneMatch(near::contains) || !n.biomes.isEmpty() && !Library.any(n.biomes, biome)) continue;
            if (n.when.equals("any") || n.when.equals("rain") && rain || n.when.equals("night") && night || n.when.equals("day") && !night) all.add(n);
        }
        // 跟周圍有關的優先缺
        List<Need> lack = draw(all, some(s.needs, rng), n -> n.near.isEmpty() && n.biomes.isEmpty() && n.when.equals("any") ? 1 : 4, rng);
        List<MerchantRecipe> out = new ArrayList<>();
        List<Good> shelf = new ArrayList<>(s.goods);
        java.util.Set<String> says = new java.util.LinkedHashSet<>();
        int most = some(s.offers, rng), sold = 0;
        while (sold < most && !shelf.isEmpty()) {
            Good g = draw(shelf, 1, Good::weight, rng).stream().findFirst().orElse(null);
            if (g == null) break;
            shelf.remove(g);
            ItemStack it = Doings.special(g.item) ? Doings.special(plugin, g.item) : Library.stack(g.item, g.amount);
            if (it == null) continue;
            out.add(recipe(it, g.times, Library.stack(s.money, g.price), null));
            // 每一種缺的東西至少用得到一次，其他的看運氣
            if (!lack.isEmpty() && (sold < lack.size() || rng.nextInt(2) == 0)) {
                Need n = lack.get(sold % lack.size());
                MerchantRecipe r = swap(it, g, n, s.money);
                if (r != null) {
                    out.add(r);
                    // 只說真的換得到東西的
                    if (!n.say.isBlank()) says.add(n.say);
                }
            }
            sold++;
        }
        if (!s.buys.isEmpty()) out.add(Doings.trade(Library.pick(s.buys, rng)));
        return new Stock(out, List.copyOf(says), s.fish);
    }

    /** 便宜的全用東西換；貴的一半綠寶石、一半東西。 */
    private static MerchantRecipe swap(ItemStack it, Good g, Need n, String money) {
        int part = g.price <= 6 ? g.price : g.price / 2, stack = Library.stack(n.item, 64).getMaxStackSize();
        if (n.item.equals(money) || n.item.equals(it.getType().getKey().getKey())) return null;
        part = Math.min(part, stack / n.amount);
        if (part < 1) return null;
        return recipe(it, g.times, Library.stack(n.item, part * n.amount), part == g.price ? null : Library.stack(money, g.price - part));
    }

    private static MerchantRecipe recipe(ItemStack get, int times, ItemStack pay, ItemStack more) {
        MerchantRecipe r = new MerchantRecipe(get.clone(), 0, times, false);
        r.addIngredient(pay);
        if (more != null) r.addIngredient(more);
        return r;
    }

    private static int some(int[] n, Random rng) { return n[0] + rng.nextInt(n[1] - n[0] + 1); }

    /** 照比重抽幾個不重複的。 */
    private static <T> List<T> draw(List<T> from, int n, ToDoubleFunction<T> weight, Random rng) {
        List<T> left = new ArrayList<>(from), out = new ArrayList<>();
        while (out.size() < n && !left.isEmpty()) {
            double at = rng.nextDouble() * left.stream().mapToDouble(weight).sum();
            T got = null;
            for (T t : left) if ((at -= weight.applyAsDouble(t)) < 0) {
                got = t;
                break;
            }
            if (got == null) break;
            left.remove(got);
            out.add(got);
        }
        return out;
    }
}
