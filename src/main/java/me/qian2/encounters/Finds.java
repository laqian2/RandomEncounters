package me.qian2.encounters;

import org.bukkit.Bukkit;
import org.bukkit.configuration.file.YamlConfiguration;

import java.io.File;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;
import java.util.UUID;
import java.util.logging.Level;

/** 每位玩家遇過哪些。有變才寫，在背景寫。 */
final class Finds {
    private final EncountersPlugin plugin;
    private final File file;
    private final Map<UUID, Set<String>> all = new HashMap<>();
    private final Object writing = new Object();
    private boolean dirty;
    private long version, written;

    Finds(EncountersPlugin plugin) {
        this.plugin = plugin;
        file = new File(plugin.getDataFolder(), "finds.yml");
        if (!file.exists()) return;
        YamlConfiguration y = new YamlConfiguration();
        try {
            y.load(file);
        } catch (Exception e) {
            File bad = new File(plugin.getDataFolder(), "finds-broken.yml");
            plugin.getLogger().log(Level.WARNING, "finds.yml 壞了，已搬到 finds-broken.yml｜damaged, moved to finds-broken.yml", e);
            try {
                Files.move(file.toPath(), bad.toPath(), StandardCopyOption.REPLACE_EXISTING);
            } catch (IOException x) {
                plugin.getLogger().warning(String.valueOf(x.getMessage()));
            }
            return;
        }
        for (String k : y.getKeys(false)) {
            try {
                all.put(UUID.fromString(k), new TreeSet<>(y.getStringList(k)));
            } catch (IllegalArgumentException e) {
                // 不是玩家的那一行就不管
            }
        }
    }

    boolean add(UUID p, String id) {
        boolean first = all.computeIfAbsent(p, k -> new TreeSet<>()).add(id);
        dirty |= first;
        return first;
    }

    boolean has(UUID p, String id) { return all.getOrDefault(p, Set.of()).contains(id); }

    /** 只算現在還存在的，刪掉的奇遇不算。 */
    int count(UUID p) {
        int n = 0;
        for (String s : all.getOrDefault(p, Set.of())) {
            int dot = s.indexOf('.');
            Library.Encounter e = dot < 0 ? null : plugin.library.encounters.get(s.substring(0, dot));
            if (e != null && e.stories().containsKey(s.substring(dot + 1))) n++;
        }
        return n;
    }

    void save(boolean now) {
        if (!dirty) return;
        dirty = false;
        YamlConfiguration y = new YamlConfiguration();
        all.forEach((k, v) -> y.set(k.toString(), new ArrayList<>(v)));
        String text = y.saveToString();
        long mine = ++version;
        if (now) write(text, mine);
        else Bukkit.getScheduler().runTaskAsynchronously(plugin, () -> write(text, mine));
    }

    private void write(String text, long mine) {
        synchronized (writing) {
            // 晚到的舊資料不能蓋掉新的
            if (mine < written) return;
            written = mine;
            File temp = new File(file.getPath() + ".tmp");
            try {
                Files.write(temp.toPath(), text.getBytes(StandardCharsets.UTF_8));
                Files.move(temp.toPath(), file.toPath(), StandardCopyOption.REPLACE_EXISTING);
            } catch (IOException e) {
                plugin.getLogger().log(Level.WARNING, "finds.yml 存不了｜could not be saved", e);
            }
        }
    }
}
