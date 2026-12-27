package me.qian2.encounters;

import me.qian2.shared.Chest;
import me.qian2.shared.Text;
import org.bukkit.Material;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;

import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.function.Consumer;

/** 測試箱子裡的內容：每種奇遇和它的故事，點了就在附近出現；還有只有這裡才有的小東西，點了就拿。 */
final class Menu {
    /** 挑過的圖示。新加的奇遇不用寫在這裡，會自己從積木裡挑；想指定就在檔案裡寫 icon。 */
    private static final Map<String, String> ICONS = Chest.table("""
            animals=wheat balloon=orange_wool boat=oak_boat buried=brush camp=campfire door=oak_door field=carved_pumpkin fishing=fishing_rod fortune=amethyst_shard giant=cookie ice=packed_ice
            inn=lantern mix=crafting_table peddler=emerald picnic=cake pot=cauldron shrine=candle sign=oak_sign tiny=flower_pot trap=lead wagon=chest weather=clock
            """);

    private final EncountersPlugin plugin;
    private final Chest.Owner owner;

    Menu(EncountersPlugin plugin) {
        this.plugin = plugin;
        owner = new Chest.Owner(plugin, "encounter.admin", Text::say);
    }

    void open(Player p) {
        List<Chest.Slot> l = new ArrayList<>();
        l.add(Chest.act(owner, () -> Chest.icon(Material.ENDER_EYE, Text.say("menu-random")), () -> plugin.come(p, new String[]{"come"}), null));
        l.add(Chest.door(owner, () -> Chest.icon(Material.BUNDLE, Text.say("menu-goods"), Text.say("menu-goods-about")), this::goods));
        for (Library.Encounter e : plugin.library.encounters.values()) l.add(kind(p, e));
        list(p, "", l, List.of(Text.say("menu-left"), Text.say("menu-right"), Text.say("menu-search")), null);
    }

    void search(Player p, String what) {
        String w = what.toLowerCase(Locale.ROOT);
        List<Chest.Slot> l = new ArrayList<>();
        for (Library.Encounter e : plugin.library.encounters.values()) {
            if (has(e.id(), e.name(), w)) l.add(kind(p, e));
            for (Library.Story s : e.stories().values()) if (has(s.id(), s.name(), w)) l.add(story(p, e, s));
        }
        if (l.isEmpty()) Text.send(p, "menu-none", what);
        else list(p, what, l, List.of(Text.say("menu-left"), Text.say("menu-right")), this::open);
    }

    private static boolean has(String id, String name, String w) { return id.contains(w) || Text.pick(name).toLowerCase(Locale.ROOT).contains(w); }

    private void list(Player p, String name, List<Chest.Slot> l, List<String> how, Consumer<Player> back) {
        Chest.open(owner, p, Text.say("menu-title") + (name.isEmpty() ? "" : " - " + name), l, how, back);
    }

    /** 檔案自己寫的，再來是挑過的，再來是第一件積木裡最大的那塊。 */
    private Material look(Library.Encounter e) {
        if (e.icon() != null && e.icon().isItem()) return e.icon();
        String most = null;
        double size = 0;
        if (!ICONS.containsKey(e.id())) for (Library.Story s : e.stories().values()) for (Library.Slot x : s.slots()) for (String id : x.parts()) {
            Parts.Part part = most != null ? null : plugin.library.parts.all.get(id);
            if (part != null) for (Parts.Piece i : part.pieces()) {
                double v = (double) i.size().x * i.size().y * i.size().z;
                if (v <= size) continue;
                size = v;
                most = i.block();
            }
        }
        return Chest.material(Material.CAMPFIRE, ICONS.get(e.id()), most);
    }

    /** 小東西每一個長得都不一樣，用它自己的樣子當圖示。 */
    private Material look(Library.Encounter e, Library.Story s) {
        if (!e.small() || s.slots().isEmpty()) return look(e);
        Parts.Part part = plugin.library.parts.all.get(s.slots().get(0).parts().get(0));
        if (part == null) return look(e);
        String most = null;
        double size = 0;
        for (Parts.Piece i : part.pieces()) {
            double v = (double) i.size().x * i.size().y * i.size().z * (i.item() ? 40 : 1);
            if (i.block().startsWith("$") || v <= size) continue;
            size = v;
            most = i.block();
        }
        return Chest.material(look(e), most);
    }

    /** 要到別的世界才叫得出來的，先寫在上面。 */
    private static String away(Player p, Library.Encounter e) { return e.world() == Library.realm(p.getWorld()) ? "" : "§c" + Text.say("wrong-world-" + e.world().name().toLowerCase(Locale.ROOT)); }

    /** 左鍵隨機來一個，右鍵看裡面有哪些故事。 */
    private Chest.Slot kind(Player p, Library.Encounter e) {
        return Chest.act(owner, () -> Chest.icon(look(e), Text.pick(e.name()), Text.say("menu-count", e.stories().size()), away(p, e), "§8" + e.id()), () -> plugin.come(p, new String[]{"come", e.id()}), x -> {
            List<Chest.Slot> l = new ArrayList<>();
            for (Library.Story s : e.stories().values()) l.add(story(x, e, s));
            list(x, Text.pick(e.name()), l, List.of(Text.say("menu-left")), this::open);
        });
    }

    private Chest.Slot story(Player p, Library.Encounter e, Library.Story s) {
        return Chest.act(owner, () -> {
            ItemStack i = Chest.icon(look(e, s), (s.absurd() ? "§d" : "") + Text.pick(s.name()), s.absurd() ? Text.say("menu-absurd") : "", s.danger() ? Text.say("menu-danger") : "", away(p, e), "§8" + e.id() + " " + s.id());
            if (s.absurd()) {
                ItemMeta m = i.getItemMeta();
                m.setEnchantmentGlintOverride(true);
                i.setItemMeta(m);
            }
            return i;
        }, () -> plugin.come(p, new String[]{"come", e.id(), s.id()}), null);
    }

    /** 獎品和攤子上，有自己名字的東西。書每次拿走都換一本。 */
    private void goods(Player p) {
        Set<String> all = new LinkedHashSet<>();
        for (Library.Table t : new TreeMap<>(plugin.library.loot).values()) for (Library.Drop d : t.drops()) all.add(d.item());
        all.addAll(plugin.library.market.goods());
        List<Chest.Slot> l = new ArrayList<>();
        if (plugin.item("compass") != null) l.add(Chest.goods(owner, () -> plugin.item("compass")));
        for (String b : new TreeMap<>(plugin.library.books).keySet()) if (!plugin.library.books.get(b).isEmpty()) l.add(Chest.goods(owner, () -> Doings.book(plugin, b)));
        for (String s : all) if (s.contains("custom_name") || s.contains("item_name")) l.add(Chest.goods(owner, () -> Library.stack(s, 1)));
        list(p, Text.say("menu-goods"), l, List.of(Text.say("menu-take"), Text.say("menu-stack")), this::open);
    }
}
