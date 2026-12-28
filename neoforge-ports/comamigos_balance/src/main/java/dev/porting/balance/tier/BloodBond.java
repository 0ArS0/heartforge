package dev.porting.balance.tier;

import java.lang.reflect.Method;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.neoforged.fml.ModList;

/**
 * What a taken heart does to the blood of the Coração Caído (Vampirism and Werewolves, by reflection: without them the race goes on
 * without this). The Barão and the Lobisomem Alfa turn him at once, the last one taken wins; without a heart that bleeds he stops being
 * either, and the level he had reached sleeps in the character ("asleep") until he turns again. Compared with the list every second, so a
 * step that fails is only tried again; the level is written down before it is touched.
 */
final class BloodBond {
    private BloodBond() {}

    private static final Set<String> BLOOD = Set.of("vampire", "werewolf");
    private static final String ASLEEP = "asleep", OWN = "own", BLED = "bled";
    private static boolean broken, ready;
    private static Method handler, faction, factionId, level, lord, setBoth, setLord;

    private static boolean ready() {
        if (ready || broken) return ready;
        if (!ModList.get().isLoaded("vampirism")) {
            broken = true;
            return false;
        }
        try {
            Class<?> f = Class.forName("de.teamlapen.vampirism.api.entity.factions.IPlayableFaction");
            handler = Class.forName("de.teamlapen.vampirism.api.VampirismAPI").getMethod("factionPlayerHandler", Player.class);
            Class<?> h = handler.getReturnType();
            faction = h.getMethod("getCurrentFaction");
            factionId = f.getMethod("getID");
            level = h.getMethod("getCurrentLevel");
            lord = h.getMethod("getLordLevel");
            setBoth = h.getMethod("setFactionAndLevel", f, int.class);
            setLord = h.getMethod("setLordLevel", int.class);
            ready = true;
        } catch (ReflectiveOperationException | LinkageError ex) {
            fail(ex);
        }
        return ready;
    }

    private static void fail(Throwable ex) {
        broken = true;
        ready = false;
        org.slf4j.LoggerFactory.getLogger("comamigos_balance").warn("Taken hearts: the blood of Vampirism is out of reach, going on without it: {}", ex.toString());
    }

    private static Object of(String name) throws ReflectiveOperationException {
        return switch (name) {
            case "vampire" -> Class.forName("de.teamlapen.vampirism.api.VReference").getField("VAMPIRE_FACTION").get(null);
            case "hunter" -> Class.forName("de.teamlapen.vampirism.api.VReference").getField("HUNTER_FACTION").get(null);
            case "werewolf" -> ModList.get().isLoaded("werewolves") ? Class.forName("de.teamlapen.werewolves.api.WReference").getField("WEREWOLF_FACTION").get(null) : null;
            default -> null;
        };
    }

    private static String now(Object h) throws ReflectiveOperationException {
        Object f = faction.invoke(h);
        return f == null ? "" : ((ResourceLocation) factionId.invoke(f)).getPath();
    }

    private static Object handler(ServerPlayer p) throws ReflectiveOperationException {
        Object h = handler.invoke(null, p);
        return h instanceof Optional<?> o ? o.orElse(null) : h;
    }

    /** Writes down the level he has and takes it from him. */
    private static boolean sleep(Object h, String was, CompoundTag into) throws ReflectiveOperationException {
        CompoundTag t = new CompoundTag();
        t.putInt("level", (int) level.invoke(h));
        t.putInt("lord", (int) lord.invoke(h));
        into.put(was, t);
        return (boolean) setBoth.invoke(h, null, 0);
    }

    /** Turns him, at the level that slept if there is one; the note is only thrown away when it has been given back. */
    private static boolean wake(Object h, String what, CompoundTag from) throws ReflectiveOperationException {
        Object f = of(what);
        if (f == null) return false;
        CompoundTag t = from.getCompound(what);
        if (!(boolean) setBoth.invoke(h, f, Math.max(1, t.getInt("level")))) return false;
        if (t.getInt("lord") > 0) setLord.invoke(h, t.getInt("lord"));
        from.remove(what);
        return true;
    }

    static boolean is(ServerPlayer p, String what) {
        if (!ready()) return false;
        try {
            Object h = handler(p);
            return h != null && what.equals(now(h));
        } catch (ReflectiveOperationException | RuntimeException ex) {
            return false;
        }
    }

    private static CompoundTag part(CompoundTag d, String key) {
        if (!d.contains(key)) d.put(key, new CompoundTag());
        return d.getCompound(key);
    }

    static void settle(ServerPlayer p, List<String> hearts) {
        if (!p.isAlive() || !ready()) return;
        String wants = null;
        for (String s : hearts) wants = s.equals("vampire_baron") ? "vampire" : s.equals("alpha_werewolf") ? "werewolf" : wants;
        boolean bleeds = TakenHearts.bleeds(p);
        try {
            Object h = handler(p);
            if (h == null) return;
            CompoundTag d = FallenHeart.data(p), asleep = part(d, ASLEEP);
            String now = now(h);
            if (!bleeds) {
                if (BLOOD.contains(now)) {                     // blood he brought from another race is kept apart, and given back if he leaves this one
                    if (sleep(h, now, d.getBoolean(BLED) ? asleep : part(d, OWN))) TakenHearts.say(p, TakenHearts.text("asleep"));
                } else if (now.isEmpty() && asleep.contains("hunter")) wake(h, "hunter", asleep);
                return;
            }
            d.putBoolean(BLED, true);
            if (wants != null && !now.equals(wants) && of(wants) != null) {
                if (!now.isEmpty() && !sleep(h, now, asleep)) return;
                boolean slept = asleep.contains(wants);
                if (wake(h, wants, asleep) && slept) TakenHearts.say(p, TakenHearts.text("awake"));
            } else if (BLOOD.contains(now) && asleep.getCompound(now).getInt("level") > (int) level.invoke(h)) {      // bitten: what slept comes back
                if (wake(h, now, asleep)) TakenHearts.say(p, TakenHearts.text("awake"));
            }
        } catch (ReflectiveOperationException | RuntimeException ex) {
            fail(ex instanceof java.lang.reflect.InvocationTargetException t && t.getCause() != null ? t.getCause() : ex);
        }
    }

    /** He is of another race now: hearts gone, their blood sleeps; what he was before this race returns. */
    static void farewell(ServerPlayer p) {
        if (!p.isAlive() || !ready()) return;
        try {
            Object h = handler(p);
            if (h == null) return;
            CompoundTag d = FallenHeart.data(p), own = part(d, OWN), asleep = part(d, ASLEEP);
            String now = now(h);
            if (d.getBoolean(BLED) && BLOOD.contains(now)) {
                if (!sleep(h, now, asleep)) return;
                now = "";
            }
            d.remove(BLED);
            if (!now.isEmpty()) return;
            for (String f : List.of("vampire", "werewolf")) if (own.contains(f) && wake(h, f, own)) return;
            if (asleep.contains("hunter")) wake(h, "hunter", asleep);
        } catch (ReflectiveOperationException | RuntimeException ex) {
            fail(ex instanceof java.lang.reflect.InvocationTargetException t && t.getCause() != null ? t.getCause() : ex);
        }
    }
}
