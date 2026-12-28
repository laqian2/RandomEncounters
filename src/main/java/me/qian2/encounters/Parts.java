package me.qian2.encounters;

import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.configuration.ConfigurationSection;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.logging.Logger;

/** 積木庫：把 parts 資料夾讀成資料。寫錯的那一件會略過並提示，不影響其他的。 */
final class Parts {
    /** 一塊方塊或物品。at 是中心，flag 是 glow、spin、mill、sway、door、soup 或空的。take 是東西被拿走後就不見的那幾塊。 */
    record Piece(String block, boolean item, Vector3f at, Vector3f size, Quaternionf turn, String flag, boolean take) {
        /** 方塊展示的原點在角落、物品在中心，這裡算出要推回多少。 */
        Vector3f origin() {
            if (item) return new Vector3f(at);
            return new Vector3f(at).sub(turn.transform(new Vector3f(size).mul(0.5f)));
        }
    }

    /** 可以右鍵的地方。 */
    record Spot(double x, double y, double z, float w, float h, boolean once, List<String> acts, String hint) {}

    /** arms 是路牌指標的高度，axle 是風車轉軸，hang 是會搖的東西掛在多高，tall 超過 3 表示上面要露天，watch 會趁人不注意時轉過來。 */
    record Part(String id, double fx, double fz, List<Piece> pieces, List<Spot> spots, double[] smoke, String sound, double[] arms, double[] axle, double tall, double view, boolean watch, List<String> kinds, boolean beacon, double hang) {}

    final Map<String, Part> all = new HashMap<>();

    void load(Map<String, me.qian2.shared.Packs.Entry> files, Logger log) {
        for (me.qian2.shared.Packs.Entry f : files.values()) {
            String id = f.id();
            try {
                all.put(id, part(id, f.s()));
            } catch (RuntimeException e) {
                log.warning(f.file() + " 的 " + id + " 看不懂，先略過｜skipped, not valid: " + e.getMessage());
            }
        }
    }

    static double[] numbers(String s, int least) {
        String[] p = s.trim().split("\\s+");
        if (p.length < least) throw new IllegalArgumentException("\"" + s + "\" 要有 " + least + " 個數字｜needs " + least + " numbers");
        double[] n = new double[p.length];
        for (int i = 0; i < n.length; i++) {
            n[i] = Double.parseDouble(p[i]);
            if (!Double.isFinite(n[i])) throw new IllegalArgumentException(s);
        }
        return n;
    }

    private static Part part(String id, ConfigurationSection c) {
        double[] foot = numbers(c.getString("foot", "0.5 0.5"), 2);
        if (foot[0] > 6 || foot[1] > 6) throw new IllegalArgumentException("foot 最大 6｜at most 6");
        List<Piece> pieces = new ArrayList<>();
        for (String l : c.getStringList("pieces")) pieces.add(piece(l));
        List<Spot> spots = new ArrayList<>();
        for (Map<?, ?> m : c.getMapList("spots")) {
            double[] a = numbers(String.valueOf(m.get("at")), 5);
            List<String> acts = new ArrayList<>();
            if (m.get("do") instanceof List<?> l) for (Object o : l) acts.add(String.valueOf(o));
            spots.add(new Spot(a[0], a[1], a[2], (float) a[3], (float) a[4], Boolean.TRUE.equals(m.get("once")), acts, m.get("hint") == null ? null : String.valueOf(m.get("hint"))));
        }
        String smoke = c.getString("smoke");
        return new Part(id, foot[0], foot[1], pieces, spots, smoke == null ? null : numbers(smoke, 3), c.getString("sound"),
                c.contains("arms") ? numbers(c.getString("arms"), 1) : null, c.contains("axle") ? numbers(c.getString("axle"), 3) : null, c.getDouble("tall", 3), Math.max(0.2, Math.min(3, c.getDouble("view", 1))), c.getBoolean("watch"), List.of(c.getString("kinds", "").trim().split("\\s+")), c.getBoolean("beacon"), c.getDouble("hang", 2));
    }

    static Piece piece(String line) {
        String[] f = line.split("\\|");
        if (f.length < 2) throw new IllegalArgumentException(line);
        String head = f[0].trim();
        int gap = head.indexOf(' ');
        String block = head.substring(0, gap);
        double[] at = numbers(head.substring(gap), 3), size = numbers(f[1], 3), turn = f.length > 2 ? numbers(f[2], 3) : new double[3];
        boolean item = block.startsWith("item:");
        if (item) {
            block = block.substring(5);
            if (Material.matchMaterial(block) == null) throw new IllegalArgumentException(block);
        } else if (!block.contains("$")) Bukkit.createBlockData("minecraft:" + block);
        List<String> extra = new ArrayList<>(List.of((f.length > 3 ? f[3] : "").trim().split("\\s+")));
        boolean take = extra.remove("take");
        return new Piece(block, item, vec(at), vec(size), new Quaternionf().rotationYXZ((float) Math.toRadians(turn[1]), (float) Math.toRadians(turn[0]), (float) Math.toRadians(turn[2])),
                extra.isEmpty() ? "" : extra.get(0), take);
    }

    private static Vector3f vec(double[] d) { return new Vector3f((float) d[0], (float) d[1], (float) d[2]); }
}
