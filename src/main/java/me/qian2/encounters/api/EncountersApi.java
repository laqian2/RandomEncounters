package me.qian2.encounters.api;

import me.qian2.encounters.EncountersPlugin;
import org.bukkit.inventory.ItemStack;
import org.bukkit.plugin.java.JavaPlugin;

/** 給其他插件用的入口。 For other plugins. */
public final class EncountersApi {
    private EncountersApi() {}

    /**
     * 做一件路上奇遇的東西，現在有 compass 奇遇羅盤。
     * Makes one item from this plugin. For now there is compass, the encounter compass.
     *
     * @return 沒有這種東西，或伺服器關掉了，就回傳 null。 Null if unknown or switched off.
     */
    public static ItemStack item(String what) { return JavaPlugin.getPlugin(EncountersPlugin.class).item(what); }
}
