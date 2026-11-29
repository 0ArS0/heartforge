package dev.porting.balance.tier;

import com.cyberday1.neoorigins.api.NeoOriginsAPI;
import com.cyberday1.neoorigins.power.builtin.PreventActionPower;
import java.util.Set;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;

/** Only loaded when NeoOrigins is installed. */
public final class OriginsCompat {
    private OriginsCompat() {}

    /** Origins with their own line in the meltdown message ("nem o sangue de dragão te protege"). */
    private static final Set<String> KNOWN = Set.of("draconic", "blazeling", "piglin", "strider", "cinderborn", "fire_mage", "fiend");

    public static boolean hasPower(ServerPlayer sp, ResourceLocation power) {
        return NeoOriginsAPI.hasPower(sp, power);
    }

    /** Current value of a NeoOrigins resource power ({@code fallback} if the player doesn't have it). */
    public static int resource(ServerPlayer sp, ResourceLocation id, int fallback) {
        return NeoOriginsAPI.getResource(sp, id).orElse(fallback);
    }

    public static void changeResource(ServerPlayer sp, ResourceLocation id, int delta) {
        NeoOriginsAPI.changeResource(sp, id, delta);
    }

    /** Has a NeoOrigins fire immunity power (prevent_action: fire), from any origin/class/background. */
    public static boolean fireImmune(ServerPlayer sp) {
        return NeoOriginsAPI.has(sp, PreventActionPower.class, c -> c.action() == PreventActionPower.Action.FIRE);
    }

    private static final ResourceLocation RACE_LAYER = ResourceLocation.parse("neoorigins:origin");
    private static final ResourceLocation CLASS_LAYER = ResourceLocation.parse("neoorigins:class");

    /** The player's race (layer neoorigins:origin) as "ns:path", or "" when none. */
    public static String race(ServerPlayer sp) {
        ResourceLocation r = NeoOriginsAPI.getOrigins(sp).get(RACE_LAYER);
        return r == null ? "" : r.toString();
    }

    /** The player's class (layer neoorigins:class, which also holds the Classes-ISS mages) as "ns:path", or "". */
    public static String playerClass(ServerPlayer sp) {
        ResourceLocation r = NeoOriginsAPI.getOrigins(sp).get(CLASS_LAYER);
        return r == null ? "" : r.toString();
    }

    /** Every origin the player has (race, class, background...). */
    public static java.util.Collection<ResourceLocation> origins(ServerPlayer sp) {
        return NeoOriginsAPI.getOrigins(sp).values();
    }

    /** "o sangue de dragão", "a chama de blaze"... for the player's fire-immune origin (generic otherwise). */
    public static Component protector(ServerPlayer sp) {
        for (ResourceLocation id : NeoOriginsAPI.getOrigins(sp).values()) {
            if (id != null && KNOWN.contains(id.getPath())) {
                return Component.translatable("comamigos_balance.nether_heat.race." + id.getPath());
            }
        }
        return Component.translatable("comamigos_balance.nether_heat.race.generic");
    }
}
