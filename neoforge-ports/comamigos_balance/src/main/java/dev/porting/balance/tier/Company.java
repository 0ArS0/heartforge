package dev.porting.balance.tier;

import java.io.IOException;
import java.lang.reflect.Constructor;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.lang.reflect.Modifier;
import java.nio.file.DirectoryStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.storage.LevelResource;

/**
 * How many adventurers the world counts when it reinforces its creatures: everyone who walked it in the last seven
 * days, online or not (never fewer than those online now). Without this the creatures weaken whenever the others log
 * off, and the easy way to face anything is to wait until the server is empty.
 * "Walked it" = the player's save file was written in the period (it is written on logout and on every autosave).
 * A companion who is away weighs less than one who is present: {@link #ABSENT_HEALTH} and {@link #ABSENT_DAMAGE} of
 * the reinforcement a present companion brings. With the pack's +20% health / +10% damage per companion, a company of
 * four gives +45% / +15% to whoever is alone and +60% / +30% when all four are present.
 */
public final class Company {
    private Company() {}

    static final long ACTIVE_MILLIS = 7L * 24 * 60 * 60 * 1000;
    private static final long REFRESH_MILLIS = 5L * 60 * 1000;
    /** Share of a present companion's reinforcement that an absent one still brings. */
    public static final float ABSENT_HEALTH = 0.75f, ABSENT_DAMAGE = 0.5f;
    private static volatile int recent;
    private static volatile long readAt;
    private static volatile MinecraftServer readFor;

    /** For trying things out alone: the world counts this many present (0 = the real count). Forgotten when the world closes. */
    private static volatile int pretended;
    private static volatile MinecraftServer pretendedFor;

    public static void pretend(MinecraftServer server, int n) {
        pretended = n;
        pretendedFor = server;
    }

    private static int pretended(MinecraftServer server) { return pretendedFor == server ? pretended : 0; }

    public static int size(MinecraftServer server) {
        if (server == null) return 0;
        if (pretended(server) > 0) return pretended(server);
        return Math.max(server.getPlayerList().getPlayerCount(), recent(server));
    }

    /** {companions present besides the first, companions away}, with the company limited to {@code cap}. */
    public static int[] extras(MinecraftServer server, int cap) {
        if (server == null) return new int[2];
        if (pretended(server) > 0) return new int[] {Math.min(pretended(server), cap) - 1, 0};
        int online = server.getPlayerList().getPlayerCount();
        int extra = Math.max(0, Math.min(Math.max(online, recent(server)), cap) - 1);
        int present = Math.min(extra, Math.max(0, online - 1));
        return new int[] {present, extra - present};
    }

    /** Share of the reinforcement of this attribute that an absent companion brings. */
    public static float absentShare(String attribute) {
        return attribute != null && attribute.endsWith("attack_damage") ? ABSENT_DAMAGE : ABSENT_HEALTH;
    }

    private static Constructor<?> newResult, newModifier;
    private static Method modifiers, level, name, xp;
    private static Field attribute, value;

    /**
     * Takes the difficulty mod's per-player result (already counted for the whole company) and lowers each value so
     * that the absent companions bring only their share. Returns the same object when nobody is away or anything in
     * the other mod is not as expected.
     */
    public static Object soften(Object result, MinecraftServer server) {
        if (result == null || server == null) return result;
        try {
            if (modifiers == null) {
                Class<?> r = result.getClass();
                Class<?> m = Class.forName("net.dungeon_difficulty.config.Config$AttributeModifier", false, r.getClassLoader());
                newResult = r.getDeclaredConstructor(String.class, List.class, int.class, float.class);
                newModifier = m.getDeclaredConstructor();
                name = r.getMethod("name");
                level = r.getMethod("level");
                xp = r.getMethod("experienceMultiplier");
                attribute = m.getField("attribute");
                value = m.getField("value");
                modifiers = r.getMethod("modifiers");
            }
            int lvl = (Integer) level.invoke(result);
            List<?> list = (List<?>) modifiers.invoke(result);
            if (lvl <= 0 || list == null || list.isEmpty()) return result;
            int[] e = extras(server, lvl + 1);
            if (e[1] <= 0 || e[0] + e[1] != lvl) return result;
            List<Object> out = new ArrayList<>(list.size());
            for (Object mod : list) {
                Object copy = newModifier.newInstance();
                for (Field f : mod.getClass().getFields()) {
                    if (!Modifier.isStatic(f.getModifiers())) f.set(copy, f.get(mod));
                }
                float share = absentShare((String) attribute.get(mod));
                value.setFloat(copy, value.getFloat(mod) * (e[0] + share * e[1]) / lvl);
                out.add(copy);
            }
            return newResult.newInstance(name.invoke(result), out, lvl, xp.invoke(result));
        } catch (ReflectiveOperationException | RuntimeException changed) {
            return result; // the other mod changed: absent companions weigh as much as present ones
        }
    }

    private static int recent(MinecraftServer server) {
        long now = System.currentTimeMillis();
        if (readFor == server && now - readAt < REFRESH_MILLIS) return recent;
        int n = 0;
        Path dir = server.getWorldPath(LevelResource.PLAYER_DATA_DIR);
        if (Files.isDirectory(dir)) {
            try (DirectoryStream<Path> files = Files.newDirectoryStream(dir, "*.dat")) {
                for (Path f : files) {
                    if (now - Files.getLastModifiedTime(f).toMillis() <= ACTIVE_MILLIS) n++;
                }
            } catch (IOException | RuntimeException unreadable) {
                n = recent; // keep the last good count
            }
        }
        recent = n;
        readAt = now;
        readFor = server;
        return n;
    }
}
